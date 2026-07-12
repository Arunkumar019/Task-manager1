import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List

from app.config import settings


class VectorSearchService:
    def __init__(self):
        self.index_path = Path(settings.vector_index_path)
        self.metadata_path = Path(settings.vector_metadata_path)
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.metadata_path.parent.mkdir(parents=True, exist_ok=True)
        self.documents: List[Dict] = []
        self._load()

    def _load(self):
        if self.metadata_path.exists():
            with self.metadata_path.open("r", encoding="utf-8") as file:
                self.documents = json.load(file)

    def _persist(self):
        with self.metadata_path.open("w", encoding="utf-8") as file:
            json.dump(self.documents, file)

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

    def _build_vector(self, text: str, idf: Dict[str, float]) -> Dict[str, float]:
        tokens = self._tokenize(text)
        counts = Counter(tokens)
        return {term: count * idf.get(term, 1.0) for term, count in counts.items()}

    def _build_index(self) -> None:
        if not self.documents:
            return
        document_terms = [doc.get("content", "") for doc in self.documents]
        doc_freq: Counter[str] = Counter()
        for text in document_terms:
            doc_freq.update(set(self._tokenize(text)))
        total_documents = len(self.documents)
        idf = {term: math.log((1 + total_documents) / (1 + freq)) + 1.0 for term, freq in doc_freq.items()}
        for doc in self.documents:
            doc["vector"] = self._build_vector(doc.get("content", ""), idf)
        self._persist()

    def add_document(self, document_id: int, title: str, content: str):
        self.documents.append({"id": document_id, "title": title, "content": content, "vector": {}})
        self._build_index()

    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        if not self.documents or not query.strip():
            return []
        if not any(doc.get("vector") for doc in self.documents):
            self._build_index()
        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []
        doc_freq: Counter[str] = Counter()
        for doc in self.documents:
            doc_freq.update(set(self._tokenize(doc.get("content", ""))))
        total_documents = len(self.documents)
        idf = {term: math.log((1 + total_documents) / (1 + freq)) + 1.0 for term, freq in doc_freq.items()}
        query_vector = self._build_vector(query, idf)
        scored: List[tuple[float, Dict]] = []
        for doc in self.documents:
            doc_vector = doc.get("vector", {})
            dot = sum(query_vector.get(term, 0.0) * weight for term, weight in doc_vector.items())
            query_norm = math.sqrt(sum(value * value for value in query_vector.values()))
            doc_norm = math.sqrt(sum(value * value for value in doc_vector.values()))
            if query_norm == 0 or doc_norm == 0:
                similarity = 0.0
            else:
                similarity = dot / (query_norm * doc_norm)
            scored.append((similarity, doc))
        scored.sort(key=lambda item: item[0], reverse=True)
        results = []
        for similarity, doc in scored[:top_k]:
            if similarity <= 0:
                continue
            results.append({
                "document_id": doc["id"],
                "title": doc["title"],
                "score": round(float(similarity), 4),
                "content_preview": doc["content"][:200],
            })
        return results
