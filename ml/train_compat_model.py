import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from ml.mappings import bina_ciri_pasangan, extract_gaya_en, norm_color_en

OUTFITS_PATH = BASE_DIR / "data" / "polyvore" / "train.json"
META_PATH = BASE_DIR / "data" / "polyvore" / "polyvore_item_metadata.json"
MODEL_OUT = BASE_DIR / "models" / "compat_model.pkl"
METRICS_OUT = BASE_DIR / "models" / "compat_metrics.json"
RANDOM_SEED = 42

CAT_COLS = ["warna_pair", "gaya_pair"]
NUM_COLS = ["warna_sama", "ada_neutral", "keduanya_neutral", "gaya_sama"]


def parse_item(item_id, meta: dict):
    info = meta.get(str(item_id))
    if not info:
        return None
    sem_cat = (info.get("semantic_category") or "").lower()
    if sem_cat == "tops":
        jenis = "atasan"
    elif sem_cat == "bottoms":
        jenis = "bawahan"
    else:
        return None

    teks = " ".join(
        [
            str(info.get("title") or ""),
            str(info.get("url_name") or ""),
            str(info.get("description") or ""),
        ]
    )
    warna = norm_color_en(teks)
    if warna == "unknown":
        return None

    return {
        "item_id": str(item_id),
        "jenis": jenis,
        "warna": warna,
        "gaya": extract_gaya_en(teks),
    }


def build_split_pairs(
    outfit_list: list, meta: dict, rng: np.random.Generator
) -> pd.DataFrame:
    pos_pairs = []
    pos_keys = set()
    bottoms_pool = []

    for outfit in outfit_list:
        tops, bots = [], []
        for entry in outfit.get("items", []):
            iid = entry.get("item_id") if isinstance(entry, dict) else entry
            parsed = parse_item(iid, meta)
            if not parsed:
                continue
            if parsed["jenis"] == "atasan":
                tops.append(parsed)
            else:
                bots.append(parsed)

        if tops and bots:
            bottoms_pool.extend(bots)
            for t in tops:
                for b in bots:
                    key = (t["item_id"], b["item_id"])
                    if key in pos_keys:
                        continue
                    pos_keys.add(key)
                    pos_pairs.append((t, b))

    if not pos_pairs or not bottoms_pool:
        return pd.DataFrame()

    rows = []
    for t, b in pos_pairs:
        row = bina_ciri_pasangan(t["warna"], b["warna"], t["gaya"], b["gaya"])
        row["serasi"] = 1
        rows.append(row)

    # Negative sampling: pasangan rawak dalam split yang SAMA sahaja
    n_bots = len(bottoms_pool)
    for t, _ in pos_pairs:
        for _ in range(10):
            rand_b = bottoms_pool[int(rng.integers(0, n_bots))]
            if (t["item_id"], rand_b["item_id"]) not in pos_keys:
                row = bina_ciri_pasangan(
                    t["warna"], rand_b["warna"], t["gaya"], rand_b["gaya"]
                )
                row["serasi"] = 0
                rows.append(row)
                break

    return pd.DataFrame(rows)


def main():
    for path in (META_PATH, OUTFITS_PATH):
        if not path.exists():
            raise FileNotFoundError(f"Fail tidak dijumpai: {path}")

    print("Memuat JSON Polyvore...")
    with open(META_PATH, "r", encoding="utf-8") as f:
        meta = json.load(f)
    with open(OUTFITS_PATH, "r", encoding="utf-8") as f:
        outfits = json.load(f)

    # Split mengikut outfit (elak pasangan daripada outfit sama bocor ke set ujian)
    rng = np.random.default_rng(RANDOM_SEED)
    indices = np.arange(len(outfits))
    rng.shuffle(indices)
    split_pos = int(0.8 * len(indices))
    train_outfits = [outfits[i] for i in indices[:split_pos]]
    test_outfits = [outfits[i] for i in indices[split_pos:]]

    train_df = build_split_pairs(train_outfits, meta, rng)
    test_df = build_split_pairs(test_outfits, meta, rng)

    if train_df.empty or test_df.empty:
        sample_meta_key = next(iter(meta))
        print("Tiada pasangan sah ditemui. Semak struktur JSON:")
        print("Contoh keys metadata:", list(meta[sample_meta_key].keys()))
        print("Contoh outfit[0]:", outfits[0] if outfits else None)
        raise SystemExit(1)

    print(f"Pasangan train: {len(train_df)} | Pasangan test: {len(test_df)}")

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=5), CAT_COLS),
            ("num", "passthrough", NUM_COLS),
        ]
    )
    pipeline = Pipeline(
        [
            ("prep", preprocessor),
            ("clf", LogisticRegression(max_iter=1000, C=1.0, random_state=RANDOM_SEED)),
        ]
    )

    X_train, y_train = train_df[CAT_COLS + NUM_COLS], train_df["serasi"]
    X_test, y_test = test_df[CAT_COLS + NUM_COLS], test_df["serasi"]

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    cm = confusion_matrix(y_test, y_pred)
    roc = float(roc_auc_score(y_test, y_prob))

    print("\n=== Penilaian Model Keserasian (Polyvore) ===")
    print(classification_report(y_test, y_pred, digits=4))
    print("ROC-AUC :", round(roc, 4))
    print("Confusion Matrix:\n", cm)

    ohe = pipeline.named_steps["prep"].named_transformers_["cat"]
    feature_names = list(ohe.get_feature_names_out(CAT_COLS)) + NUM_COLS
    coefs = pd.Series(pipeline.named_steps["clf"].coef_[0], index=feature_names)
    warna_coefs = coefs[coefs.index.str.startswith("warna_pair_")].sort_values(
        ascending=False
    )

    print("\nTop 10 Pasangan Warna Paling Serasi (log-odds):")
    print(warna_coefs.head(10).round(3))
    print("\nBottom 5 Pasangan Warna (log-odds):")
    print(warna_coefs.tail(5).round(3))

    MODEL_OUT.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_OUT)

    metrics = {
        "train_pairs": int(len(train_df)),
        "test_pairs": int(len(test_df)),
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred)), 4),
        "recall": round(float(recall_score(y_test, y_pred)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred)), 4),
        "roc_auc": round(roc, 4),
        "confusion_matrix": cm.tolist(),
        "top_10_warna_pairs": warna_coefs.head(10).round(4).to_dict(),
        "bottom_5_warna_pairs": warna_coefs.tail(5).round(4).to_dict(),
    }
    with open(METRICS_OUT, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"\nModel disimpan  : {MODEL_OUT}")
    print(f"Metrik disimpan : {METRICS_OUT}")


if __name__ == "__main__":
    main()
