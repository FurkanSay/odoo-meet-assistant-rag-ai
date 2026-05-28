"""
Ollama bge-m3 embedding wrapper.

bge-m3 modelinin embedding boyutu 1024. Türkçe için Ollama embed modelleri
arasında en iyi seçimlerden biri.

Kurulum (host'ta):
    ollama pull bge-m3
"""
import os
import logging
from typing import List

import requests

_logger = logging.getLogger(__name__)

OLLAMA_BASE = os.environ.get('OLLAMA_BASE', 'http://host.docker.internal:11434')
EMBED_MODEL = os.environ.get('OLLAMA_EMBED_MODEL', 'bge-m3')
EMBED_DIM = 1024
TIMEOUT = 60


class EmbeddingError(Exception):
    pass


def embed_text(text: str) -> List[float]:
    """Tek metin → 1024 boyutlu embedding vektörü."""
    if not text or not text.strip():
        raise EmbeddingError('Boş metin embed edilemez')
    try:
        r = requests.post(
            f'{OLLAMA_BASE}/api/embeddings',
            json={'model': EMBED_MODEL, 'prompt': text},
            timeout=TIMEOUT,
        )
        r.raise_for_status()
        data = r.json()
    except requests.RequestException as e:
        raise EmbeddingError(f'Ollama embed isteği başarısız: {e}') from e

    vec = data.get('embedding')
    if not vec:
        raise EmbeddingError(f'Ollama embedding döndürmedi: {data}')
    if len(vec) != EMBED_DIM:
        raise EmbeddingError(
            f'Beklenen embedding boyutu {EMBED_DIM}, gelen {len(vec)} — '
            f'model yanlış olabilir (OLLAMA_EMBED_MODEL={EMBED_MODEL})'
        )
    return vec


def embed_batch(texts: List[str]) -> List[List[float]]:
    """Ollama embed API tek seferlik; biz seri çağırırız."""
    return [embed_text(t) for t in texts]


def vec_to_pg(vec: List[float]) -> str:
    """Python list → pgvector literal: '[0.1,0.2,...]'"""
    return '[' + ','.join(f'{x:.6f}' for x in vec) + ']'


def check_ollama_available() -> bool:
    """Ollama API'sine ulaşılabiliyor mu?"""
    try:
        r = requests.get(f'{OLLAMA_BASE}/api/tags', timeout=5)
        return r.status_code == 200
    except requests.RequestException:
        return False
