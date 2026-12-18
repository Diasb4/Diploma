"""Versioned local topic similarity models used by the allocation pipeline."""

import hashlib
import os
from collections import OrderedDict
from functools import lru_cache
from pathlib import Path
from threading import Lock

import numpy as np
from sklearn import __version__ as sklearn_version
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.nlp.embedder import SemanticEmbedder


BGE_REPO = "BAAI/bge-m3"
BGE_REVISION = "5617a9f61b028005a4858fdac845db406aefb181"
BGE_FILES = ["*.json", "pytorch_model.bin", "sentencepiece.bpe.model"]
BGE_IGNORES = ["onnx/*"]
PREPROCESSING_VERSION = "mas-text-v1"
TFIDF_VERSION = f"tfidf-unigram-bigram-sklearn-{sklearn_version}"
DEFAULT_CACHE = Path(__file__).resolve().parents[2] / "data" / "cache" / "huggingface"


class ModelUnavailable(RuntimeError):
    """The configured local embedding model could not be loaded or used."""


class TfidfTopicModel:
    version = TFIDF_VERSION
    max_tokens = None

    @staticmethod
    def cosine(student_texts, supervisor_texts):
        cleaned = [SemanticEmbedder.preprocess_text(text) for text in [*student_texts, *supervisor_texts]]
        matrix = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit_transform(cleaned)
        if np.any(matrix.getnnz(axis=1) == 0):
            raise ValueError("A proposal or research profile has no usable text.")
        split = len(student_texts)
        return cosine_similarity(matrix[:split], matrix[split:])


class BgeTopicModel:
    def __init__(self, cache_dir: str):
        try:
            from huggingface_hub import snapshot_download
            from sentence_transformers import SentenceTransformer, __version__ as st_version
            import torch

            snapshot = snapshot_download(BGE_REPO, revision=BGE_REVISION, cache_dir=cache_dir, local_files_only=True,
                                         allow_patterns=BGE_FILES, ignore_patterns=BGE_IGNORES)
            torch.set_num_threads(min(8, os.cpu_count() or 1))
            self.encoder = SentenceTransformer(snapshot, device="cpu", local_files_only=True,
                                               trust_remote_code=False, model_kwargs={"use_safetensors": False})
        except Exception as error:
            raise ModelUnavailable("The pinned BGE-M3 model is unavailable. Fetch it into the local model cache first.") from error
        self.max_tokens = self.encoder.max_seq_length
        self.version = f"{BGE_REPO}@{BGE_REVISION}:sentence-transformers-{st_version}"
        self._lock = Lock()
        self._vectors: OrderedDict[str, np.ndarray] = OrderedDict()

    def embeddings(self, texts):
        cleaned = [SemanticEmbedder.preprocess_text(text) for text in texts]
        if any(not text for text in cleaned):
            raise ValueError("A proposal or research profile has no usable text.")
        keys = [hashlib.sha256(text.encode("utf-8")).hexdigest() for text in cleaned]
        with self._lock:
            missing = {key: text for key, text in zip(keys, cleaned) if key not in self._vectors}
            if missing:
                try:
                    vectors = self.encoder.encode(list(missing.values()), batch_size=8, normalize_embeddings=True,
                                                  convert_to_numpy=True, show_progress_bar=False)
                except Exception as error:
                    raise ModelUnavailable("Local BGE-M3 inference failed.") from error
                if not np.isfinite(vectors).all() or np.any(np.linalg.norm(vectors, axis=1) == 0):
                    raise ValueError("The model returned an unusable embedding.")
                self._vectors.update(zip(missing, vectors))
            result = np.stack([self._vectors[key] for key in keys])
            for key in keys:
                self._vectors.move_to_end(key)
            while len(self._vectors) > 1024:
                self._vectors.popitem(last=False)
            return result

    def cosine(self, student_texts, supervisor_texts):
        vectors = self.embeddings([*student_texts, *supervisor_texts])
        split = len(student_texts)
        return vectors[:split] @ vectors[split:].T


_load_lock = Lock()


@lru_cache(maxsize=2)
def _load_model(name: str, cache_dir: str):
    if name == "tfidf":
        return TfidfTopicModel()
    if name == "bge-m3":
        return BgeTopicModel(cache_dir)
    raise ModelUnavailable(f"Unsupported MAS_EMBEDDING_MODEL setting: {name!r}")


def topic_model():
    name = os.environ.get("MAS_EMBEDDING_MODEL", "tfidf").strip().lower()
    cache_dir = str(Path(os.environ.get("MAS_MODEL_CACHE", DEFAULT_CACHE)).resolve())
    with _load_lock:
        return _load_model(name, cache_dir)


def fetch_bge():
    from huggingface_hub import snapshot_download

    cache_dir = str(Path(os.environ.get("MAS_MODEL_CACHE", DEFAULT_CACHE)).resolve())
    return snapshot_download(BGE_REPO, revision=BGE_REVISION, cache_dir=cache_dir,
                             allow_patterns=BGE_FILES, ignore_patterns=BGE_IGNORES, max_workers=4)
