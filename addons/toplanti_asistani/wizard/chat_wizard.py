import json
import logging
from odoo import models, fields
from odoo.exceptions import UserError

from ..services.rag import ask, RAGError
from ..services.embedding import check_ollama_available

_logger = logging.getLogger(__name__)


class ChatWizard(models.TransientModel):
    _name = 'toplanti.chat.wizard'
    _description = 'AI Asistana Sor (RAG)'

    toplanti_id = fields.Many2one(
        'toplanti.toplanti',
        string='Toplantı Bağlamı',
        help='Belirli bir toplantı bağlamında sor (boşsa tüm toplantılarda arar)',
    )
    question = fields.Text(string='Soru', required=True, placeholder='Furkan\'ın açık taahhütleri ne?')
    k = fields.Integer(string='Top-K Segment', default=5, help='Cevap üretirken kaç segment kullanılacak')

    answered = fields.Boolean(default=False)
    answer = fields.Html(string='Cevap', readonly=True)
    sources_json = fields.Text(string='Kaynaklar (JSON)', readonly=True)
    sources_html = fields.Html(string='Kaynaklar', readonly=True, compute='_compute_sources_html')

    def _compute_sources_html(self):
        for rec in self:
            if not rec.sources_json:
                rec.sources_html = ''
                continue
            try:
                sources = json.loads(rec.sources_json)
            except Exception:
                rec.sources_html = '<p class="text-muted">Kaynak parse edilemedi.</p>'
                continue
            if not sources:
                rec.sources_html = '<p class="text-muted">Kaynak bulunamadı.</p>'
                continue
            items = []
            for s in sources:
                ts = s.get('timestamp', '')
                name = s.get('meeting_name', '')
                date = s.get('date', '') or ''
                text = (s.get('text') or '').replace('<', '&lt;').replace('>', '&gt;')
                dist = s.get('distance', 0.0)
                items.append(
                    f'<li><b>{name}</b> <span class="text-muted">({date} · {ts})</span> '
                    f'<span class="badge badge-info">{dist:.3f}</span><br/>'
                    f'<em>{text}</em></li>'
                )
            rec.sources_html = '<ul class="mt-2">' + ''.join(items) + '</ul>'

    def action_ask(self):
        self.ensure_one()
        if not self.question or not self.question.strip():
            raise UserError('Lütfen bir soru yazın.')

        if not check_ollama_available():
            raise UserError(
                'Ollama servisine ulaşılamıyor.\n'
                'Kontrol et:\n'
                '• Host\'ta `ollama serve` çalışıyor mu?\n'
                '• `ollama pull bge-m3` ve `ollama pull gemma3:4b` yapıldı mı?\n'
                '• docker-compose\'da OLLAMA_BASE doğru mu?'
            )

        env = self.env
        # Toplantı bağlamı varsa SQL filtrele
        if self.toplanti_id:
            # services.rag.search_segments bağlam filtresi almıyor; basitçe
            # tüm sonucu alıp filtreleyelim, daha sonra optimize ederiz
            from ..services.rag import search_segments, generate_answer

            wider_k = max(self.k * 4, 20)
            all_rows = search_segments(env, self.question, wider_k)
            rows = [r for r in all_rows if r['meeting_id'] == self.toplanti_id.id][: self.k]
            if not rows:
                self.answer = '<p>Bu toplantıda sorunla ilgili segment bulunamadı.</p>'
                self.sources_json = '[]'
                self.answered = True
                return self._reload()
            try:
                answer_text = generate_answer(self.question, rows)
            except RAGError as e:
                raise UserError(str(e))
            result = {
                'answer': answer_text,
                'sources': [
                    {
                        'meeting_id': r['meeting_id'],
                        'meeting_name': r['meeting_name'],
                        'date': r['meeting_date'].isoformat() if r['meeting_date'] else None,
                        'timestamp': f'{r["start_s"]//60}:{r["start_s"]%60:02d}–{r["end_s"]//60}:{r["end_s"]%60:02d}',
                        'text': r['text'],
                        'distance': float(r['distance']),
                    } for r in rows
                ],
            }
        else:
            try:
                result = ask(env, self.question, self.k)
            except RAGError as e:
                raise UserError(str(e))

        answer_text = (result.get('answer') or '').replace('<', '&lt;').replace('>', '&gt;')
        # Basit paragraf wrap
        self.answer = '<p>' + answer_text.replace('\n', '<br/>') + '</p>'
        self.sources_json = json.dumps(result.get('sources', []), default=str)
        self.answered = True
        return self._reload()

    def action_reset(self):
        self.ensure_one()
        self.question = ''
        self.answer = ''
        self.sources_json = ''
        self.answered = False
        return self._reload()

    def _reload(self):
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': self.env.context,
        }
