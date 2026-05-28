# Odoo Report (QWeb PDF) Rehberi

## Rapor Nedir?

Odoo'da rapor = yazdırılabilir PDF çıktısı. Fatura, irsaliye, teklif gibi belgeler hep QWeb ile yapılır.

## Rapor Dosya Yapısı

```
report/
├── gorev_report.xml           → Rapor tanımı (hangi model, hangi template)
└── gorev_report_template.xml  → PDF'in HTML şablonu (nasıl görünsün)
```

---

## 1. Rapor Tanımı (gorev_report.xml)

```xml
<record id="action_report_task" model="ir.actions.report">
```

### Kullanılabilir Alanlar:

| Alan | Açıklama | Örnek |
|------|----------|-------|
| `name` | Yazdır menüsünde görünen isim | `Görev Raporu` |
| `model` | Hangi model için | `task.task` |
| `report_type` | Çıktı tipi | `qweb-pdf` veya `qweb-html` |
| `report_name` | Template referansı | `modul_adi.template_id` |
| `report_file` | Dosya adı (genelde report_name ile aynı) | `modul_adi.template_id` |
| `binding_model_id` | Hangi modele bağla | `ref="model_task_task"` |
| `binding_type` | Bağlantı tipi | `report` (Yazdır menüsüne ekler) |
| `print_report_name` | İndirilen dosyanın adı | `"'Görev_%s' % object.name"` |
| `paperformat_id` | Kağıt boyutu | `ref="paperformat_euro"` |
| `groups_id` | Kim görebilir | `eval="[(4, ref('group_manager'))]"` |

### report_type Seçenekleri:
```
qweb-pdf   → PDF dosyası indirilir (en yaygın)
qweb-html  → Tarayıcıda HTML olarak açılır
```

### print_report_name Örnekleri:
```xml
<!-- İndirilen dosya adı -->
<field name="print_report_name">"'Görev_%s' % object.name"</field>
<!-- Sonuç: Görev_GRV-2026-0001.pdf -->

<field name="print_report_name">"'Fatura_%s_%s' % (object.partner_id.name, object.name)"</field>
<!-- Sonuç: Fatura_AhmetYılmaz_INV-2026-0001.pdf -->
```

---

## 2. PDF Şablonu (gorev_report_template.xml)

### Temel Yapı:

```xml
<template id="report_task_template">
    <t t-call="web.html_container">           ← Sayfa kapsayıcı
        <t t-foreach="docs" t-as="doc">       ← Her kayıt için döngü
            <t t-call="web.external_layout">  ← Şirket başlığı/altbilgi
                <div class="page">            ← Sayfa içeriği
                    ...
                </div>
            </t>
        </t>
    </t>
</template>
```

### Önemli: `docs` nereden geliyor?

```
Kullanıcı 3 görev seçip "Yazdır" → "Görev Raporu" dedi
    ↓
docs = seçili 3 görev kaydı
doc  = döngüdeki mevcut kayıt (foreach ile)
```

---

## 3. QWeb Komutları (Template Dili)

### t-field: Alan Değerini Göster
```xml
<span t-field="doc.name"/>
<!-- Sonuç: GRV-2026/0001 -->

<span t-field="doc.deadline" t-options="{'widget': 'date', 'format': 'dd/MM/yyyy'}"/>
<!-- Sonuç: 15/04/2026 (formatlanmış tarih) -->

<span t-field="doc.progress"/>
<!-- Sonuç: 75 -->

<span t-field="doc.state"/>
<!-- Sonuç: Devam Ediyor (selection'ın görünen değeri) -->

<span t-field="doc.assignee_id"/>
<!-- Sonuç: Ahmet Yılmaz (Many2one'ın name'i) -->
```

### t-esc: Ham Değer Yazdır
```xml
<span t-esc="doc.name"/>
<!-- t-field ile aynı ama formatlama yok -->

<span t-esc="'%.2f' % doc.tutar"/>
<!-- Python format: 1250.50 -->

<span t-esc="doc.tutar" t-options="{'widget': 'monetary'}"/>
<!-- Para birimi ile: ₺1.250,50 -->
```

### t-field vs t-esc Farkı:
```
t-field → Formatlanmış (tarih, para, selection label)
t-esc   → Ham değer (string, sayı olduğu gibi)
```

### t-if / t-elif / t-else: Koşullu Gösterim
```xml
<!-- Basit koşul -->
<t t-if="doc.is_overdue">
    <span class="text-danger">GECİKMİŞ!</span>
</t>

<!-- if-else -->
<t t-if="doc.state == 'done'">
    <span class="badge bg-success">Tamamlandı</span>
</t>
<t t-elif="doc.state == 'in_progress'">
    <span class="badge bg-warning">Devam Ediyor</span>
</t>
<t t-else="">
    <span class="badge bg-secondary">Taslak</span>
</t>

<!-- Alan doluysa göster -->
<t t-if="doc.description">
    <h4>Açıklama</h4>
    <div t-field="doc.description"/>
</t>

<!-- Alan boşsa göster -->
<t t-if="not doc.assignee_id">
    <span class="text-muted">Henüz atanmadı</span>
</t>
```

### t-foreach / t-as: Döngü
```xml
<!-- One2many veya Many2many döngüsü -->
<tr t-foreach="doc.subtask_ids" t-as="sub">
    <td><span t-field="sub.name"/></td>
    <td><span t-field="sub.is_done"/></td>
</tr>

<!-- Döngü değişkenleri (otomatik): -->
<!-- sub_index  → 0, 1, 2, ... (sıfırdan başlar) -->
<!-- sub_first  → True/False (ilk eleman mı?) -->
<!-- sub_last   → True/False (son eleman mı?) -->
<!-- sub_odd    → True/False (tek sırada mı?) -->
<!-- sub_even   → True/False (çift sırada mı?) -->
<!-- sub_size   → Toplam eleman sayısı -->

<tr t-foreach="doc.subtask_ids" t-as="sub">
    <td><t t-esc="sub_index + 1"/></td>  <!-- 1, 2, 3, ... -->
    <td t-att-class="'bg-success' if sub.is_done else ''">
        <span t-field="sub.name"/>
    </td>
</tr>
```

### t-set / t-value: Değişken Tanımla
```xml
<!-- Sayaç -->
<t t-set="counter" t-value="0"/>
<tr t-foreach="doc.subtask_ids" t-as="sub">
    <t t-set="counter" t-value="counter + 1"/>
    <td><t t-esc="counter"/></td>
</tr>

<!-- Toplam hesapla -->
<t t-set="toplam" t-value="sum(doc.subtask_ids.mapped('is_done'))"/>
<span>Tamamlanan: <t t-esc="toplam"/> / <t t-esc="len(doc.subtask_ids)"/></span>
```

### t-att: Dinamik HTML Attribute
```xml
<!-- Dinamik class -->
<div t-att-class="'text-danger' if doc.is_overdue else 'text-success'">
    Durum
</div>

<!-- Dinamik style -->
<div t-att-style="'color: red;' if doc.is_overdue else 'color: green;'">
    Durum
</div>

<!-- Dinamik href -->
<a t-att-href="'/web#id=%d&model=task.task' % doc.id">
    Görevi Aç
</a>
```

### t-call: Başka Template Çağır
```xml
<!-- Odoo'nun hazır layoutları -->
<t t-call="web.html_container"/>        <!-- Sayfa kapsayıcı -->
<t t-call="web.external_layout"/>       <!-- Şirket başlık + altbilgi -->
<t t-call="web.internal_layout"/>       <!-- Başlıksız sayfa -->

<!-- Kendi alt template'ini çağır -->
<t t-call="gorev_yonetimi.subtask_table"/>
```

### t-raw: HTML İçerik (Dikkatli Kullan!)
```xml
<!-- Html alanını render et (XSS riski!) -->
<div t-raw="doc.description"/>
<!-- Güvenli alternatif: -->
<div t-field="doc.description"/>
```

---

## 4. Layout ve Stil

### Kağıt Boyutu:
```xml
<!-- A4 (varsayılan) -->
<field name="paperformat_id" ref="base.paperformat_euro"/>

<!-- Letter (US) -->
<field name="paperformat_id" ref="base.paperformat_us"/>

<!-- Özel kağıt boyutu tanımlama -->
<record id="paperformat_custom" model="report.paperformat">
    <field name="name">Özel Format</field>
    <field name="format">custom</field>
    <field name="page_width">210</field>
    <field name="page_height">148</field>  <!-- A5 boyutu -->
    <field name="margin_top">10</field>
    <field name="margin_bottom">10</field>
    <field name="margin_left">10</field>
    <field name="margin_right">10</field>
</record>
```

### CSS Kullanımı:
```xml
<template id="report_task_template">
    <t t-call="web.html_container">
        <t t-foreach="docs" t-as="doc">
            <t t-call="web.external_layout">
                <div class="page">

                    <!-- Inline CSS -->
                    <style>
                        .task-header { background: #f0f0f0; padding: 10px; }
                        .overdue { color: red; font-weight: bold; }
                        table { width: 100%; border-collapse: collapse; }
                        th, td { border: 1px solid #ddd; padding: 8px; }
                    </style>

                    <div class="task-header">
                        <h2 t-field="doc.title"/>
                    </div>

                </div>
            </t>
        </t>
    </t>
</template>
```

### Bootstrap Sınıfları (Kullanılabilir):
```xml
<!-- Satır/Sütun -->
<div class="row">
    <div class="col-6">Sol</div>
    <div class="col-6">Sağ</div>
</div>

<!-- Tablo -->
<table class="table table-bordered table-sm">
<table class="table table-striped">

<!-- Metin -->
<span class="text-danger">Kırmızı</span>
<span class="text-success">Yeşil</span>
<span class="text-muted">Gri</span>
<strong>Kalın</strong>

<!-- Boşluk -->
<div class="mt-2">Üstten 2 birim boşluk</div>
<div class="mb-4">Alttan 4 birim boşluk</div>
<div class="text-center">Ortalı</div>
<div class="text-end">Sağa yaslı</div>
```

---

## 5. Sık Kullanılan Rapor Kalıpları

### Tablo Raporu (en yaygın):
```xml
<table class="table table-bordered table-sm">
    <thead>
        <tr>
            <th>#</th>
            <th>Ad</th>
            <th class="text-end">Tutar</th>
        </tr>
    </thead>
    <tbody>
        <t t-set="sira" t-value="0"/>
        <t t-set="genel_toplam" t-value="0"/>
        <tr t-foreach="doc.line_ids" t-as="line">
            <t t-set="sira" t-value="sira + 1"/>
            <t t-set="genel_toplam" t-value="genel_toplam + line.tutar"/>
            <td><t t-esc="sira"/></td>
            <td><span t-field="line.name"/></td>
            <td class="text-end"><span t-field="line.tutar"/></td>
        </tr>
    </tbody>
    <tfoot>
        <tr>
            <td colspan="2" class="text-end"><strong>Toplam:</strong></td>
            <td class="text-end"><strong><t t-esc="'%.2f' % genel_toplam"/></strong></td>
        </tr>
    </tfoot>
</table>
```

### İmza Alanı:
```xml
<div class="row mt-5">
    <div class="col-4 text-center">
        <p>_________________________</p>
        <strong>Hazırlayan</strong><br/>
        <span t-field="doc.creator_id"/>
    </div>
    <div class="col-4 text-center">
        <p>_________________________</p>
        <strong>Onaylayan</strong><br/>
        <span t-field="doc.assignee_id"/>
    </div>
    <div class="col-4 text-center">
        <p>_________________________</p>
        <strong>Tarih</strong><br/>
        <span t-field="doc.start_date"/>
    </div>
</div>
```

### Sayfa Sonu (Çoklu Kayıt):
```xml
<t t-foreach="docs" t-as="doc">
    <t t-call="web.external_layout">
        <div class="page">
            <!-- Her kayıt ayrı sayfada -->
        </div>
    </t>
    <!-- Otomatik sayfa sonu (external_layout sayesinde) -->
</t>
```

### Manuel Sayfa Sonu:
```xml
<div style="page-break-after: always;"/>
```

---

## 6. Tarih/Saat Formatlama

```xml
<!-- Varsayılan format -->
<span t-field="doc.start_date"/>
<!-- Sonuç: 04/01/2026 -->

<!-- Özel format -->
<span t-field="doc.start_date" t-options="{'widget': 'date', 'format': 'dd MMMM yyyy'}"/>
<!-- Sonuç: 01 Nisan 2026 -->

<span t-field="doc.create_date" t-options="{'widget': 'datetime', 'format': 'dd/MM/yyyy HH:mm'}"/>
<!-- Sonuç: 01/04/2026 14:30 -->

<!-- Bugünün tarihi -->
<span t-esc="context_timestamp(datetime.datetime.now()).strftime('%d/%m/%Y')"/>
```

---

## 7. Para Birimi Formatlama

```xml
<span t-field="doc.tutar" t-options="{'widget': 'monetary', 'display_currency': doc.currency_id}"/>
<!-- Sonuç: ₺1.250,50 -->
```
