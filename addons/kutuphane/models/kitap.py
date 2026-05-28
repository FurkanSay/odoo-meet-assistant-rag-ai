from odoo import models, fields


class Kitap(models.Model):
    _name = 'kutuphane.kitap'
    _description = 'Kitap'

    name = fields.Char(string='Kitap Adı', required=True)
    yazar = fields.Char(string='Yazar')
    sayfa_sayisi = fields.Integer(string='Sayfa Sayısı')
    yayin_tarihi = fields.Date(string='Yayın Tarihi')
    aciklama = fields.Text(string='Açıklama')
    durum = fields.Selection([
        ('mevcut', 'Mevcut'),
        ('odunc', 'Ödünç Verildi'),
    ], string='Durum', default='mevcut')
