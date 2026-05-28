from odoo import models, fields, api
from odoo.exceptions import UserError
from datetime import date


PRIORITY_SELECTION = [
    ('0', 'Düşük'),
    ('1', 'Orta'),
    ('2', 'Yüksek'),
    ('3', 'Acil'),
]

STATE_SELECTION = [
    ('draft', 'Taslak'),
    ('assigned', 'Atandı'),
    ('in_progress', 'Devam Ediyor'),
    ('done', 'Tamamlandı'),
    ('cancelled', 'İptal'),
]


class Task(models.Model):
    _name = 'task.task'
    _description = 'Task'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'priority desc, create_date desc'

    # --- Basic Fields ---
    name = fields.Char(string='Görev No', readonly=True, default='New', copy=False)
    title = fields.Char(string='Görev Başlığı', required=True, tracking=True)
    description = fields.Html(string='Açıklama')
    attachment = fields.Binary(string='Ek Dosya')
    attachment_name = fields.Char(string='Dosya Adı')

    # --- Dates ---
    start_date = fields.Date(string='Başlangıç Tarihi', default=fields.Date.context_today)
    deadline = fields.Date(string='Bitiş Tarihi', tracking=True)

    # --- Selection ---
    priority = fields.Selection(PRIORITY_SELECTION, string='Öncelik', default='1', tracking=True)
    state = fields.Selection(STATE_SELECTION, string='Durum', default='draft', tracking=True)

    # --- Relations ---
    category_id = fields.Many2one('task.category', string='Kategori')
    creator_id = fields.Many2one('res.users', string='Oluşturan', default=lambda self: self.env.user, readonly=True)
    assignee_id = fields.Many2one('res.users', string='Atanan Kişi', tracking=True)
    tag_ids = fields.Many2many('task.category', 'task_tag_rel', 'task_id', 'category_id', string='Etiketler')

    # --- Subtasks ---
    subtask_ids = fields.One2many('task.subtask', 'task_id', string='Alt Görevler')

    # --- Computed ---
    progress = fields.Integer(string='İlerleme (%)', compute='_compute_progress', store=True)
    elapsed_days = fields.Integer(string='Geçen Gün', compute='_compute_elapsed_days', store=True)
    is_overdue = fields.Boolean(string='Gecikti mi?', compute='_compute_is_overdue', store=True)

    # --- Compute Methods ---

    @api.depends('subtask_ids.is_done')
    def _compute_progress(self):
        for rec in self:
            if not rec.subtask_ids:
                rec.progress = 0
                continue
            total = len(rec.subtask_ids)
            done = len(rec.subtask_ids.filtered('is_done'))
            rec.progress = int((done / total) * 100)

    @api.depends('start_date')
    def _compute_elapsed_days(self):
        today = date.today()
        for rec in self:
            rec.elapsed_days = (today - rec.start_date).days if rec.start_date else 0

    @api.depends('deadline', 'state')
    def _compute_is_overdue(self):
        today = date.today()
        for rec in self:
            rec.is_overdue = (
                bool(rec.deadline)
                and rec.state not in ('done', 'cancelled')
                and today > rec.deadline
            )

    # --- Onchange ---

    @api.onchange('assignee_id')
    def _onchange_assignee_id(self):
        if self.assignee_id and self.state == 'draft':
            self.state = 'assigned'

    # --- Constraints ---

    @api.constrains('deadline', 'start_date')
    def _check_dates(self):
        for rec in self:
            if rec.deadline and rec.start_date and rec.deadline < rec.start_date:
                raise UserError('Bitiş tarihi başlangıç tarihinden önce olamaz!')

    # --- CRUD Overrides ---

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('task.task') or 'New'
        return super().create(vals_list)

    # --- Actions ---

    def action_assign(self):
        for rec in self:
            if not rec.assignee_id:
                raise UserError('Önce bir kişi atayın!')
            rec.state = 'assigned'

    def action_start(self):
        self.write({'state': 'in_progress'})

    def action_done(self):
        self.write({'state': 'done'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})
