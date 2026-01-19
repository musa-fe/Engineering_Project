# Wingie Enuygun Group (WEG) - Data Engineering Case Study

Bu proje, WEG Data Engineer pozisyonu için hazırlanan vaka çalışmasının çözümüdür. Proje, GCS'den (Google Cloud Storage) gelen ham clickstream/funnel loglarını işleyerek, analitik sorgulara uygun bir **Star Schema** yapısına dönüştürür ve hem **BigQuery** (Data Warehouse) hem de **MySQL** (Operational DB) sistemlerine **Idempotent** (Tekrarlanabilir) bir şekilde yükler.

## 🏗️ Proje Yapısı

```
EnUygunCase/
├── dags/                       # Airflow DAG dosyaları
│   └── daily_etl_dag.py       # Günlük ETL DAG'ı
├── src/                        # Ana kaynak kodlar
│   ├── etl_jobs.py            # ETL iş fonksiyonları
│   ├── readers/               # Veri okuyucular
│   │   └── gcs_reader.py      # GCS & Local Parquet reader
│   ├── transformers/          # Dönüşüm modülleri
│   │   └── funnel_transformer.py
│   ├── loaders/               # Veri yükleyiciler
│   │   ├── base_loader.py     # Abstract base class
│   │   ├── mysql_loader.py    # MySQL UPSERT loader
│   │   └── bq_loader.py       # BigQuery MERGE loader
│   ├── models/                
│   │   └── schemas.py         # Tablo şemaları
│   └── utils/                 
│       └── quality_checks.py  # Data quality validations
├── tests/                      # Unit testler
│   ├── test_transformer.py
│   ├── test_mysql_loader.py
│   ├── test_bq_loader.py
│   ├── test_quality_checks.py
│   └── test_gcs_reader.py
├── data/                       # Ham veri dizini
├── staging_data/               # İşlenmiş staging verileri
├── docker-compose.yml          # Docker ortamı
├── Dockerfile                  # Airflow image
└── requirements.txt            # Python bağımlılıkları
```

## 🚀 Mimari

ETL süreci **OOP (Nesne Yönelimli Programlama)** prensiplerine uygun olarak tasarlanmıştır:

```
┌─────────────────────────────────────────────────────────────────┐
│                        Airflow DAG                               │
│  ┌─────────────┐    ┌──────────────┐    ┌────────────────────┐  │
│  │   Extract   │    │   Quality    │    │   Load (Parallel)  │  │
│  │  Transform  │───▶│    Check     │───▶│ MySQL │ BigQuery   │  │
│  └─────────────┘    └──────────────┘    └────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
         │                    │                     │
         ▼                    ▼                     ▼
   ┌───────────┐       ┌───────────┐        ┌────────────┐
   │ GCSReader │       │DataQuality│        │BaseLoader  │
   │ (gs://)   │       │  Checks   │        │(Abstract)  │
   └───────────┘       └───────────┘        └─────┬──────┘
                                                  │
                                     ┌────────────┼────────────┐
                                     ▼                         ▼
                              ┌────────────┐            ┌────────────┐
                              │MySQLLoader │            │ BQLoader   │
                              │  UPSERT    │            │   MERGE    │
                              └────────────┘            └────────────┘
```

### Star Schema Normalization

Ham veri 3 tabloya normalize edilir:

| Tablo | Tip | Açıklama |
|-------|-----|----------|
| `dim_users` | Dimension | Kullanıcı izinleri ve ID eşleşmeleri |
| `dim_hotels` | Dimension | Otel meta verileri (Ülke, Puan vb.) |
| `fact_funnel` | Fact | Search → Booking akışındaki tüm olaylar |

## 💡 Late-Arriving Data & Updates

Geciken veya güncellenmiş verilerin doğru işlenmesi için **UPSERT** stratejisi uygulanmıştır:

| Platform | Strateji | SQL |
|----------|----------|-----|
| **MySQL** | UPSERT | `INSERT ... ON DUPLICATE KEY UPDATE` |
| **BigQuery** | MERGE | `MERGE INTO target USING staging ON pk...` |

Bu sayede:
- ✅ Çift kayıt oluşmaz
- ✅ Mevcut kayıtlar güncellenir
- ✅ Pipeline idempotent çalışır

## 🔍 Data Quality Checks

Pipeline içinde entegre veri kalitesi kontrolleri:

```python
DataQuality.run_all_checks(df, table_name, pk_column, expected_columns)
```

| Check | Açıklama |
|-------|----------|
| **Schema Validation** | Beklenen kolonların varlığı |
| **Null Check** | PK kolonlarında NULL kontrolü |
| **Duplicate Check** | PK bazlı duplicate tespiti |

## 🧪 Test Stratejisi

İki katmanlı test yapısı:

### Unit Tests
```bash
pytest tests/ -v --cov=src
```

| Test Dosyası | Kapsam |
|--------------|--------|
| `test_transformer.py` | Star schema dönüşümü |
| `test_mysql_loader.py` | MySQL UPSERT logic (mocked) |
| `test_bq_loader.py` | BigQuery MERGE logic (mocked) |
| `test_quality_checks.py` | Data validation fonksiyonları |
| `test_gcs_reader.py` | GCS/Local file reading |

### Integration Tests
Docker ortamında MySQL ile end-to-end test.

## 📂 Kurulum ve Çalıştırma

### 1. Gereksinimleri Yükleyin
```bash
pip install -r requirements.txt
```

### 2. Docker Ortamını Başlatın
```bash
docker-compose up -d
```

### 3. Testleri Çalıştırın
```bash
pytest tests/ -v
```

### 4. Manuel ETL Çalıştırma
```python
from src.etl_jobs import run_transform, run_mysql_load

run_transform()
run_mysql_load()
```

## ⚙️ Konfigürasyon

Tüm credentials environment variable olarak alınır (hardcoded değil):

| Variable | Default | Açıklama |
|----------|---------|----------|
| `MYSQL_HOST` | localhost | MySQL host |
| `MYSQL_PORT` | 3307 | MySQL port |
| `MYSQL_USER` | etl_user | MySQL kullanıcı |
| `MYSQL_PASSWORD` | etl_password | MySQL şifre |
| `MYSQL_DB` | travel_funnel | MySQL veritabanı |
| `BQ_DATASET` | weg_dataset | BigQuery dataset |
| `GCP_PROJECT_ID` | - | GCP proje ID |
| `RAW_DATA_PATH` | data/case_data.parquet.gzip | Veri yolu |

## 🛠️ Kullanılan Teknolojiler

- **Dil:** Python 3.10+
- **Veri İşleme:** Pandas, NumPy, PyArrow
- **Veritabanı:** MySQL 8.0, Google BigQuery
- **Orchestration:** Apache Airflow 2.7+
- **Test:** Pytest
- **Container:** Docker, Docker Compose

## 📊 Scalability

Büyük veri setleri için optimize edilmiştir:

- **Chunked Loading:** MySQL'e 2000 satırlık batch'ler
- **Staging Table:** BigQuery için staging → merge pattern
- **Memory Efficient:** Parquet format ile columnar storage
- **Parallel Loading:** MySQL ve BigQuery'ye eş zamanlı yükleme

## ⚠️ Önemli Notlar

### Docker Build
`requirements.txt` değiştiğinde Docker imajını yeniden build etmeyi unutmayın:
```bash
docker-compose up -d --build
```

### GCS Kullanımı
GCS'den veri okumak için GCP credentials gereklidir:
1. Service account JSON key dosyasını `secrets/gcp-key.json` olarak kaydedin
2. `docker-compose.yml` içindeki yorum satırlarını açın
3. Alternatif: Lokal dosya kullanıyorsanız (`data/` klasörü) credentials gerekmez

### Schema Validation
`validate_schema` metodu varsayılan olarak `strict=False` çalışır. Bu sayede kaynak veriye yeni kolon eklense bile pipeline çalışmaya devam eder