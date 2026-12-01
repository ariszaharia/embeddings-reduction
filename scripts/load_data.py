import csv
import json
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MOROCO_PATH = PROJECT_ROOT / "data/raw/MOROCO/MOROCO/preprocessed/all"
LAROSEDA_PATH = PROJECT_ROOT / "data/raw/LaRoSeDa/data_splitted"

def load_moroco(path=MOROCO_PATH):
    splits = []

    for split in ["train", "validation", "test"]:
        opts = dict(sep="\t", quoting=csv.QUOTE_NONE, encoding="utf-8")
        text = pd.read_csv(f"{path}/{split}_samples.txt", names=["id", "text"], **opts)
        topic = pd.read_csv(f"{path}/{split}_category_labels.txt", names=["id", "topic"], **opts)
        dialect = pd.read_csv(f"{path}/{split}_dialect_labels.txt", names=["id", "dialect"], **opts)

        df = text.merge(topic, on="id").merge(dialect, on="id")
        df["split"] = split
        splits.append(df)

    return pd.concat(splits, ignore_index=True)
    


def load_laroseda(path=LAROSEDA_PATH):
    splits = []

    for split in ["train", "test"]:
        with open(f"{path}/laroseda_{split}.json", encoding="utf-8") as f:
            df = pd.DataFrame(json.load(f)["reviews"])

        df = df.rename(columns={"index": "id", "starRating": "star_rating"})
        df["id"] = df["id"].astype(int)
        df["star_rating"] = df["star_rating"].astype(int)
        df["label"] = (df["star_rating"] >= 4).astype(int)
        df["split"] = split
        splits.append(df)

    return pd.concat(splits, ignore_index=True)
