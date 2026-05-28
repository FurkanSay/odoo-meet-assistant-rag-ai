# Toplantı Asistanı — Odoo 17 + RAG

[voice-notes-tr-ai](https://github.com/FurkanSay/voice-notes-tr-ai) (Tauri + faster-whisper + Ollama, tamamen offline) markdown çıktısını Odoo'ya içe aktaran ve geçmiş toplantılarda **anlamsal arama (RAG)** yapan modül.

## Ne yapar

- **Markdown import**: voice-notes-tr-ai V0.3 formatını parse eder
- **Aksiyon → görev**: `task.task` (gorev_yonetimi) kayıtlarına çevirir, fuzzy user match
- **Karar saklama**: toplantı bağlı liste
- **Transkript segmentleri**: zaman damgalarıyla yapılandırılmış
- **RAG chat**: "Furkan'ın geçen ayki taahhütleri ne?" → embedding + pgvector + Ollama

## Mimari

```
🎤 voice-notes-tr-ai (offline desktop)
       │  faster-whisper → Türkçe transkript
       │  Ollama (Gemma 3 4B) → aksiyon + karar çıkarma
       │  Markdown export (V0.3 kontratı)
       ▼
👤 Kullanıcı Odoo'da: "Markdown'dan İçe Aktar" → yapıştır/yükle → önizle → onayla
       ▼
Odoo:
  ├─ toplanti.toplanti
  ├─ toplanti.karar (One2many)
  ├─ toplanti.segment (One2many) ── pgvector embedding kolonu
  └─ task.task (gorev_yonetimi, sorumlu fuzzy match ile atanmış)
       │
       │  Otomatik embed (Ollama bge-m3)
       ▼
🤖 AI Asistana Sor (RAG):
   Soru → bge-m3 embed → pgvector cosine top-K → gemma3:4b cevap + kaynak link
```

## Veri kontratı

[V0.3 markdown formatı](https://github.com/FurkanSay/voice-notes-tr-ai/blob/main/docs/markdown-format.md)
spesifikasyonuna **birebir uyumlu** parser ([services/parser.py](services/parser.py)).

V0.3 garantileri:
- Bölüm başlıkları: `## Aksiyonlar`, `## Kararlar`, `## Transkript`
- Metadata: `**Anahtar:** Değer`
- Aksiyon ayracı: ` — ` (U+2014 em-dash)
- Transkript zaman ayracı: `–` (U+2013 en-dash)
- Tarih: ISO `YYYY-MM-DD`

## Kurulum

### 1. Postgres — pgvector image

`docker-compose.yml` zaten `pgvector/pgvector:pg15` kullanıyor. `toplanti.segment.init()` modül kurulumunda otomatik:
```sql
CREATE EXTENSION IF NOT EXISTS vector;
ALTER TABLE toplanti_segment ADD COLUMN IF NOT EXISTS embedding vector(1024);
```

### 2. Ollama (host)

RAG için host makinede Ollama gerekli. Container içinden `host.docker.internal:11434` üzerinden konuşur.

```bash
# Ollama kur: https://ollama.com/download
ollama pull bge-m3       # embedding modeli (~1.2 GB)
ollama pull gemma3:4b    # generation modeli (~3 GB) — voice-notes-tr-ai ile aynı
ollama serve             # arka planda zaten çalışıyorsa atla
```

### 3. Odoo

```powershell
cd d:\odoo-dev
docker compose up -d
# http://localhost:8069 → DB oluştur → Apps → "Toplantı Asistanı" → Install
```

`gorev_yonetimi` otomatik bağımlılık olarak kurulur.

## Kullanım

### A) İçe aktar
1. Sol menü → **Toplantı Asistanı → Markdown'dan İçe Aktar**
2. `data/sample-export.md` içeriğini yapıştır veya .md dosyası yükle
3. **Çözümle** → önizleme (meta + aksiyonlar + kararlar)
4. Sorumlu dropdown'larını gerekirse düzelt
5. **Toplantıyı ve Görevleri Oluştur**
   - `task.task` kayıtları açılır (sorumlu eşleştiyse `assigned`, yoksa `draft`)
   - 31 segment indekslenir (Ollama bge-m3 ile embedding üretilir)

### B) Sor (RAG)
1. Sol menü → **Toplantı Asistanı → AI Asistana Sor**
2. Soru yaz: *"Furkan'ın açık taahhütleri ne, hangi toplantıdan?"*
3. **Sor** → bge-m3 embed → pgvector top-K → gemma3:4b cevap + kaynak segmentler

### C) Bağlamlı sor
1. Toplantı form → header → **AI Asistana Sor** → o toplantı bağlamında arar

### D) Yeniden embed
1. Toplantı form → header → **Yeniden Embed Et** → ribbon "İndekslendi" görünür

## Konfigürasyon (env vars)

`docker-compose.yml`:
```yaml
OLLAMA_BASE: http://host.docker.internal:11434
OLLAMA_EMBED_MODEL: bge-m3          # 1024 boyut
OLLAMA_GEN_MODEL: gemma3:4b
```

Ollama farklı host'ta veya farklı model istersen değiştir.

## Geliştirme notları

### Dosya yapısı
```
toplanti_asistani/
├── __manifest__.py
├── models/
│   ├── toplanti.py           # Toplanti + Segment (pgvector init, _embed_all)
│   ├── karar.py
│   └── task_inherit.py       # task.task'e toplanti_id M2O
├── services/
│   ├── parser.py             # V0.3 markdown parser (spec birebir)
│   ├── embedding.py          # Ollama bge-m3 wrapper
│   └── rag.py                # search_segments + generate_answer + ask
├── wizard/
│   ├── import_wizard.py      # markdown → toplantı + görev + auto-embed
│   ├── import_wizard_views.xml
│   ├── chat_wizard.py        # RAG sorgu UI
│   └── chat_wizard_views.xml
├── views/
│   ├── toplanti_views.xml    # tree/form + AI butonları
│   └── menu.xml
├── security/
│   └── ir.model.access.csv
└── data/
    └── sample-export.md      # test fixture
```

### pgvector ORM yaklaşımı
Odoo ORM `vector` tipini bilmediği için:
- `init()` metodunda raw SQL ile kolon oluşturuyoruz
- Yazarken raw SQL: `UPDATE ... SET embedding = %s::vector`
- Okurken raw SQL: cosine `<=>` operatörü ile top-K
- ORM tarafında sadece `has_embedding` compute Boolean

### Embedding boyutu
bge-m3 = 1024. Farklı model kullanırsan `services/embedding.py:EMBED_DIM` ve `models/toplanti.py:Segment.init()` ALTER kolonunu güncelle (column drop & re-create gerekir).

## CV/portfolyo notu

Bu modül:
- **Offline AI desktop app** (voice-notes-tr-ai, Tauri+Rust) ile **kurumsal ERP** (Odoo) arasında **markdown kontrat tabanlı** entegrasyon
- **End-to-end Türkçe RAG**: Ollama bge-m3 embedding + pgvector cosine retrieval + Ollama gemma3:4b generation
- Tek satırlık özet: *"Türkçe toplantı notlarını LLM ile yapılandırılmış aksiyonlara dönüştürüp Odoo görev modülüne otomatik atayan; geçmiş toplantıları pgvector RAG ile sorgulanabilir hale getiren asistan."*
