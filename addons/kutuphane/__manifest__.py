{
    'name': 'Kütüphane Yönetimi',
    'version': '17.0.1.0.0',
    'summary': 'Basit bir kitap yönetim modülü',
    'description': 'Odoo öğrenmek için basit kütüphane modülü',
    'author': 'Ben',
    'category': 'Eğitim',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/kitap_views.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
