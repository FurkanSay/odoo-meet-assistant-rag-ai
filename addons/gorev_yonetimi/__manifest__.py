{
    'name': 'Görev Yönetimi',
    'version': '17.0.1.0.0',
    'summary': 'Görev oluşturma, atama ve takip sistemi',
    'author': 'Furkan Say',
    'category': 'Project',
    'depends': ['base', 'mail'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/kategori_views.xml',
        'views/gorev_views.xml',
        'report/gorev_report.xml',
        'report/gorev_report_template.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
