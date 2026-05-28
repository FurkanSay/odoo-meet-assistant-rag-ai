import logging
from odoo import models, fields, api
from odoo.exceptions import UserError

from ..services.embedding import (
    embed_batch,
    vec_to_pg,
    check_ollama_available,
    EmbeddingError,
    EMBED_DIM,
)

_logger = logging.getLogger(__name__)


def _embedding_column_exists(env):
    """toplanti_segment.embedding kolonu hazır mı? (pgvector init başarısızsa False)."""
    env.cr.execute(
        """
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'toplanti_segment' AND column_name = 'embedding'
        """
    )
    return bool(env.cr.fetchone())


def _setup_pgvector(env):
    """CREATE EXTENSION vector + ALTER TABLE ADD COLUMN embedding (idempotent).
    Hata olursa raise eder — manuel aksiyondan çağrılırken kullanıcı görsün."""
    env.cr.execute('CREATE EXTENSION IF NOT EXISTS vector')
    env.cr.execute(
        f'ALTER TABLE toplanti_segment '
        f'ADD COLUMN IF NOT EXISTS embedding vector({EMBED_DIM})'
    )


class Toplanti(models.Model):
    _name = 'toplanti.toplanti'
    _description = 'Toplantı'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char(string='Başlık', required=True, tracking=True)
    date = fields.Date(string='Tarih', tracking=True)
    duration_s = fields.Integer(string='Süre (saniye)')
    duration_display = fields.Char(string='Süre', compute='_compute_duration_display')
    language = fields.Char(string='Dil')
    language_probability = fields.Float(string='Dil Olasılığı')

    raw_markdown = fields.Text(string='Ham Markdown')
    transcript_text = fields.Text(string='Transkript Metni', compute='_compute_transcript_text', store=True)

    karar_ids = fields.One2many('toplanti.karar', 'toplanti_id', string='Kararlar')
    task_ids = fields.One2many('task.task', 'toplanti_id', string='Aksiyonlar (Görevler)')
    segment_ids = fields.One2many('toplanti.segment', 'toplanti_id', string='Transkript Segmentleri')

    task_count = fields.Integer(string='Görev Sayısı', compute='_compute_counts')
    karar_count = fields.Integer(string='Karar Sayısı', compute='_compute_counts')
    segment_count = fields.Integer(string='Segment Sayısı', compute='_compute_counts')

    embedded_count = fields.Integer(string='İndekslenmiş Segment', compute='_compute_embedded_count')
    is_indexed = fields.Boolean(string='İndekslendi mi?', compute='_compute_embedded_count')

    state = fields.Selection([
        ('draft', 'Taslak'),
        ('imported', 'İçe Aktarıldı'),
        ('archived', 'Arşivlendi'),
    ], string='Durum', default='draft', tracking=True)

    @api.depends('duration_s')
    def _compute_duration_display(self):
        for rec in self:
            if not rec.duration_s:
                rec.duration_display = ''
                continue
            m, s = divmod(rec.duration_s, 60)
            rec.duration_display = f'{m}:{s:02d}'

    @api.depends('segment_ids.text')
    def _compute_transcript_text(self):
        for rec in self:
            rec.transcript_text = '\n'.join(rec.segment_ids.mapped('text'))

    @api.depends('task_ids', 'karar_ids', 'segment_ids')
    def _compute_counts(self):
        for rec in self:
            rec.task_count = len(rec.task_ids)
            rec.karar_count = len(rec.karar_ids)
            rec.segment_count = len(rec.segment_ids)

    def _compute_embedded_count(self):
        for r in self:
            r.embedded_count = 0
            r.is_indexed = False
        if not self.ids or not _embedding_column_exists(self.env):
            return
        self.env.cr.execute(
            """
            SELECT toplanti_id, COUNT(*) FROM toplanti_segment
            WHERE toplanti_id = ANY(%s) AND embedding IS NOT NULL
            GROUP BY toplanti_id
            """,
            (self.ids,),
        )
        counts = dict(self.env.cr.fetchall())
        for rec in self:
            rec.embedded_count = counts.get(rec.id, 0)
            rec.is_indexed = rec.embedded_count == rec.segment_count and rec.segment_count > 0

    def action_view_tasks(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'{self.name} — Görevler',
            'res_model': 'task.task',
            'view_mode': 'tree,form',
            'domain': [('toplanti_id', '=', self.id)],
            'context': {'default_toplanti_id': self.id},
        }

    def action_setup_pgvector(self):
        """Manuel: pgvector extension + embedding kolonu oluştur (init() başarısızsa)."""
        self.ensure_one()
        try:
            _setup_pgvector(self.env)
        except Exception as e:
            raise UserError(
                'pgvector kurulumu başarısız:\n%s\n\n'
                'Olası sebep: Postgres image pgvector\'ı içermiyor.\n'
                'Çözüm: `docker compose down && docker compose up -d` ile DB container\'ı yeniden oluştur.\n'
                'docker-compose.yml\'de image: pgvector/pgvector:pg15 olmalı.' % e
            )
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'pgvector hazır',
                'message': 'Extension aktif, embedding kolonu oluşturuldu. Şimdi "Yeniden Embed Et"e basabilirsin.',
                'type': 'success',
            },
        }

    def action_reembed(self):
        """Bu toplantının tüm segmentlerini yeniden embed et."""
        self.ensure_one()
        if not _embedding_column_exists(self.env):
            raise UserError(
                'embedding kolonu yok. Önce "pgvector Kurulumu" butonuna bas '
                'veya modülü Apps üzerinden Upgrade et.'
            )
        if not check_ollama_available():
            raise UserError(
                'Ollama servisine ulaşılamıyor. '
                'Host\'ta `ollama serve` çalışıyor mu? `ollama pull bge-m3` yapıldı mı?'
            )
        embedded = self.segment_ids._embed_all()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Embed tamamlandı',
                'message': f'{embedded}/{len(self.segment_ids)} segment indekslendi',
                'type': 'success',
                'sticky': False,
            },
        }

    def action_open_chat(self):
        """Bu toplantı bağlamında chat aç."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'AI Asistana Sor',
            'res_model': 'toplanti.chat.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_toplanti_id': self.id},
        }


class Segment(models.Model):
    _name = 'toplanti.segment'
    _description = 'Transkript Segmenti'
    _order = 'start_s asc'

    toplanti_id = fields.Many2one('toplanti.toplanti', required=True, ondelete='cascade')
    start_s = fields.Integer(string='Başlangıç (s)')
    end_s = fields.Integer(string='Bitiş (s)')
    text = fields.Text(string='Metin')
    timestamp_display = fields.Char(string='Zaman', compute='_compute_timestamp_display')
    has_embedding = fields.Boolean(string='İndekslendi', compute='_compute_has_embedding')

    @api.depends('start_s', 'end_s')
    def _compute_timestamp_display(self):
        for rec in self:
            sm, ss = divmod(rec.start_s or 0, 60)
            em, es = divmod(rec.end_s or 0, 60)
            rec.timestamp_display = f'{sm}:{ss:02d}–{em}:{es:02d}'

    def _compute_has_embedding(self):
        for r in self:
            r.has_embedding = False
        if not self.ids or not _embedding_column_exists(self.env):
            return
        self.env.cr.execute(
            'SELECT id, embedding IS NOT NULL FROM toplanti_segment WHERE id = ANY(%s)',
            (self.ids,),
        )
        statuses = dict(self.env.cr.fetchall())
        for rec in self:
            rec.has_embedding = statuses.get(rec.id, False)

    def init(self):
        """Modül install/upgrade'de pgvector extension + embedding kolonu hazır olsun."""
        super_init = getattr(super(), 'init', None)
        if super_init:
            super_init()
        try:
            _setup_pgvector(self.env)
            _logger.info('pgvector hazır, embedding kolonu mevcut.')
        except Exception as e:
            _logger.error(
                'pgvector kurulumu BAŞARISIZ: %s\n'
                'Postgres image pgvector destekliyor mu? '
                'docker-compose.yml\'de pgvector/pgvector:pg15 olmalı. '
                'Manuel düzeltme: Toplantı formundan "pgvector Kurulumu" butonuna bas.', e
            )

    def _embed_all(self):
        """Bu segment kayıtlarının hepsini embed et (best-effort)."""
        if not self:
            return 0
        if not _embedding_column_exists(self.env):
            _logger.warning('embedding kolonu yok, embed atlanıyor')
            return 0
        if not check_ollama_available():
            _logger.warning('Ollama erişilemez, embed atlanıyor')
            return 0

        texts = [s.text or '' for s in self]
        try:
            vectors = embed_batch(texts)
        except EmbeddingError as e:
            _logger.error('Embed hatası: %s', e)
            return 0

        embedded = 0
        for seg, vec in zip(self, vectors):
            try:
                self.env.cr.execute(
                    'UPDATE toplanti_segment SET embedding = %s::vector WHERE id = %s',
                    (vec_to_pg(vec), seg.id),
                )
                embedded += 1
            except Exception as e:
                _logger.error('Segment %s embed yazılamadı: %s', seg.id, e)
        return embedded
