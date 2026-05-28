# Odoo Models Rehberi

## Model Nedir?

Model = veritabanı tablosu + iş mantığı. Python class'ı yazarsın, Odoo tabloyu otomatik oluşturur.

---

## 1. Model Tanımı

### Temel Model:
```python
from odoo import models, fields, api
from odoo.exceptions import UserError

class Task(models.Model):
    _name = 'task.task'              # Tablo adı (zorunlu, unique)
    _description = 'Task'           # Açıklama (zorunlu)
```

### Model Tipleri:
```python
# models.Model → Normal model (tablo oluşturur)
class Task(models.Model):
    _name = 'task.task'

# models.TransientModel → Geçici model (wizard için, kayıtlar otomatik silinir)
class TaskWizard(models.TransientModel):
    _name = 'task.wizard'

# models.AbstractModel → Soyut model (tablo oluşturmaz, mixin olarak kullanılır)
class TaskMixin(models.AbstractModel):
    _name = 'task.mixin'
```

### Model Meta Alanları:
```python
class Task(models.Model):
    _name = 'task.task'              # Tablo adı: task_task
    _description = 'Task'           # Açıklama
    _order = 'priority desc, create_date desc'  # Varsayılan sıralama
    _rec_name = 'title'             # Kayıt adı (Many2one'da görünen alan)
                                     # Varsayılan: 'name'
    _inherit = ['mail.thread']      # Mixin ekle (mevcut tabloya özellik ekle)
    _inherits = {'res.partner': 'partner_id'}  # Delegated inheritance
    _parent_store = True            # Hiyerarşi optimizasyonu (parent_path)
    _parent_name = 'parent_id'      # Hiyerarşi alanı (varsayılan: parent_id)
    _log_access = True              # create_date, write_date otomatik (varsayılan True)
    _table = 'custom_table_name'    # Özel tablo adı (nadiren kullanılır)

    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', 'Bu isim zaten var!'),
        ('positive_amount', 'CHECK(amount > 0)', 'Tutar sıfırdan büyük olmalı!'),
    ]
    # Veritabanı seviyesinde kısıtlamalar
```

---

## 2. _inherit ile Mevcut Modeli Genişletme

```python
# YENİ MODEL OLUŞTURMA (_name farklı):
class Task(models.Model):
    _name = 'task.task'          # Yeni tablo oluşur: task_task

# MEVCUT MODELİ GENİŞLETME (_name yok, _inherit var):
class ResUsersExtend(models.Model):
    _inherit = 'res.users'      # Yeni tablo oluşturmaz!
                                 # Mevcut res_users tablosuna kolon ekler
    task_count = fields.Integer()

# MİXİN EKLEME (liste olarak):
class Task(models.Model):
    _name = 'task.task'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    # mail.thread → Chatter (mesaj takibi)
    # mail.activity.mixin → Aktivite planlama
```

### _inherit vs _inherits Farkı:
```python
# _inherit: Aynı tabloya kolon ekler
class SaleOrderExtend(models.Model):
    _inherit = 'sale.order'
    custom_field = fields.Char()
    # → sale_order tablosuna custom_field kolonu eklenir

# _inherits: Başka tabloyla paylaşımlı alanlar (nadiren kullanılır)
class HrEmployee(models.Model):
    _name = 'hr.employee'
    _inherits = {'res.partner': 'partner_id'}
    # → hr.employee, res.partner'ın alanlarını da gösterir
    # → İki ayrı tablo ama birleşik davranır
```

---

## 3. Alan Tipleri (Fields)

### Basit Alanlar:
```python
# METİN
name = fields.Char(string='Ad', required=True)        # VARCHAR
description = fields.Text(string='Açıklama')           # TEXT (uzun metin)
html_content = fields.Html(string='İçerik')            # TEXT (HTML destekli)

# SAYI
count = fields.Integer(string='Adet', default=0)       # INTEGER
price = fields.Float(string='Fiyat', digits=(12, 2))   # NUMERIC (12 hane, 2 ondalık)
amount = fields.Monetary(string='Tutar', currency_field='currency_id')  # Para birimi

# TARİH
start_date = fields.Date(string='Tarih', default=fields.Date.context_today)
timestamp = fields.Datetime(string='Zaman', default=fields.Datetime.now)

# BOOLEAN
is_active = fields.Boolean(string='Aktif', default=True)

# DOSYA
photo = fields.Binary(string='Fotoğraf')
photo_name = fields.Char(string='Dosya Adı')           # Binary'nin dosya adı

# SEÇİM
state = fields.Selection([
    ('draft', 'Taslak'),
    ('done', 'Tamamlandı'),
], string='Durum', default='draft')
```

### İlişkisel Alanlar:
```python
# MANY2ONE: Bu kayıt → 1 kayıt (FK)
partner_id = fields.Many2one('res.partner', string='Müşteri')
# Veritabanında: partner_id INTEGER REFERENCES res_partner(id)

# ONE2MANY: 1 kayıt → Bu kaydın çocukları
line_ids = fields.One2many('sale.order.line', 'order_id', string='Satırlar')
# Veritabanında kolon OLUŞMAZ, sadece tersten okur
# İlk parametre: hedef model
# İkinci parametre: hedef modeldeki Many2one alan adı

# MANY2MANY: N kayıt ↔ N kayıt
tag_ids = fields.Many2many('res.partner.category', string='Etiketler')
# Veritabanında ARA TABLO oluşur

# MANY2MANY (detaylı):
tag_ids = fields.Many2many(
    'res.partner.category',          # Hedef model
    'task_tag_rel',                  # Ara tablo adı
    'task_id',                       # Bu tablonun FK'sı
    'category_id',                   # Hedef tablonun FK'sı
    string='Etiketler',
)
```

---

## 4. Alan Parametreleri (Tüm Tipler İçin)

```python
name = fields.Char(
    string='Etiket',             # Ekranda görünen isim
    required=True,               # Zorunlu mu? (NULL olamaz)
    readonly=True,               # Salt okunur mu?
    default='değer',             # Varsayılan değer
    default=lambda self: self.env.user,  # Dinamik varsayılan

    # Kopyalama
    copy=False,                  # Kayıt kopyalanınca bu alan kopyalanmasın

    # İzleme
    tracking=True,               # Chatter'da değişiklik takibi

    # İndeks
    index=True,                  # Veritabanı indeksi (arama hızı)

    # Grup
    groups='modul.group_id',     # Sadece bu grup görsün

    # Çeviri
    translate=True,              # Çok dilli destek

    # Yardım
    help='Bu alan şunu yapar...',# Mouse ile üzerine gelince ipucu

    # Hesaplanan alan
    compute='_compute_name',     # Hesaplama fonksiyonu
    store=True,                  # DB'ye kaydet (arama yapılabilsin)
    inverse='_inverse_name',     # Ters hesaplama (yazılabilir computed)

    # İlişkili alan
    related='partner_id.name',   # Başka alandan otomatik getir
    store=True,                  # DB'ye kaydet

    # Deprecated
    deprecated=True,             # Kullanımdan kaldırıldı uyarısı
)
```

### Many2one Özel Parametreleri:
```python
partner_id = fields.Many2one(
    'res.partner',
    string='Müşteri',
    ondelete='cascade',          # Bağlı kayıt silinince: cascade/set null/restrict
    domain=[('is_company', '=', True)],  # Dropdown filtresi
    context={'default_is_company': True}, # Yeni oluşturma varsayılanı
    check_company=True,          # Şirket kontrolü
    auto_join=True,              # JOIN optimizasyonu
)
```

### ondelete Seçenekleri:
```python
ondelete='cascade'     # Bağlı kayıt silinirse bu da silinsin
ondelete='set null'    # Bağlı kayıt silinirse alan boş kalsın (varsayılan)
ondelete='restrict'    # Bağlı kayıt silinemesin (hata verir)
```

---

## 5. Dekoratörler (@api)

### @api.depends — Computed Field Tetikleyici
```python
total = fields.Float(compute='_compute_total', store=True)

@api.depends('quantity', 'price')
def _compute_total(self):
    # quantity VEYA price değişince otomatik çalışır
    for rec in self:
        rec.total = rec.quantity * rec.price

# İlişkili alanı takip:
@api.depends('line_ids.amount')
def _compute_grand_total(self):
    # Alt satırların tutarı değişince çalışır
    for rec in self:
        rec.grand_total = sum(rec.line_ids.mapped('amount'))

# Birden fazla alan:
@api.depends('start_date', 'end_date', 'state')
def _compute_duration(self):
    ...
```

### @api.onchange — Ekranda Anlık Değişim
```python
@api.onchange('partner_id')
def _onchange_partner_id(self):
    # Kullanıcı partner seçince ANINDA çalışır (kaydetmeden)
    if self.partner_id:
        self.email = self.partner_id.email
        self.phone = self.partner_id.phone
        # Uyarı mesajı döndürebilir:
        return {
            'warning': {
                'title': 'Dikkat!',
                'message': 'Bu müşterinin borcu var!',
            }
        }

# depends vs onchange farkı:
# @api.depends  → Kaydetme sırasında çalışır (backend)
# @api.onchange → Ekranda seçim yapılınca çalışır (frontend, kaydetmeden)
# @api.depends  → store=True ile DB'ye yazılır
# @api.onchange → DB'ye yazmaz, sadece ekranda günceller
```

### @api.constrains — Validasyon
```python
@api.constrains('email')
def _check_email(self):
    for rec in self:
        if rec.email and '@' not in rec.email:
            raise UserError('Geçersiz e-posta adresi!')

@api.constrains('start_date', 'end_date')
def _check_dates(self):
    for rec in self:
        if rec.end_date and rec.start_date and rec.end_date < rec.start_date:
            raise UserError('Bitiş tarihi başlangıçtan önce olamaz!')

# constrains vs _sql_constraints farkı:
# @api.constrains  → Python seviyesinde (karmaşık kurallar)
# _sql_constraints → Veritabanı seviyesinde (basit kurallar, daha güvenli)
```

### @api.model — Model Seviyesi Metot
```python
@api.model
def get_default_values(self):
    # self = model, kayıt değil
    # Yeni kayıt oluşturmadan önce varsayılan değerler getirmek için
    return {'state': 'draft', 'date': fields.Date.today()}
```

### @api.model_create_multi — Toplu Oluşturma
```python
@api.model_create_multi
def create(self, vals_list):
    # vals_list = [{'name': 'A'}, {'name': 'B'}] (liste)
    for vals in vals_list:
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('task.task')
    return super().create(vals_list)
```

---

## 6. CRUD Override Metotları

### create — Oluşturma Sırasında Araya Gir
```python
@api.model_create_multi
def create(self, vals_list):
    for vals in vals_list:
        # Otomatik numara ver
        vals['name'] = self.env['ir.sequence'].next_by_code('task.task')
        # Varsayılan değer ata
        if not vals.get('start_date'):
            vals['start_date'] = fields.Date.today()
    # Asıl oluşturmayı yap
    records = super().create(vals_list)
    # Oluşturma SONRASI işlem
    for record in records:
        record.message_post(body='Görev oluşturuldu.')
    return records
```

### write — Güncelleme Sırasında Araya Gir
```python
def write(self, vals):
    # Güncelleme ÖNCESİ kontrol
    if 'state' in vals and vals['state'] == 'done':
        for rec in self:
            if not rec.assignee_id:
                raise UserError('Atanmadan tamamlanamaz!')
    # Asıl güncellemeyi yap
    result = super().write(vals)
    # Güncelleme SONRASI işlem
    if 'state' in vals:
        self._notify_state_change(vals['state'])
    return result
```

### unlink — Silme Sırasında Kontrol
```python
def unlink(self):
    for rec in self:
        if rec.state != 'draft':
            raise UserError('Sadece taslak kayıtlar silinebilir!')
    return super().unlink()
```

### copy — Kopyalama Sırasında Özelleştir
```python
def copy(self, default=None):
    default = dict(default or {})
    default['name'] = f'{self.name} (Kopya)'
    default['state'] = 'draft'
    return super().copy(default)
```

---

## 7. ORM Metotları (self.env)

### Arama ve Bulma:
```python
# search: Filtreli arama → recordset döner
records = self.env['task.task'].search([
    ('state', '=', 'draft'),
    ('assignee_id', '=', self.env.user.id),
], limit=10, order='create_date desc')

# search_count: Sadece sayı
count = self.env['task.task'].search_count([('state', '=', 'done')])

# browse: ID ile bul
record = self.env['task.task'].browse(1)       # Tek kayıt
records = self.env['task.task'].browse([1,2,3]) # Birden fazla

# filtered: Recordset içinden filtrele
done_tasks = self.task_ids.filtered(lambda t: t.state == 'done')
done_tasks = self.task_ids.filtered('is_done')  # Boolean alan kısayolu

# mapped: Recordset'ten alan değerlerini çıkar
names = self.task_ids.mapped('name')             # ['GRV-001', 'GRV-002']
partners = self.task_ids.mapped('assignee_id')   # Recordset döner

# sorted: Sırala
sorted_tasks = self.task_ids.sorted('deadline')
sorted_tasks = self.task_ids.sorted(lambda t: t.priority, reverse=True)
```

### Oluşturma ve Güncelleme:
```python
# create: Yeni kayıt
record = self.env['task.task'].create({
    'title': 'Yeni Görev',
    'assignee_id': self.env.user.id,
})

# write: Güncelle
record.write({'state': 'done'})
record.state = 'done'  # Aynı şey (tek alan için)

# unlink: Sil
record.unlink()

# copy: Kopyala
new_record = record.copy({'title': 'Kopyası'})
```

### Ortam Bilgileri:
```python
self.env.user              # Giriş yapan kullanıcı (res.users)
self.env.user.id           # Kullanıcı ID
self.env.user.name         # Kullanıcı adı
self.env.user.employee_id  # Çalışan kaydı (hr.employee)
self.env.company           # Aktif şirket (res.company)
self.env.company.id        # Şirket ID
self.env.context           # Bağlam bilgisi (dict)
self.env.ref('modul.xml_id')  # XML ID ile kayıt bul
self.env['ir.config_parameter'].sudo().get_param('key')  # Sistem parametresi
```

### sudo() — Yetki Bypass:
```python
# Normal: Kullanıcının yetkisiyle çalışır
self.env['hr.employee'].search([])  # Record rule uygulanır

# sudo(): Admin yetkisiyle çalışır
self.env['hr.employee'].sudo().search([])  # Record rule UYGULANMAZ
# Dikkatli kullan! Güvenlik bypass'ı.
```

### with_context() — Bağlam Değiştir:
```python
# Dil değiştir
record.with_context(lang='tr_TR').name

# Varsayılan değer gönder
self.env['task.task'].with_context(default_state='assigned').create({...})
```

---

## 8. Domain Sözdizimi (Filtre Yazımı)

```python
# Basit:
[('field', 'operator', value)]

# Operatörler:
('name', '=', 'Ahmet')           # Eşit
('name', '!=', 'Ahmet')          # Eşit değil
('amount', '>', 100)              # Büyük
('amount', '<', 100)              # Küçük
('amount', '>=', 100)             # Büyük eşit
('amount', '<=', 100)             # Küçük eşit
('name', 'like', 'Ahm')          # İçinde geçen (büyük/küçük harf duyarlı)
('name', 'ilike', 'ahm')         # İçinde geçen (harf duyarsız)
('state', 'in', ['draft','done']) # Listede var mı
('state', 'not in', ['cancelled']) # Listede yok mu
('parent_id', 'child_of', 1)     # Hiyerarşi: alt kayıtlar
('parent_id', 'parent_of', 5)    # Hiyerarşi: üst kayıtlar
('partner_id', '!=', False)      # Alan dolu mu (NULL değil)
('partner_id', '=', False)       # Alan boş mu (NULL)

# Birleştirme:
# VE (yan yana yaz):
[('state', '=', 'draft'), ('amount', '>', 100)]

# VEYA ('|' prefix):
['|', ('state', '=', 'draft'), ('state', '=', 'done')]

# Karmaşık:
# (A VE B) VEYA C:
['|', '&', ('state', '=', 'draft'), ('amount', '>', 100), ('priority', '=', '3')]
```

---

## 9. Exceptions (Hata Mesajları)

```python
from odoo.exceptions import UserError, ValidationError, AccessError

# UserError: Kullanıcıya gösterilen iş kuralı hatası
raise UserError('Bu işlem yapılamaz çünkü...')

# ValidationError: Veri doğrulama hatası
raise ValidationError('E-posta formatı geçersiz!')

# AccessError: Yetki hatası (nadiren elle kullanılır)
raise AccessError('Bu kaydı görme yetkiniz yok!')
```

---

## 10. Otomatik Alanlar (Her Modelde Var)

```python
# Odoo bunları otomatik oluşturur, sen tanımlamazsın:
id           # Integer: Birincil anahtar
create_date  # Datetime: Oluşturulma tarihi
create_uid   # Many2one(res.users): Kim oluşturdu
write_date   # Datetime: Son güncelleme tarihi
write_uid    # Many2one(res.users): Kim güncelledi
display_name # Char: Görünen isim (_rec_name alanından hesaplanır)

# Kullanım:
record.create_date   # 2026-04-01 10:30:00
record.create_uid    # Admin kullanıcısı
record.write_date    # Son güncellenme zamanı
```
