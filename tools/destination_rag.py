
import logging
import re
from functools import lru_cache
from pathlib import Path
from typing import List

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 4


def load_documents() -> list[str]:
    """Load destination information section by section."""

    if not DATA_DIR.exists():
        raise FileNotFoundError(f"Data directory not found: {DATA_DIR}")

    documents = []

    for file_path in sorted(DATA_DIR.glob("*.txt")):
        if file_path.stem.lower() == "readme":
            continue

        city = file_path.stem.title()
        content = file_path.read_text(encoding="utf-8")

        current_section = "General Information"
        section_lines = []

        def save_section():
            text = "\n".join(section_lines).strip()
            if text:
                documents.append(
                    f"City: {city}\n"
                    f"Section: {current_section}\n"
                    f"Information: {text}"
                )

        for line in content.splitlines():
            match = re.match(
                r"^\s*(?:#{1,6}\s*)?(Visa\s*&\s*Entry|Best Time to Visit|"
                r"Local Customs|Packing Tips|Safety\s*&\s*Health)\s*:?\s*$",
                line,
                re.IGNORECASE,
            )

            if match:
                save_section()
                current_section = match.group(1)
                section_lines = []
            else:
                section_lines.append(line)

        save_section()

    if not documents:
        raise ValueError("No destination information found.")

    logger.info("Loaded %d destination sections", len(documents))
    return documents


@lru_cache(maxsize=1)
def _load_index():
    documents = load_documents()

    model = SentenceTransformer(MODEL_NAME)

    embeddings = model.encode(
        documents,
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype("float32")

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    return model, index, documents


def search_destination_guide(query: str) -> List[str]:
    """Return the most relevant destination guide sections."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")

    try:
        model, index, documents = _load_index()

        query_embedding = model.encode(
            [query.strip()],
            convert_to_numpy=True,
            normalize_embeddings=True,
        ).astype("float32")

        _, indices = index.search(
            query_embedding,
            min(TOP_K, len(documents)),
        )

        results = [
            documents[i]
            for i in indices[0]
            if i >= 0
        ]

        logger.info(
            "RAG search completed: query=%s results=%d",
            query,
            len(results),
        )

        return results

    except Exception:
        logger.exception("Destination guide search failed")
        raise
