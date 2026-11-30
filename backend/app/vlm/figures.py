"""Extraction et indexation des figures/schémas (constat amiable, schémas de collision) + recherche texte-image.

Encodeur multilingue compatible CLIP : sentence-transformers `clip-ViT-B-32` (images) + `sentence-transformers/clip-ViT-B-32-multilingual-v1`
(textes). Extra `ml` requis pour l'encodeur ; l'extraction des images est pure PyMuPDF.
"""
from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path

import pymupdf

MIN_SIDE = 150


@dataclass
class Figure:
    doc_id: str
    page: int
    index: int
    png: bytes


def extract_figures(pdf_path: Path, doc_id: str) -> list[Figure]:
    out: list[Figure] = []
    with pymupdf.open(pdf_path) as doc:
        for pno, page in enumerate(doc, start=1):
            for i, info in enumerate(page.get_images(full=True)):
                pix = pymupdf.Pixmap(doc, info[0])
                if pix.width < MIN_SIDE or pix.height < MIN_SIDE:
                    continue
                if pix.n - pix.alpha >= 4:
                    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                out.append(Figure(doc_id, pno, i, pix.tobytes("png")))
    return out


class ClipEncoder:
    def __init__(self, image_model: str = "clip-ViT-B-32", text_model: str = "sentence-transformers/clip-ViT-B-32-multilingual-v1"):
        from sentence_transformers import SentenceTransformer

        self.img, self.txt = SentenceTransformer(image_model), SentenceTransformer(text_model)

    def encode_images(self, pngs: list[bytes]) -> list[list[float]]:
        from PIL import Image

        return [v.tolist() for v in self.img.encode([Image.open(io.BytesIO(b)) for b in pngs], normalize_embeddings=True)]

    def encode_texts(self, texts: list[str]) -> list[list[float]]:
        return [v.tolist() for v in self.txt.encode(texts, normalize_embeddings=True)]
