import base64
import logging
from odoo import models, fields, api
from odoo.exceptions import UserError
from odoo.addons.toplanti_asistani.services.parser import parse_meeting_md

_logger = logging.getLogger(__name__)


PRIORITY_DEFAULT = '1'


class ImportWizard(models.TransientModel):
    _name = 'toplanti.import.wizard'
    _description = 'Toplantı Markdown İçe Aktarma Sihirbazı'

    step = fields.Selection([
        ('input', 'Girdi'),
        ('preview', 'Önizleme'),
    ], default='input')

    raw_markdown = fields.Text(string='Markdown Metni', help='voice-notes-tr-ai çıktısını buraya yapıştırın')
    md_file = fields.Binary(string='Veya .md dosyası yükleyin')
    md_filename = fields.Char(string='Dosya adı')

    parsed_title = fields.Char(string='Başlık')
    parsed_date = fields.Date(string='Tarih')
    parsed_duration_s = fields.Integer(string='Süre (saniye)')
    parsed_language = fields.Char(string='Dil')

    action_line_ids = fields.One2many('toplanti.import.wizard.action', 'wizard_id', string='Aksiyonlar')
    decision_line_ids = fields.One2many('toplanti.import.wizard.decision', 'wizard_id', string='Kararlar')
    segment_count = fields.Integer(string='Segment Sayısı')

    def _load_markdown(self):
        self.ensure_one()
        if self.md_file:
            try:
                return base64.b64decode(self.md_file).decode('utf-8')
            except Exception as e:
                raise UserError(f'Dosya okunamadı: {e}')
        if self.raw_markdown:
            return self.raw_markdown
        raise UserError('Lütfen markdown metnini yapıştırın veya bir .md dosyası yükleyin.')

    def action_parse(self):
        self.ensure_one()
        md = self._load_markdown()
        try:
            meeting = parse_meeting_md(md)
        except Exception as e:
            _logger.exception('Markdown parse hatası')
            raise UserError(f'Markdown çözümlenemedi: {e}')

        if not meeting.title:
            raise UserError(
                'Markdown\'da `# Başlık` satırı bulunamadı. '
                'voice-notes-tr-ai V0.3 formatı bekleniyor.'
            )

        self.raw_markdown = md
        self.parsed_title = meeting.title
        self.parsed_date = meeting.date
        self.parsed_duration_s = meeting.duration_s or 0
        self.parsed_language = meeting.language
        self.segment_count = len(meeting.segments)

        self.action_line_ids = [(5, 0, 0)] + [
            (0, 0, {
                'assignee_name': a.assignee or '',
                'text': a.text,
                'assignee_user_id': self._fuzzy_match_user(a.assignee).id if a.assignee else False,
            }) for a in meeting.actions
        ]

        self.decision_line_ids = [(5, 0, 0)] + [
            (0, 0, {'text': d}) for d in meeting.decisions
        ]

        self.step = 'preview'

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'toplanti.import.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': self.env.context,
        }

    def _fuzzy_match_user(self, name):
        """İsim verilen string'e en yakın res.users kaydını bul."""
        if not name:
            return self.env['res.users']
        name = name.strip()
        Users = self.env['res.users']
        user = Users.search([('name', '=ilike', name)], limit=1)
        if user:
            return user
        user = Users.search([('name', '=ilike', f'{name}%')], limit=1)
        if user:
            return user
        user = Users.search([('name', 'ilike', name)], limit=1)
        return user

    def action_create_meeting(self):
        self.ensure_one()
        md = self.raw_markdown
        meeting = parse_meeting_md(md)

        Toplanti = self.env['toplanti.toplanti']
        Task = self.env['task.task']
        Segment = self.env['toplanti.segment']
        Karar = self.env['toplanti.karar']

        toplanti = Toplanti.create({
            'name': self.parsed_title or meeting.title,
            'date': self.parsed_date or meeting.date,
            'duration_s': self.parsed_duration_s or meeting.duration_s or 0,
            'language': self.parsed_language or meeting.language,
            'language_probability': meeting.language_probability or 0.0,
            'raw_markdown': md,
            'state': 'imported',
        })

        for seg in meeting.segments:
            Segment.create({
                'toplanti_id': toplanti.id,
                'start_s': seg.start_s,
                'end_s': seg.end_s,
                'text': seg.text,
            })

        for line in self.decision_line_ids:
            if line.text:
                Karar.create({'toplanti_id': toplanti.id, 'name': line.text})

        for line in self.action_line_ids:
            if not line.text:
                continue
            vals = {
                'title': line.text,
                'priority': PRIORITY_DEFAULT,
                'toplanti_id': toplanti.id,
            }
            if line.assignee_user_id:
                vals['assignee_id'] = line.assignee_user_id.id
                vals['state'] = 'assigned'
            if self.parsed_date:
                vals['start_date'] = self.parsed_date
            Task.create(vals)

        # Otomatik embed (Ollama erişilemezse sessiz geç)
        try:
            embedded = toplanti.segment_ids._embed_all()
            if embedded:
                _logger.info('%s/%s segment embed edildi', embedded, len(toplanti.segment_ids))
            else:
                _logger.warning(
                    'Embed atlandı (Ollama erişilemiyor olabilir). '
                    'Toplantı form üzerinde "Yeniden Embed Et" butonuyla deneyin.'
                )
        except Exception as e:
            _logger.exception('Auto-embed başarısız: %s', e)

        return {
            'type': 'ir.actions.act_window',
            'name': 'Toplantı',
            'res_model': 'toplanti.toplanti',
            'res_id': toplanti.id,
            'view_mode': 'form',
            'target': 'current',
        }


class ImportWizardAction(models.TransientModel):
    _name = 'toplanti.import.wizard.action'
    _description = 'Wizard Aksiyon Satırı'

    wizard_id = fields.Many2one('toplanti.import.wizard', required=True, ondelete='cascade')
    assignee_name = fields.Char(string='Markdown\'daki Ad')
    assignee_user_id = fields.Many2one('res.users', string='Eşleşen Kullanıcı')
    text = fields.Text(string='Aksiyon', required=True)


class ImportWizardDecision(models.TransientModel):
    _name = 'toplanti.import.wizard.decision'
    _description = 'Wizard Karar Satırı'

    wizard_id = fields.Many2one('toplanti.import.wizard', required=True, ondelete='cascade')
    text = fields.Text(string='Karar', required=True)
