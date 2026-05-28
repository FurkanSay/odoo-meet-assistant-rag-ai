{
    'name': 'Toplantı Asistanı',
    'version': '17.0.1.0.0',
    'summary': 'voice-notes-tr-ai markdown çıktısını içe aktarıp aksiyonları görev olarak atar',
    'description': """
voice-notes-tr-ai (https://github.com/FurkanSay/voice-notes-tr-ai) tarafından
üretilen V0.3 markdown formatını içe aktarır, aksiyonları görev yönetimi
modülünde otomatik görev olarak oluşturur.

Faz 1: Markdown import + aksiyon → görev köprüsü
Faz 2: pgvector embedding + RAG chat (geçmiş toplantı sorgulama)
""",
    'author': 'Furkan Say',
    'category': 'Productivity',
    'depends': ['base', 'mail', 'gorev_yonetimi'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/import_wizard_views.xml',
        'wizard/chat_wizard_views.xml',
        'views/toplanti_views.xml',
        'views/menu.xml',
    ],
    'external_dependencies': {
        'python': ['requests'],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
