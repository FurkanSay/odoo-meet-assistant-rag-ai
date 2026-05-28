# Odoo Views Rehberi

## View Nedir?

View = ekranın XML tanımı. Her view 3 parçadan oluşur:

```
1. RECORD (ir.ui.view)      → Ekranın kendisi (form, tree, kanban...)
2. ACTION (ir.actions.act_window) → "Bu ekranı aç" komutu
3. MENUITEM                  → Menüde görünsün
```

---

## 1. FORM VIEW — Tek Kayıt Düzenleme

### Temel Yapı:
```xml
<form>
    <header>...</header>        <!-- Butonlar + statusbar -->
    <sheet>                     <!-- Ana içerik -->
        <div class="oe_title">  <!-- Başlık -->
        <group>                 <!-- Alanlar -->
        <notebook>              <!-- Sekmeler -->
    </sheet>
    <div class="oe_chatter">    <!-- Mesaj takibi -->
</form>
```

### Header İçinde Kullanılabilenler:

```xml
<header>
    <!-- BUTON -->
    <button name="metot_adi"           <!-- Python fonksiyon adı -->
            string="Buton Yazısı"     <!-- Ekranda görünen -->
            type="object"              <!-- Python çağır (her zaman bu) -->
            class="btn-primary"        <!-- Renk -->
            invisible="state != 'draft'"  <!-- Ne zaman gizle -->
            groups="modul.group_id"    <!-- Kim görsün -->
            confirm="Emin misiniz?"    <!-- Onay penceresi -->
            icon="fa-check"            <!-- FontAwesome ikon -->
    />

    <!-- BUTON RENKLERİ -->
    <!-- class="btn-primary"   → Mavi (ana aksiyon) -->
    <!-- class="btn-success"   → Yeşil (olumlu: onayla, tamamla) -->
    <!-- class="btn-danger"    → Kırmızı (olumsuz: iptal, sil) -->
    <!-- class="btn-warning"   → Turuncu (uyarı) -->
    <!-- class="btn-secondary" → Gri (ikincil) -->
    <!-- class yok              → Beyaz (düz link) -->

    <!-- STATUSBAR -->
    <field name="state" widget="statusbar"
           statusbar_visible="draft,confirmed,done"/>
    <!-- statusbar_visible = hangi durumlar gösterilsin -->
</header>
```

### Sheet İçinde Kullanılabilenler:

```xml
<sheet>
    <!-- BAŞLIK -->
    <div class="oe_title">
        <label for="name"/>           <!-- Alan etiketi -->
        <h1><field name="name"/></h1> <!-- Büyük font -->
        <h2><field name="title"/></h2>
    </div>

    <!-- ALERT (uyarı kutusu) -->
    <div class="alert alert-warning" role="alert" invisible="not is_overdue">
        Bu görev gecikmiş!
    </div>

    <!-- BUTON KUTUSU (sağ üst köşe) -->
    <div class="oe_button_box" name="button_box">
        <button class="oe_stat_button" type="object"
                name="action_view_subtasks" icon="fa-tasks">
            <field name="subtask_count" string="Alt Görev" widget="statinfo"/>
        </button>
    </div>

    <!-- RESİM (sağ üst köşe) -->
    <field name="image" widget="image" class="oe_avatar"/>

    <!-- ALANLAR - Group ile düzenleme -->
    <group>                          <!-- Tam genişlik -->
        <group string="Sol Başlık">  <!-- Sol sütun (%50) -->
            <field name="alan1"/>
            <field name="alan2"/>
        </group>
        <group string="Sağ Başlık">  <!-- Sağ sütun (%50) -->
            <field name="alan3"/>
            <field name="alan4"/>
        </group>
    </group>

    <!-- Tek sütun (tam genişlik) -->
    <group>
        <field name="aciklama"/>
    </group>

    <!-- SEKMELER -->
    <notebook>
        <page string="Sekme 1" name="tab1">
            ...
        </page>
        <page string="Sekme 2" name="tab2" invisible="state == 'draft'">
            <!-- Sadece taslak dışında görünsün -->
        </page>
    </notebook>
</sheet>
```

---

## 2. FIELD — Alan Gösterimi

### Temel Kullanım:
```xml
<field name="alan_adi"/>
```

### Parametreler:
```xml
<field name="alan"
       string="Özel Etiket"          <!-- Varsayılan etiketi değiştir -->
       readonly="state != 'draft'"   <!-- Ne zaman salt okunur -->
       invisible="state == 'done'"   <!-- Ne zaman gizle -->
       required="state == 'confirmed'" <!-- Ne zaman zorunlu -->
       placeholder="İpucu metni..."  <!-- Boşken görünen metin -->
       widget="xxx"                  <!-- Özel görünüm -->
       groups="modul.group_id"       <!-- Kim görsün -->
       nolabel="1"                   <!-- Etiketi gizle -->
       colspan="2"                   <!-- 2 sütun kapla -->
       class="oe_inline"             <!-- Satır içi gösterim -->
       domain="[('active','=',True)]" <!-- Many2one filtresi -->
       context="{'default_x': 1}"    <!-- Varsayılan değer gönder -->
       options="{'no_create': True}"  <!-- Yeni oluşturmayı kapat -->
/>
```

### Widget Listesi:

```xml
<!-- METİN -->
<field name="x" widget="char"/>           <!-- Varsayılan metin -->
<field name="x" widget="text"/>           <!-- Çok satırlı metin -->
<field name="x" widget="html"/>           <!-- Zengin metin editörü -->
<field name="x" widget="url"/>            <!-- Tıklanabilir link -->
<field name="x" widget="email"/>          <!-- Tıklanabilir e-posta -->
<field name="x" widget="phone"/>          <!-- Tıklanabilir telefon -->
<field name="x" widget="char_emojis"/>    <!-- Emoji destekli metin -->
<field name="x" widget="CopyClipboardChar"/> <!-- Kopyala butonu -->

<!-- SAYI -->
<field name="x" widget="integer"/>        <!-- Tam sayı -->
<field name="x" widget="float"/>          <!-- Ondalıklı -->
<field name="x" widget="monetary"/>       <!-- Para birimi: ₺1.250,50 -->
<field name="x" widget="percentage"/>     <!-- Yüzde: %75 -->
<field name="x" widget="progressbar"/>    <!-- İlerleme çubuğu -->
<field name="x" widget="float_time"/>     <!-- Saat: 1.5 → 01:30 -->

<!-- TARİH -->
<field name="x" widget="date"/>           <!-- Tarih seçici -->
<field name="x" widget="daterange"/>      <!-- Tarih aralığı -->
<field name="x" widget="remaining_days"/> <!-- "3 gün kaldı" -->

<!-- BOOLEAN -->
<field name="x" widget="boolean"/>        <!-- Checkbox -->
<field name="x" widget="boolean_toggle"/> <!-- Açma/kapama butonu -->
<field name="x" widget="boolean_favorite"/> <!-- Yıldız ★ -->

<!-- SEÇİM -->
<field name="x" widget="selection"/>      <!-- Dropdown -->
<field name="x" widget="radio"/>          <!-- Radio butonlar -->
<field name="x" widget="statusbar"/>      <!-- Durum çubuğu -->
<field name="x" widget="priority"/>       <!-- ★★★ yıldız (Selection için) -->
<field name="x" widget="badge"/>          <!-- Renkli etiket -->
<field name="x" widget="label_selection"/> <!-- Renkli label -->

<!-- İLİŞKİ -->
<field name="x" widget="many2one"/>       <!-- Dropdown (varsayılan) -->
<field name="x" widget="many2one_avatar"/> <!-- Profil resimli -->
<field name="x" widget="many2many_tags"/> <!-- [Tag1 ✕] [Tag2 ✕] -->
<field name="x" widget="many2many_tags_avatar"/> <!-- Resimli etiketler -->
<field name="x" widget="many2many_checkboxes"/> <!-- ☑ A  ☑ B  ☐ C -->
<field name="x" widget="selection"/>      <!-- Many2one'ı dropdown yap -->

<!-- DOSYA -->
<field name="x" widget="binary"/>         <!-- Dosya yükleme -->
<field name="x" widget="image"/>          <!-- Resim yükleme + önizleme -->

<!-- ÖZEL -->
<field name="x" widget="color"/>          <!-- Renk seçici -->
<field name="x" widget="handle"/>         <!-- ≡ Sürükle bırak tutamacı -->
<field name="x" widget="statinfo"/>       <!-- İstatistik butonu -->
<field name="x" widget="domain"/>         <!-- Domain editörü -->
```

### Many2one Options:
```xml
<field name="partner_id"
       options="{
           'no_create': True,            <!-- "Oluştur" seçeneğini kapat -->
           'no_create_edit': True,        <!-- "Oluştur ve Düzenle" kapat -->
           'no_open': True,              <!-- Tıklayınca açma -->
           'no_quick_create': True       <!-- Hızlı oluşturma kapat -->
       }"/>
```

---

## 3. TREE VIEW — Liste Görünümü

```xml
<tree decoration-danger="is_overdue == True"
      decoration-success="state == 'done'"
      decoration-warning="state == 'in_progress'"
      decoration-info="state == 'assigned'"
      decoration-muted="state == 'cancelled'"
      decoration-bf="priority == '3'"
      decoration-it="state == 'draft'"
      default_order="create_date desc"
      editable="bottom"
      multi_edit="1"
      expand="1">

    <field name="name"/>
    <field name="state" widget="badge"
           decoration-success="state == 'done'"
           decoration-danger="state == 'cancelled'"/>

    <!-- Gizli sütun (filtreleme için lazım ama gösterme) -->
    <field name="is_overdue" column_invisible="1"/>

    <!-- Koşullu gizle -->
    <field name="deadline" optional="show"/>   <!-- Göster/gizle seçeneği -->
    <field name="creator_id" optional="hide"/> <!-- Varsayılan gizli -->

    <!-- Gruplama toplamı -->
    <field name="amount" sum="Toplam"/>        <!-- Alt toplam göster -->
    <field name="amount" avg="Ortalama"/>      <!-- Ortalama göster -->
</tree>
```

### Decoration (Satır Renklendirme):
```
decoration-danger   → Kırmızı metin
decoration-success  → Yeşil metin
decoration-warning  → Turuncu metin
decoration-info     → Mavi metin
decoration-muted    → Gri metin
decoration-bf       → Kalın (bold)
decoration-it       → İtalik
```

### Tree Parametreleri:
```
editable="bottom"  → Satır içi düzenleme (form açmadan)
editable="top"     → Yeni satır üstte
multi_edit="1"     → Çoklu düzenleme (birden fazla satır seç + düzenle)
default_order      → Varsayılan sıralama
expand="1"         → Gruplar açık başlasın
```

---

## 4. KANBAN VIEW — Kart Görünümü

```xml
<kanban default_group_by="state"
        quick_create="false"
        group_create="false"
        archivable="false"
        records_draggable="true">

    <!-- Kanban'da kullanılacak alanları tanımla -->
    <field name="name"/>
    <field name="state"/>
    <field name="priority"/>

    <!-- Kart şablonu -->
    <templates>
        <t t-name="kanban-box">
            <div class="oe_kanban_card oe_kanban_global_click">
                <!-- oe_kanban_global_click = karta tıklayınca form açılır -->

                <div class="oe_kanban_content">
                    <!-- Kart içeriği -->
                    <strong><field name="name"/></strong>
                    <div><field name="priority" widget="priority"/></div>
                    <div class="text-muted"><field name="assignee_id"/></div>
                    <field name="progress" widget="progressbar"/>

                    <!-- Koşullu içerik -->
                    <div t-if="record.is_overdue.raw_value"
                         class="text-danger fw-bold">
                        GECİKMİŞ!
                    </div>
                </div>

                <!-- Sağ üst köşe menüsü -->
                <div class="oe_kanban_bottom_right">
                    <field name="assignee_id" widget="many2one_avatar_user"/>
                </div>
            </div>
        </t>
    </templates>
</kanban>
```

### Kanban Parametreleri:
```
default_group_by    → Neye göre grupla (sütunlar)
quick_create        → Hızlı oluşturma (false = kapat)
group_create        → Yeni grup/sütun oluşturma
archivable          → Arşivleme özelliği
records_draggable   → Kartları sürükle-bırak
```

---

## 5. SEARCH VIEW — Arama ve Filtreleme

```xml
<search>
    <!-- ARAMA ALANLARI: Arama kutusuna yazınca buralarda arar -->
    <field name="title"/>
    <field name="assignee_id"/>
    <field name="category_id"/>

    <!-- Özel arama operatörü -->
    <field name="title" string="Başlık (tam eşleşme)"
           filter_domain="[('title', '=', self)]"/>

    <!-- İlişkili alanda arama -->
    <field name="assignee_id" operator="child_of"/>

    <!-- HAZIR FİLTRELER -->
    <filter name="my_tasks" string="Bana Atanan"
            domain="[('assignee_id', '=', uid)]"/>
            <!-- uid = giriş yapan kullanıcının ID'si -->

    <filter name="overdue" string="Gecikenler"
            domain="[('is_overdue', '=', True)]"/>

    <filter name="this_month" string="Bu Ay"
            domain="[('create_date', '>=', (context_today() - relativedelta(day=1)).strftime('%Y-%m-%d'))]"/>

    <filter name="last_7_days" string="Son 7 Gün"
            domain="[('create_date', '>=', (context_today() - relativedelta(days=7)).strftime('%Y-%m-%d'))]"/>

    <!-- Ayırıcı çizgi -->
    <separator/>

    <!-- GRUPLAMA -->
    <group expand="0" string="Grupla">
        <filter name="group_state" string="Durum"
                context="{'group_by': 'state'}"/>
        <filter name="group_assignee" string="Atanan Kişi"
                context="{'group_by': 'assignee_id'}"/>
        <filter name="group_month" string="Ay"
                context="{'group_by': 'create_date:month'}"/>
                <!-- :month, :year, :week, :quarter, :day -->
    </group>
</search>
```

---

## 6. ACTION — Ekranı Aç Komutu

```xml
<record id="action_xxx" model="ir.actions.act_window">
    <field name="name">Sayfa Başlığı</field>
    <field name="res_model">model.adi</field>
    <field name="view_mode">tree,form</field>    <!-- Hangi view'lar -->

    <!-- İlk açılan view (view_mode'daki ilk) -->
    <!-- kanban,tree,form → kanban açılır -->
    <!-- tree,form → liste açılır -->

    <field name="search_view_id" ref="view_xxx_search"/>  <!-- Arama view'ı -->
    <field name="domain">[('active', '=', True)]</field>  <!-- Sabit filtre -->
    <field name="context">{
        'search_default_my_tasks': 1,       <!-- Filtre varsayılan aktif -->
        'search_default_group_state': 1,    <!-- Gruplama varsayılan aktif -->
        'default_state': 'draft',           <!-- Yeni kayıtta varsayılan değer -->
        'create': True,                     <!-- Oluştur butonu görünsün mü -->
        'edit': True,                       <!-- Düzenle butonu -->
        'delete': False                     <!-- Sil butonu -->
    }</field>
    <field name="limit">40</field>           <!-- Sayfa başına kayıt sayısı -->
    <field name="groups_id" eval="[(4, ref('group_manager'))]"/>  <!-- Kim erişebilir -->
    <field name="target">current</field>     <!-- current=aynı pencere, new=popup -->
    <field name="help" type="html">          <!-- Boş liste mesajı -->
        <p class="o_view_nocontent_smiling_face">
            Henüz görev yok. Yeni bir görev oluşturun!
        </p>
    </field>
</record>
```

---

## 7. MENUITEM — Menü Tanımı

```xml
<!-- Ana menü (üst çubukta) -->
<menuitem id="menu_root"
          name="Modül Adı"
          sequence="50"
          web_icon="modul_adi,static/description/icon.png"/>

<!-- Alt menü grubu -->
<menuitem id="menu_group"
          name="Grup Adı"
          parent="menu_root"
          sequence="10"/>

<!-- Alt menü (action'a bağlı) -->
<menuitem id="menu_item"
          name="Menü Adı"
          parent="menu_group"
          action="action_xxx"
          sequence="10"
          groups="group_manager"/>

<!-- sequence: küçük sayı = üstte/solda görünür -->
```

---

## 8. invisible Kuralları

```xml
<!-- Tek koşul -->
invisible="state != 'draft'"

<!-- Birden fazla koşul (VE) -->
invisible="state != 'draft' or not assignee_id"

<!-- Birden fazla koşul (VEYA) -->
invisible="state not in ('draft', 'assigned')"

<!-- Boolean alan -->
invisible="is_overdue"
invisible="not is_overdue"

<!-- Alan boş mu? -->
invisible="not assignee_id"

<!-- Sayısal karşılaştırma -->
invisible="progress == 100"
invisible="progress &lt; 50"      <!-- < işareti XML'de &lt; -->
invisible="progress &gt; 80"      <!-- > işareti XML'de &gt; -->
```

### XML'de Özel Karakterler:
```
<  →  &lt;
>  →  &gt;
&  →  &amp;
"  →  &quot;
'  →  &apos;
```
