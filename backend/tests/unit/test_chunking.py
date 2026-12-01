from app.ingestion.chunking import chunk_pages


def test_chunk_by_article_and_page():
    pages = ["Titre\nArticle 1 - Objet\nTexte un.\nArticle 2 - Franchise\nLa franchise est de 100 EUR.\nDOCUMENT SYNTHÉTIQUE - pied",
             "suite de l'article 2 sur la page suivante.\nArticle 3 - Fin\nFin."]
    ch = chunk_pages(pages)
    assert [(c.page, c.article) for c in ch] == [(1, None), (1, "1"), (1, "2"), (2, "2"), (2, "3")]  # titre avant l'article 1 : article=None (H11)
    assert all("SYNTHÉTIQUE" not in c.text for c in ch)


def test_long_article_is_split():
    body = " ".join(f"Phrase numéro {i}." for i in range(300))
    ch = chunk_pages([f"Article 1 - Long\n{body}"], max_chars=500)
    assert len(ch) > 3 and all(c.article == "1" and len(c.text) <= 600 for c in ch)
