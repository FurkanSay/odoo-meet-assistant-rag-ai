from odoo import models, fields, api
from odoo.exceptions import UserError


class SatinAlmaTalep(models.Model):
    _name = 'satin.alma.talep'
    _description = 'Satın Alma Talebi'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(
        string='Talep No',
        readonly=True,
        default='Yeni',
        copy=False,
    )
    talep_eden_id = fields.Many2one(
        'res.users',
        string='Talep Eden',
        default=lambda self: self.env.user,
        readonly=True,
        tracking=True,
    )
    departman = fields.Char(
        string='Departman',
        tracking=True,
    )
    tarih = fields.Date(
        string='Talep Tarihi',
        default=fields.Date.context_today,
        readonly=True,
    )
    son_tarih = fields.Date(
        string='İhtiyaç Tarihi',
        required=True,
        tracking=True,
    )
    aciklama = fields.Text(string='Açıklama')
    state = fields.Selection([
        ('taslak', 'Taslak'),
        ('beklemede', 'Onay Bekliyor'),
        ('onaylandi', 'Onaylandı'),
        ('reddedildi', 'Reddedildi'),
        ('satin_alma', 'Satın Alma Oluşturuldu'),
        ('iptal', 'İptal'),
    ], string='Durum', default='taslak', tracking=True)

    satirlar = fields.One2many(
        'satin.alma.talep.satir',
        'talep_id',
        string='Talep Satırları',
    )
    toplam_tutar = fields.Float(
        string='Toplam Tutar',
        compute='_compute_toplam_tutar',
        store=True,
    )
    onaylayan_id = fields.Many2one(
        'res.users',
        string='Onaylayan',
        readonly=True,
        tracking=True,
    )
    red_nedeni = fields.Text(string='Red Nedeni', readonly=True)
    purchase_order_id = fields.Many2one(
        'purchase.order',
        string='Satın Alma Siparişi',
        readonly=True,
    )

    @api.depends('satirlar.toplam')
    def _compute_toplam_tutar(self):
        for rec in self:
            rec.toplam_tutar = sum(rec.satirlar.mapped('toplam'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Yeni') == 'Yeni':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'satin.alma.talep'
                ) or 'Yeni'
        return super().create(vals_list)

    def action_onaya_gonder(self):
        for rec in self:
            if not rec.satirlar:
                raise UserError('En az bir talep satırı eklemelisiniz!')
            rec.state = 'beklemede'

    def action_onayla(self):
        for rec in self:
            rec.state = 'onaylandi'
            rec.onaylayan_id = self.env.user

    def action_reddet(self):
        for rec in self:
            rec.state = 'reddedildi'

    def action_iptal(self):
        for rec in self:
            rec.state = 'iptal'

    def action_taslaga_don(self):
        for rec in self:
            rec.state = 'taslak'
            rec.red_nedeni = False

    def action_satin_alma_olustur(self):
        """Onaylanan talebi satın alma siparişine dönüştürür."""
        for rec in self:
            if rec.state != 'onaylandi':
                raise UserError('Sadece onaylanmış talepler siparişe dönüştürülebilir!')

            po_lines = []
            for satir in rec.satirlar:
                po_lines.append((0, 0, {
                    'product_id': satir.urun_id.id,
                    'product_qty': satir.miktar,
                    'price_unit': satir.birim_fiyat,
                }))

            po = self.env['purchase.order'].create({
                'partner_id': self.env.ref('base.main_partner').id,
                'origin': rec.name,
                'order_line': po_lines,
            })
            rec.purchase_order_id = po.id
            rec.state = 'satin_alma'

            return {
                'type': 'ir.actions.act_window',
                'res_model': 'purchase.order',
                'res_id': po.id,
                'view_mode': 'form',
                'target': 'current',
            }


class SatinAlmaTalepSatir(models.Model):
    _name = 'satin.alma.talep.satir'
    _description = 'Satın Alma Talep Satırı'

    talep_id = fields.Many2one(
        'satin.alma.talep',
        string='Talep',
        ondelete='cascade',
    )
    urun_id = fields.Many2one(
        'product.product',
        string='Ürün',
        required=True,
    )
    aciklama = fields.Char(string='Açıklama')
    miktar = fields.Float(string='Miktar', required=True, default=1.0)
    birim_id = fields.Many2one(
        'uom.uom',
        string='Birim',
        related='urun_id.uom_id',
        readonly=True,
    )
    birim_fiyat = fields.Float(string='Tahmini Birim Fiyat')
    toplam = fields.Float(
        string='Toplam',
        compute='_compute_toplam',
        store=True,
    )

    @api.depends('miktar', 'birim_fiyat')
    def _compute_toplam(self):
        for rec in self:
            rec.toplam = rec.miktar * rec.birim_fiyat
