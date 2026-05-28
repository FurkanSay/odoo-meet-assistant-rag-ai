# Odoo Security Rehberi

## Güvenlik Katmanları

```
Katman 1: ir.model.access.csv  → KİM hangi TABLOYA erişebilir?
Katman 2: ir.rule               → KİM hangi KAYITLARI görebilir?
Katman 3: groups (view'da)      → KİM hangi BUTONU/MENÜYÜ görebilir?
Katman 4: Metot kontrolü        → KİM hangi İŞLEMİ yapabilir?
```

---

## 1. security.xml İçinde Kullanılabilecek Her Şey

### A) ir.module.category — Grup Kategorisi

Kullanıcı formunda başlık oluşturur.

```xml
<record id="module_category_xxx" model="ir.module.category">
    <field name="name">Başlık</field>
    <field name="sequence">50</field>       <!-- Sıralama -->
    <field name="description">Açıklama</field>
    <field name="parent_id" ref="base.module_category_sales"/>  <!-- Üst kategori -->
    <field name="visible">True</field>      <!-- Kullanıcı formunda görünsün mü -->
</record>
```

### B) res.groups — Güvenlik Grubu

```xml
<record id="group_xxx" model="res.groups">
    <field name="name">Grup Adı</field>
    <field name="category_id" ref="module_category_xxx"/>  <!-- Hangi başlık altında -->

    <!-- Alt grup yetkilerini otomatik ver -->
    <field name="implied_ids" eval="[(4, ref('group_user'))]"/>

    <!-- Bu gruba dahil kullanıcılar -->
    <field name="users" eval="[(4, ref('base.user_admin'))]"/>

    <!-- Paylaşım grubu mu? (portal gibi) -->
    <field name="share">False</field>

    <!-- Bu gruba ait menüler (menüler otomatik da bağlanabilir) -->
    <field name="menu_access" eval="[(4, ref('menu_xxx'))]"/>

    <!-- Bu gruba ait view'lar -->
    <field name="view_access" eval="[(4, ref('view_xxx'))]"/>
</record>
```

### Grup Hiyerarşisi Örnekleri:
```xml
<!-- Kullanıcı < Yönetici < Admin -->

<!-- Temel grup -->
<record id="group_user" model="res.groups">
    <field name="name">Kullanıcı</field>
</record>

<!-- Yönetici: Kullanıcı yetkilerini de alır -->
<record id="group_manager" model="res.groups">
    <field name="name">Yönetici</field>
    <field name="implied_ids" eval="[(4, ref('group_user'))]"/>
</record>

<!-- Admin: Yönetici yetkilerini de alır (dolayısıyla Kullanıcı'yı da) -->
<record id="group_admin" model="res.groups">
    <field name="name">Admin</field>
    <field name="implied_ids" eval="[(4, ref('group_manager'))]"/>
</record>

<!-- Sonuç hiyerarşisi:
     Admin → Yönetici + Kullanıcı yetkilerini alır
     Yönetici → Kullanıcı yetkilerini alır
     Kullanıcı → Sadece kendi yetkileri -->
```

### Mevcut Gruplara Ekleme:
```xml
<!-- Tüm dahili kullanıcılara otomatik ver -->
<record id="base.group_user" model="res.groups">
    <field name="implied_ids" eval="[(4, ref('group_user'))]"/>
</record>

<!-- Admin kullanıcısını gruba ekle -->
<record id="group_manager" model="res.groups">
    <field name="users" eval="[(4, ref('base.user_admin'))]"/>
</record>
```

### C) ir.sequence — Otomatik Numara Üretici

```xml
<record id="seq_xxx" model="ir.sequence">
    <field name="name">Görünen İsim</field>
    <field name="code">model.adi</field>        <!-- Python'da next_by_code() ile çağır -->
    <field name="prefix">GRV-%(year)s/</field>  <!-- Ön ek -->
    <field name="suffix"></field>                <!-- Son ek -->
    <field name="padding">4</field>             <!-- Hane sayısı: 0001 -->
    <field name="number_next">1</field>         <!-- Başlangıç numarası -->
    <field name="number_increment">1</field>    <!-- Artış miktarı -->
    <field name="company_id" ref="base.main_company"/>  <!-- Şirkete özel -->
</record>
```

### Prefix/Suffix Değişkenleri:
```
%(year)s    → 2026
%(month)s   → 04
%(day)s     → 01
%(h24)s     → 14 (saat)
%(min)s     → 30 (dakika)
%(sec)s     → 45 (saniye)
%(y)s       → 26 (kısa yıl)
%(doy)s     → 091 (yılın kaçıncı günü)
%(woy)s     → 14 (yılın kaçıncı haftası)
```

### Prefix Örnekleri:
```xml
<field name="prefix">GRV-%(year)s/</field>       → GRV-2026/0001
<field name="prefix">INV/%(year)s/%(month)s/</field> → INV/2026/04/0001
<field name="prefix">TSK-</field>                 → TSK-0001
<field name="prefix">%(y)s-</field>               → 26-0001
```

### D) ir.rule — Record Rules (Kayıt Kuralları)

```xml
<record id="rule_xxx" model="ir.rule">
    <field name="name">Kural açıklaması</field>
    <field name="model_id" ref="model_xxx_xxx"/>    <!-- Hangi tablo -->
    <field name="groups" eval="[(4, ref('group_user'))]"/>  <!-- Hangi grup -->
    <field name="domain_force">[('field', 'op', value)]</field>  <!-- Filtre -->
    <field name="perm_read">True</field>     <!-- Okumaya uygula -->
    <field name="perm_write">True</field>    <!-- Yazmaya uygula -->
    <field name="perm_create">True</field>   <!-- Oluşturmaya uygula -->
    <field name="perm_unlink">True</field>   <!-- Silmeye uygula -->
    <field name="active">True</field>        <!-- Kural aktif mi -->
</record>
```

### Domain Force Örnekleri:

```xml
<!-- Kendi kayıtlarını gör -->
[('user_id', '=', user.id)]

<!-- Kendi şirketinin kayıtlarını gör -->
[('company_id', '=', user.company_id.id)]

-- Kendi departmanının kayıtlarını gör -->
[('department_id.manager_id.user_id', '=', user.id)]

<!-- Herkesinkini gör (filtre yok) -->
[(1, '=', 1)]

<!-- VEYA: Kendinin veya kendine atananları gör -->
['|', ('creator_id', '=', user.id), ('assignee_id', '=', user.id)]

<!-- VE + VEYA: Aktif VE (kendinin VEYA departmanının) -->
['&', ('active', '=', True), '|', ('user_id', '=', user.id), ('department_id.manager_id.user_id', '=', user.id)]

<!-- Belirli durumdakileri düzenleyebilsin -->
[('state', 'in', ['draft', 'assigned'])]

<!-- Sadece taslak silinebilsin -->
[('state', '=', 'draft')]
```

### Domain Operatörleri:
```
=          eşit
!=         eşit değil
>          büyük
<          küçük
>=         büyük eşit
<=         küçük eşit
like       içinde geçen (büyük/küçük harf duyarlı)
ilike      içinde geçen (büyük/küçük harf fark etmez)
in         listede var mı: ('state', 'in', ['draft', 'done'])
not in     listede yok mu
=like      SQL LIKE
=ilike     SQL ILIKE
child_of   alt kayıtlar (hiyerarşi): ('department_id', 'child_of', user.department_id.id)
parent_of  üst kayıtlar (hiyerarşi)
```

### Domain Mantık Operatörleri:
```
'&'   → VE (varsayılan, yan yana yazınca da VE olur)
'|'   → VEYA
'!'   → DEĞİL

Polonyalı notasyon (prefix):
['|', A, B]           → A VEYA B
['&', A, B]           → A VE B
['!', A]              → A DEĞİL
['|', A, '&', B, C]   → A VEYA (B VE C)
['&', '|', A, B, C]   → (A VEYA B) VE C
```

---

## 2. ir.model.access.csv Kuralları

### Dosya Adı:
Her zaman `ir.model.access.csv` olmalı. Odoo bu ismi arar.

### Sütunlar:
```
id           → Benzersiz isim (sen verirsin, herhangi bir şey olabilir)
name         → Açıklama (herhangi bir şey olabilir)
model_id:id  → Hangi tablo: model_ + tablo adı (noktalar → alt çizgi)
group_id:id  → Hangi grup: security.xml'deki grup id'si (boş = herkes)
perm_read    → 1=okuyabilir, 0=okuyamaz
perm_write   → 1=yazabilir, 0=yazamaz
perm_create  → 1=oluşturabilir, 0=oluşturamaz
perm_unlink  → 1=silebilir, 0=silemez
```

### model_id Nasıl Oluşturulur:
```
task.task          → model_task_task
task.category      → model_task_category
task.subtask       → model_task_subtask
hr.employee        → model_hr_employee
sale.order         → model_sale_order
sale.order.line    → model_sale_order_line
```

### Yaygın Kalıplar:
```csv
# Herkes okuyabilir (group boş)
access_public,task.public,model_task_task,,1,0,0,0

# Kullanıcı: oku + yaz + oluştur (silemez)
access_user,task.user,model_task_task,group_user,1,1,1,0

# Yönetici: her şey
access_manager,task.manager,model_task_task,group_manager,1,1,1,1

# Readonly (sadece oku)
access_readonly,task.readonly,model_task_category,group_user,1,0,0,0
```

---

## 3. Odoo'nun Hazır Grupları (ref ile kullanabilirsin)

```xml
ref('base.group_user')          → Dahili Kullanıcı (Internal User)
ref('base.group_system')        → Ayarlar (Administration)
ref('base.group_erp_manager')   → Erişim Hakları (Access Rights)
ref('base.group_no_one')        → Teknik Özellikler (gizli grup)
ref('base.group_public')        → Herkese Açık (Public)
ref('base.group_portal')        → Portal Kullanıcısı
ref('base.user_admin')          → Admin kullanıcısı
ref('base.user_root')           → Root kullanıcısı (__system__)
```
