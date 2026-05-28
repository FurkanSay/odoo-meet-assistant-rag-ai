{
    'name': 'Satın Alma Talep Yönetimi',
    'version': '17.0.1.0.0',
    'summary': 'Satın alma talep ve onay süreç yönetimi',
    'description': """
        Çalışanların satın alma talebi oluşturmasını,
        yöneticilerin onaylamasını ve satın alma siparişine
        dönüştürülmesini sağlayan modül.
    """,
    'author': 'ERP Geliştirici',
    'category': 'Purchases',
    'depends': ['base', 'purchase', 'mail'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/talep_views.xml',
        'report/talep_report.xml',
        'report/talep_report_template.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
