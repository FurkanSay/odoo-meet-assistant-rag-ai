# Odoo __manifest__.py Rehberi

## Manifest Nedir?

Modülün kimlik kartı. Odoo bu dosyayı okuyarak modülü tanır, bağımlılıklarını yükler ve dosyalarını işler.

---

## Tüm Kullanılabilir Alanlar

```python
{
    # ==========================================
    # ZORUNLU ALANLAR
    # ==========================================

    'name': 'Modül Adı',
    # Uygulamalar listesinde görünen isim
    # Örnek: 'Görev Yönetimi', 'Harcama Takibi'

    'version': '17.0.1.0.0',
    # Format: odoo_versiyonu.major.minor.patch.alt_patch
    # 17.0 = Odoo 17 için
    # 1.0.0 = Senin versiyonun
    # Güncelleme yapınca artır: 17.0.1.0.1 → 17.0.1.1.0 → 17.0.2.0.0

    # ==========================================
    # AÇIKLAMA ALANLARI
    # ==========================================

    'summary': 'Kısa açıklama (bir satır)',
    # Uygulamalar listesinde modül adının altında görünür

    'description': """
        Uzun açıklama.
        Birden fazla satır olabilir.
        Markdown DESTEKLEMEZ, düz metin veya HTML.
    """,
    # Modül bilgisi sayfasında görünür

    'author': 'Yazar Adı',
    # Tek kişi: 'Furkan Say'
    # Birden fazla: 'Furkan Say, Şirket Adı'

    'website': 'https://www.example.com',
    # Yazarın web sitesi

    'license': 'LGPL-3',
    # Zorunlu. Seçenekler:
    # 'LGPL-3'   → En yaygın (açık kaynak)
    # 'GPL-3'    → Daha katı açık kaynak
    # 'AGPL-3'   → En katı açık kaynak
    # 'OEEL-1'   → Odoo Enterprise lisansı
    # 'OPL-1'    → Odoo Proprietary License

    # ==========================================
    # KATEGORİ ve SIRALAMA
    # ==========================================

    'category': 'Project',
    # Uygulamalar listesinde filtreleme kategorisi
    # Yaygın kategoriler:
    # 'Accounting'        → Muhasebe
    # 'Sales'             → Satış
    # 'Purchases'         → Satınalma
    # 'Inventory'         → Stok/Depo
    # 'Manufacturing'     → Üretim
    # 'Human Resources'   → İnsan Kaynakları
    # 'Project'           → Proje
    # 'Website'           → Web sitesi
    # 'Marketing'         → Pazarlama
    # 'Productivity'      → Üretkenlik
    # 'Administration'    → Yönetim
    # 'Uncategorized'     → Kategorisiz

    'sequence': 100,
    # Uygulamalar listesinde sıralama
    # Küçük sayı = önce görünür

    # ==========================================
    # BAĞIMLILIKLAR
    # ==========================================

    'depends': ['base', 'mail', 'hr'],
    # Bu modül hangi modüllere ihtiyaç duyuyor?
    # Kurulum sırasında otomatik yüklenir
    #
    # Yaygın depends:
    # 'base'         → Her zaman (res.users, res.partner)
    # 'mail'         → mail.thread kullanıyorsan (chatter)
    # 'hr'           → hr.employee, hr.department kullanıyorsan
    # 'purchase'     → purchase.order kullanıyorsan
    # 'sale'         → sale.order kullanıyorsan
    # 'stock'        → stock.picking kullanıyorsan
    # 'account'      → account.move (fatura) kullanıyorsan
    # 'product'      → product.product kullanıyorsan
    # 'contacts'     → res.partner genişletmeleri
    # 'web'          → JavaScript/widget özelleştirmeleri

    # ==========================================
    # VERİ DOSYALARI
    # ==========================================

    'data': [
        # SIRA ÖNEMLİ! Bağımlılıklara göre sırala:
        # 1. Önce güvenlik (gruplar tanımlansın)
        'security/security.xml',
        # 2. Sonra erişim (gruplar tanımlı olmalı)
        'security/ir.model.access.csv',
        # 3. Sonra view'lar (modeller yüklü olmalı)
        'views/kategori_views.xml',
        'views/gorev_views.xml',
        # 4. Sonra raporlar
        'report/gorev_report.xml',
        'report/gorev_report_template.xml',
        # 5. Başlangıç verileri
        'data/demo_data.xml',
    ],
    # Modül kurulurken/güncellenirken yüklenecek dosyalar
    # XML ve CSV dosyaları olabilir

    'demo': [
        'demo/demo_data.xml',
    ],
    # Sadece demo modu açıkken yüklenir
    # Test/geliştirme verileri buraya

    # ==========================================
    # VARLIKLAR (Assets)
    # ==========================================

    'assets': {
        'web.assets_backend': [
            'modul_adi/static/src/js/custom.js',
            'modul_adi/static/src/css/custom.css',
            'modul_adi/static/src/xml/templates.xml',
        ],
        'web.assets_frontend': [
            'modul_adi/static/src/js/frontend.js',
        ],
    },
    # JavaScript, CSS, QWeb template dosyaları
    # Backend = Odoo arayüzü
    # Frontend = Website (portal)

    # ==========================================
    # MODÜL TİPİ
    # ==========================================

    'installable': True,
    # Kurulabilir mi? False yaparsan uygulamalar listesinde çıkmaz
    # Eski/deprecated modüller için False yapılır

    'application': True,
    # Uygulama mı? True = uygulamalar listesinde kendi başına görünür
    # False = sadece bağımlılık olarak kurulur, listede çıkmaz
    # Modülün: True  → Satış, İK, Stok gibi ana uygulama
    #          False → Küçük eklenti, yardımcı modül

    'auto_install': False,
    # Otomatik kurulma. True yaparsın ve depends'teki TÜM modüller
    # kuruluysa bu modül de otomatik kurulur.
    # Örnek: sale_stock modülü → depends: ['sale', 'stock']
    #        auto_install: True → sale VE stock kuruluysa otomatik kurulur
    # Genelde False bırakılır

    # ==========================================
    # HARICI BAĞIMLILIKLAR
    # ==========================================

    'external_dependencies': {
        'python': ['requests', 'pillow'],
        # pip ile kurulması gereken Python paketleri
        # Modül kurulurken kontrol edilir, yoksa hata verir

        'bin': ['wkhtmltopdf'],
        # Sistem seviyesinde olması gereken programlar
    },

    # ==========================================
    # GÖRSELler
    # ==========================================

    'icon': 'modul_adi/static/description/icon.png',
    # Modül ikonu (128x128 PNG)

    'images': [
        'static/description/banner.png',
    ],
    # Modül sayfasında gösterilen ekran görüntüleri

    # ==========================================
    # SON KULLANICI LİSANS / FİYAT (Odoo App Store)
    # ==========================================

    'price': 0,
    # App Store fiyatı (0 = ücretsiz)

    'currency': 'EUR',
    # Para birimi
}
```

---

## Minimal Manifest (En Az Ne Yazmalısın)

```python
{
    'name': 'Modül Adı',
    'version': '17.0.1.0.0',
    'depends': ['base'],
    'data': [],
    'installable': True,
    'license': 'LGPL-3',
}
```

---

## Gerçek Proje Manifest Örneği

```python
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
```

---

## data Sırası Neden Önemli?

```
YANLIŞ SIRA:
  views/gorev_views.xml     ← groups="group_manager" kullanıyor
  security/security.xml     ← group_manager burada tanımlı
  → HATA: group_manager henüz yok!

DOĞRU SIRA:
  security/security.xml     ← Önce grupları tanımla
  security/ir.model.access.csv ← Sonra erişim ver
  views/gorev_views.xml     ← Son olarak view'ları yükle
```

Kural: **Bağımlı olan dosya, bağımlılığından SONRA gelmeli.**
