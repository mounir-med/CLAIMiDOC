"""Adaptation d'un petit reranker multilingue (CrossEncoder) + suivi MLflow. NON EXÉCUTÉ dans la livraison initiale (modèles requis).

Usage : python training/reranker/train_reranker.py --base cross-encoder/mmarco-mMiniLMv2-L12-H384-v1 --epochs 2
Prérequis : pip install -e "backend[ml]". GPU recommandé, CPU possible (jeu de ~770 exemples x 8 paires).
Le modèle adapté est versionné : training/reranker/artifacts/<base>__<hash du jeu de train>/ et enregistré dans MLflow.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "dataset"
ART = Path(__file__).resolve().parent / "artifacts"


def load(split: str) -> list[dict]:
    return [json.loads(x) for x in (DATA / f"{split}.jsonl").read_text(encoding="utf-8").splitlines() if x]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="cross-encoder/mmarco-mMiniLMv2-L12-H384-v1")
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    import mlflow
    from sentence_transformers import InputExample
    from sentence_transformers.cross_encoder import CrossEncoder
    from torch.utils.data import DataLoader

    random.seed(a.seed)
    train = load("train")
    digest = hashlib.sha256((DATA / "train.jsonl").read_bytes()).hexdigest()[:10]
    version = f"{a.base.split('/')[-1]}__ds{digest}__e{a.epochs}"
    samples = []
    for r in train:
        samples.append(InputExample(texts=[r["query"], r["positive"]["text"]], label=1.0))
        samples += [InputExample(texts=[r["query"], n["text"]], label=0.0) for n in r["negatives"]]
    random.shuffle(samples)
    model = CrossEncoder(a.base, num_labels=1, max_length=384)
    out = ART / version
    with mlflow.start_run(run_name=version):
        mlflow.log_params({"base": a.base, "epochs": a.epochs, "batch": a.batch, "lr": a.lr, "seed": a.seed, "dataset_sha": digest, "n_train_pairs": len(samples)})
        model.fit(train_dataloader=DataLoader(samples, shuffle=True, batch_size=a.batch), epochs=a.epochs,
                  warmup_steps=int(0.1 * len(samples) / a.batch), optimizer_params={"lr": a.lr}, output_path=str(out))
        mlflow.log_artifacts(str(out), artifact_path="reranker")
    print(f"Modèle adapté enregistré : {out}")


if __name__ == "__main__":
    main()
