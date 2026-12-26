import csv
import json
import urllib.request
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MOROCO_PATH = PROJECT_ROOT / "data/moroco"
LAROSEDA_PATH = PROJECT_ROOT / "data/laroseda"
XQUAD_PATH = PROJECT_ROOT / "data/xquad"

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
