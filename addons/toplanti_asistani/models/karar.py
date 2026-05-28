from odoo import models, fields


class Karar(models.Model):
    _name = 'toplanti.karar'
    _description = 'Toplantı Kararı'
    _order = 'sequence asc, id asc'

    toplanti_id = fields.Many2one('toplanti.toplanti', required=True, ondelete='cascade')
    sequence = fields.Integer(string='Sıra', default=10)
    name = fields.Text(string='Karar', required=True)
