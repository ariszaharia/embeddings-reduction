import csv
import json
import urllib.request
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MOROCO_PATH = PROJECT_ROOT / "data/raw/MOROCO/MOROCO/preprocessed"
LAROSEDA_PATH = PROJECT_ROOT / "data/raw/LaRoSeDa/data_splitted"

# repo-urile oficiale ale autorilor, de unde descarcam datele daca nu exista local
MOROCO_URL = "https://raw.githubusercontent.com/butnaruandrei/MOROCO/master/MOROCO/preprocessed"
LAROSEDA_URL = "https://raw.githubusercontent.com/ancatache/LaRoSeDa/main/data_splitted"


def download_if_missing(path, url):
    # descarca fisierul doar prima data; dupa aceea il citim de pe disc
    path = Path(path)
    if not path.exists():
        print(f"descarc {url}")
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return path


def load_moroco(path=MOROCO_PATH):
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

    return pd.concat(splits, ignore_index=True)


def load_laroseda(path=LAROSEDA_PATH):
    splits = []

    for split in ["train", "test"]:
        file = download_if_missing(f"{path}/laroseda_{split}.json", f"{LAROSEDA_URL}/laroseda_{split}.json")
        with open(file, encoding="utf-8") as f:
            df = pd.DataFrame(json.load(f)["reviews"])

        df = df.rename(columns={"index": "id", "starRating": "star_rating"})
        df["id"] = df["id"].astype(int)
        df["star_rating"] = df["star_rating"].astype(int)
        df["label"] = (df["star_rating"] >= 4).astype(int)
        df["split"] = split
        splits.append(df)

    return pd.concat(splits, ignore_index=True)
