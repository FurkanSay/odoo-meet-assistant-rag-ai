"""
RAG: pgvector retrieval + Ollama generation.

Sorgu → query embedding → cosine similarity ile top-k segment çek →
LLM'e konteksti ver → cevap üret + kaynaklar.
"""
import os
import logging
from typing import List, Dict, Any

import requests

from .embedding import embed_text, vec_to_pg, OLLAMA_BASE, EmbeddingError

_logger = logging.getLogger(__name__)

GEN_MODEL = os.environ.get('OLLAMA_GEN_MODEL', 'gemma3:4b')
GEN_TIMEOUT = 180

SYSTEM_PROMPT = """Sen Türkçe toplantı kayıtlarına dayanarak soru cevaplayan bir asistansın.

Kurallar:
1. SADECE sana verilen kontekstteki bilgiyi kullan, kendin bilgi uydurma.
2. Cevabını verirken hangi toplantıdan ve hangi zaman damgasından bilgi aldığını parantez içinde belirt.
   Örnek: "Furkan Q3 raporunu cumaya kadar gönderecek (Q4 planlama toplantısı, 3:12)."
3. Eğer kontekstte cevap yoksa: "Bu konuda toplantı kayıtlarında bilgi bulamadım." de.
4. Cevabını kısa, net ve Türkçe yaz.
"""


class RAGError(Exception):
    pass


def search_segments(env, query: str, k: int = 5) -> List[Dict[str, Any]]:
    """Sorguya en yakın k segmenti pgvector cosine ile bul."""
    try:
        qvec = embed_text(query)
    except EmbeddingError as e:
        raise RAGError(f'Sorgu embed edilemedi: {e}') from e

    qvec_pg = vec_to_pg(qvec)

    env.cr.execute(
        """
        SELECT
            s.id            AS segment_id,
            s.text          AS text,
            s.start_s       AS start_s,
            s.end_s         AS end_s,
            t.id            AS meeting_id,
            t.name          AS meeting_name,
            t.date          AS meeting_date,
            s.embedding <=> %s::vector AS distance
        FROM toplanti_segment s
        JOIN toplanti_toplanti t ON s.toplanti_id = t.id
        WHERE s.embedding IS NOT NULL
        ORDER BY s.embedding <=> %s::vector
        LIMIT %s
        """,
        (qvec_pg, qvec_pg, k),
    )
    rows = env.cr.dictfetchall()
    return rows


def generate_answer(query: str, contexts: List[Dict[str, Any]]) -> str:
    """LLM'e kontekst + soru ver → cevap al."""
    if not contexts:
        return 'Bu konuda toplantı kayıtlarında bilgi bulamadım.'

    blocks = []
    for c in contexts:
        ts = _fmt_ts(c['start_s'], c['end_s'])
        date_str = c['meeting_date'].isoformat() if c['meeting_date'] else 'tarihsiz'
        blocks.append(
            f"[Toplantı: {c['meeting_name']} | {date_str} | {ts}]\n{c['text']}"
        )
    context_block = '\n\n'.join(blocks)

    prompt = f"KONTEKST:\n{context_block}\n\nSORU: {query}\n\nCEVAP:"

    try:
        r = requests.post(
            f'{OLLAMA_BASE}/api/generate',
            json={
                'model': GEN_MODEL,
                'prompt': prompt,
                'system': SYSTEM_PROMPT,
                'stream': False,
                'options': {'temperature': 0.2},
            },
            timeout=GEN_TIMEOUT,
        )
        r.raise_for_status()
        data = r.json()
    except requests.RequestException as e:
        raise RAGError(f'Ollama generate başarısız: {e}') from e

    return (data.get('response') or '').strip()


def ask(env, query: str, k: int = 5) -> Dict[str, Any]:
    """Tam akış: retrieval + generation + kaynaklar."""
    contexts = search_segments(env, query, k)
    if not contexts:
        return {
            'answer': 'Henüz indekslenmiş toplantı segmenti yok. '
                      'Önce bir toplantı içe aktar veya "Yeniden Embed Et" butonuna bas.',
            'sources': [],
        }
    answer = generate_answer(query, contexts)
    return {
        'answer': answer,
        'sources': [
            {
                'meeting_id': c['meeting_id'],
                'meeting_name': c['meeting_name'],
                'date': c['meeting_date'].isoformat() if c['meeting_date'] else None,
                'timestamp': _fmt_ts(c['start_s'], c['end_s']),
                'text': c['text'],
                'distance': float(c['distance']),
            }
            for c in contexts
        ],
    }


def _fmt_ts(start_s: int, end_s: int) -> str:
    sm, ss = divmod(start_s or 0, 60)
    em, es = divmod(end_s or 0, 60)
    return f'{sm}:{ss:02d}–{em}:{es:02d}'
