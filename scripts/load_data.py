import csv
import json
import urllib.request
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MOROCO_PATH = PROJECT_ROOT / "data/moroco"
LAROSEDA_PATH = PROJECT_ROOT / "data/laroseda"
XQUAD_PATH = PROJECT_ROOT / "data/xquad"
READABILITY_PATH = PROJECT_ROOT / "data/readability"   # datele profesoarei, nu sunt publice (nu le punem pe GitHub)

MOROCO_URL = "https://raw.githubusercontent.com/butnaruandrei/MOROCO/master/MOROCO/preprocessed"
LAROSEDA_URL = "https://raw.githubusercontent.com/ancatache/LaRoSeDa/main/data_splitted"
XQUAD_URL = "https://raw.githubusercontent.com/google-deepmind/xquad/master/xquad.ro.json"


def download_if_missing(path, url):
    path = Path(path)
    if not path.exists():
        print(f"descarc {url}")
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return path


DIACRITICS = {"ă": "a", "â": "a", "î": "i", "ș": "s", "ş": "s", "ț": "t", "ţ": "t",
              "Ă": "A", "Â": "A", "Î": "I", "Ș": "S", "Ş": "S", "Ț": "T", "Ţ": "T"}


def strip_diacritics(text):
    """Scoate toate diacriticele (si ş/ţ cu sedila, si ș/ț cu virgula).

    In MOROCO, felul in care sunt scrise diacriticele tradeaza dialectul (vezi eda_moroco.ipynb, sectiunea 8).
    """
    for a, b in DIACRITICS.items():
        text = text.replace(a, b)
    return text


def load_moroco(path=MOROCO_PATH, remove_diacritics=False):
    """remove_diacritics=True: textele fara diacritice (asa le folosim pentru embedding-uri)."""
    splits = []
    opts = dict(sep="\t", quoting=csv.QUOTE_NONE, encoding="utf-8")

    for split in ["train", "validation", "test"]:
        files = {}
        for name in ["samples", "category_labels", "dialect_labels"]:
            files[name] = download_if_missing(f"{path}/{split}/{name}.txt", f"{MOROCO_URL}/{split}/{name}.txt")

        text = pd.read_csv(files["samples"], names=["id", "text"], **opts)
        topic = pd.read_csv(files["category_labels"], names=["id", "topic"], **opts)
        dialect = pd.read_csv(files["dialect_labels"], names=["id", "dialect"], **opts)

        df = text.merge(topic, on="id").merge(dialect, on="id")
        df["split"] = split
        splits.append(df)

    df = pd.concat(splits, ignore_index=True)
    if remove_diacritics:
        df["text"] = df["text"].map(strip_diacritics)
    return df


def load_laroseda(path=LAROSEDA_PATH):
    splits = []

    for split in ["train", "test"]:
        file = download_if_missing(f"{path}/{split}.json", f"{LAROSEDA_URL}/laroseda_{split}.json")
        with open(file, encoding="utf-8") as f:
            df = pd.DataFrame(json.load(f)["reviews"])

        df = df.rename(columns={"index": "id", "starRating": "star_rating"})
        df["id"] = df["id"].astype(int)
        df["star_rating"] = df["star_rating"].astype(int)
        df["label"] = (df["star_rating"] >= 4).astype(int)
        df["split"] = split
        splits.append(df)

    return pd.concat(splits, ignore_index=True)


def load_xquad(path=XQUAD_PATH):
    """XQuAD in romana, ca set de retrieval.

    corpus:  un rand pe paragraf (documentele in care cautam)
    queries: un rand pe intrebare; doc_id = paragraful din care a fost scrisa (raspunsul corect)
    """
    file = download_if_missing(f"{path}/xquad.ro.json", XQUAD_URL)
    with open(file, encoding="utf-8") as f:
        articles = json.load(f)["data"]

    corpus = []
    queries = []
    for article_id, article in enumerate(articles):
        for paragraph in article["paragraphs"]:
            doc_id = len(corpus)
            corpus.append({"doc_id": doc_id, "article_id": article_id, "title": article["title"], "text": paragraph["context"]})
            for qa in paragraph["qas"]:
                queries.append({"query_id": qa["id"], "doc_id": doc_id, "article_id": article_id, "text": qa["question"]})

    return pd.DataFrame(corpus), pd.DataFrame(queries)


def bradley_terry(pairs, text_ids, C=1.0):
    """Scorul Bradley-Terry al fiecarui text, din comparatii pe perechi.

    pairs: coloanele text_a, text_b si a_wins (1 daca a fost ales textul A).
    Modelul: P(A castiga) = sigmoid(s_A - s_B). Il potrivim ca regresie logistica fara intercept,
    cu +1 pe coloana lui A si -1 pe coloana lui B (C = cat de putin regularizam).
    """
    import numpy as np
    from scipy.sparse import csr_matrix
    from sklearn.linear_model import LogisticRegression

    index = {t: i for i, t in enumerate(text_ids)}
    rows = np.repeat(np.arange(len(pairs)), 2)
    cols = np.column_stack([pairs["text_a"].map(index), pairs["text_b"].map(index)]).ravel()
    values = np.tile([1.0, -1.0], len(pairs))
    X = csr_matrix((values, (rows, cols)), shape=(len(pairs), len(text_ids)))

    model = LogisticRegression(fit_intercept=False, C=C, max_iter=1000)
    model.fit(X, pairs["a_wins"].values)
    scores = model.coef_[0]
    return scores - scores.mean()


def load_readability(path=READABILITY_PATH, chosen_is_easier=True):
    """Experimentul de lizibilitate: perechi de texte din literatura romana, participantii aleg unul.

    texts: un rand pe text, cu `ease` = scorul Bradley-Terry (mare = usor), plus timpul de citire si
           cat de des au raspuns corect la grila despre text;
    pairs: comparatiile reale (fara cele de antrenament si fara cele cu tab-ul ascuns).

    chosen_is_easier: in experiment se alege textul mai usor (din date, textul ales e de obicei cel mai scurt).
    """
    plan = pd.read_csv(f"{path}/plan_participanti.csv")
    answers = pd.read_csv(f"{path}/experiment_answers_rows.csv")
    df = answers.merge(plan, on=["participant", "pas"], suffixes=("", "_plan"))
    df = df[(df["faza"] == "real") & (~df["trial"]) & (~df["tab_hidden"])]

    # perechile
    p = df[df["tip"] == "pereche"]
    pairs = pd.DataFrame({
        "participant": p["participant"].values,
        "text_a": p["text_id_a"].astype(int).values,
        "text_b": p["text_id_b"].astype(int).values,
        "a_wins": (p["letter"] == ("A" if chosen_is_easier else "B")).astype(int).values,
        "a_ms": p["text_a_ms"].values,
        "b_ms": p["text_b_ms"].values,
    })

    # textele care apar in perechi
    side_a = p[["text_id_a", "autor_a", "titlu_a", "text_a"]].set_axis(["text_id", "author", "title", "text"], axis=1)
    side_b = p[["text_id_b", "autor_b", "titlu_b", "text_b"]].set_axis(["text_id", "author", "title", "text"], axis=1)
    texts = pd.concat([side_a, side_b]).dropna(subset=["text"]).drop_duplicates("text_id")
    texts["text_id"] = texts["text_id"].astype(int)
    texts = texts.sort_values("text_id").reset_index(drop=True)
    texts["n_words"] = texts["text"].str.split().str.len()

    texts["ease"] = bradley_terry(pairs, texts["text_id"].tolist())
    counts = pd.concat([pairs["text_a"], pairs["text_b"]]).value_counts()
    wins = pd.concat([pairs.loc[pairs["a_wins"] == 1, "text_a"], pairs.loc[pairs["a_wins"] == 0, "text_b"]]).value_counts()
    texts["n_comparisons"] = texts["text_id"].map(counts).fillna(0).astype(int)
    texts["win_rate"] = texts["text_id"].map(wins).fillna(0) / texts["n_comparisons"]

    # timpul de citire (ms pe cuvant, mediana peste toate citirile textului)
    reads = pd.concat([pairs[["text_a", "a_ms"]].set_axis(["text_id", "ms"], axis=1),
                       pairs[["text_b", "b_ms"]].set_axis(["text_id", "ms"], axis=1)])
    reads = reads.merge(texts[["text_id", "n_words"]], on="text_id")
    texts["ms_per_word"] = texts["text_id"].map((reads["ms"] / reads["n_words"]).groupby(reads["text_id"]).median())

    # grila: cat de des s-a raspuns corect la intrebarea despre text
    g = df[df["tip"] == "grila"]
    correct = (g["letter"] == g["raspuns_corect_a"]).groupby(g["text_id_a"].astype(int)).mean()
    texts["comprehension"] = texts["text_id"].map(correct)

    return texts, pairs
