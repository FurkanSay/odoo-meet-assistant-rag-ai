from odoo import models, fields


class TaskInherit(models.Model):
    _inherit = 'task.task'

    toplanti_id = fields.Many2one(
        'toplanti.toplanti',
        string='Kaynak Toplantı',
        ondelete='set null',
        help='Bu görevin oluşturulduğu toplantı (varsa)',
    )
