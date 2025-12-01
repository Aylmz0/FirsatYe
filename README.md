Aşağıda projenin revize edilmiş, **VS Code Remote - SSH** ve **Podman** altyapısına göre optimize edilmiş nihai teknik dokümantasyonu yer almaktadır.

-----

# FırsatYe (FoodSeeker) - Proje Teknik Dokümantasyonu

**FırsatYe**, çevrimiçi yemek ve market sipariş platformlarının (Yemeksepeti, Getir, Trendyol Yemek, Migros Yemek) anlık kampanya, indirim kuponu ve fırsatlarını tek bir havuzda toplayan (aggregator), kullanıcılarına kişiselleştirilmiş bildirimler sunan ve gelir modelini satış ortaklığı (affiliate marketing) üzerine kuran bir arka uç ve veri işleme projesidir.

## 1\. Mimari ve Teknoloji Yığını

Proje, kaynak tüketimini minimize etmek ve ölçeklenebilirlik sağlamak amacıyla mikro-servis mimarisine yakın, konteyner tabanlı bir yapıda tasarlanmıştır.

  * **Geliştirme Ortamı:** VS Code Remote - SSH (Yerel bilgisayardan sunucuya doğrudan bağlantı).
  * **İşletim Sistemi:** Linux (Debian/Fedora).
  * **Konteynerizasyon:** Podman & Podman Compose (Rootless, güvenli konteyner yönetimi).
  * **Backend API:** Python (FastAPI) - Asenkron, yüksek performanslı REST API.
  * **Veri Toplama (Scraping):** Python (Playwright) - JavaScript tabanlı dinamik sayfaların render edilmesi.
  * **Veritabanı:** PostgreSQL - İlişkisel veri ve JSONB desteği.
  * **Görev Zamanlayıcı:** APScheduler (Python) - Belirli aralıklarla botları tetiklemek için.

-----

## 2\. Proje Dosya Yapısı (Directory Structure)

Monorepo mantığıyla tasarlanmıştır. Tüm servisler tek bir git deposunda yönetilir.

```text
firsatye-core/
├── infrastructure/              # Altyapı ve Konfigürasyon
│   ├── podman-compose.yml       # DB ve Servislerin orkestrasyonu
│   ├── .env.example             # Çevresel değişken şablonu
│   └── nginx/                   # Reverse Proxy (Gelecek aşama için)
├── database/                    # Veri Katmanı
│   ├── schema.sql               # DB Tablo tanımları
│   └── migrations/              # Versiyon geçişleri
├── backend-api/                 # API Servisi (FastAPI)
│   ├── app/
│   │   ├── main.py              # Uygulama giriş noktası
│   │   ├── core/                # Config ve Güvenlik ayarları
│   │   ├── routers/             # API Endpoint'leri (v1/campaigns)
│   │   └── crud/                # Veritabanı okuma/yazma işlemleri
│   ├── requirements.txt
│   └── Dockerfile
├── scraper-engine/              # Veri Kazıma Servisi
│   ├── spiders/                 # Her platforma özel botlar
│   │   ├── getir.py
│   │   ├── yemeksepeti.py
│   │   ├── trendyol.py
│   │   └── migros.py
│   ├── utils/
│   │   ├── cleaner.py           # Metin temizleme ve standartlaştırma
│   │   └── notifier.py          # Yeni kampanya bulununca tetiklenen uyarıcı
│   ├── main.py                  # Bot yönetim merkezi
│   └── Dockerfile
└── README.md
```

-----

## 3\. Veritabanı Şeması (Database Design)

Sistem 3 temel tablo üzerine kuruludur. İlişkisel bütünlük esastır.

### A. `platforms` (Kaynaklar)

Verinin çekildiği siteleri tanımlar.

```sql
CREATE TABLE platforms (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,      -- Örn: "Trendyol Yemek"
    base_url VARCHAR(255),          -- Örn: "https://trendyol.com"
    affiliate_prefix VARCHAR(255),  -- Satış ortaklığı link öneki
    is_active BOOLEAN DEFAULT TRUE
);
```

### B. `categories` (Sınıflandırma)

Kampanyaların türünü belirler.

```sql
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,      -- Örn: "Burger", "Market", "Kahve"
    keywords TEXT[]                 -- Örn: {"burger", "whopper", "steakhouse"}
);
```

### C. `campaigns` (Ana Veri)

Anlık fırsatların tutulduğu tablo.

```sql
CREATE TABLE campaigns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    platform_id INTEGER REFERENCES platforms(id),
    category_id INTEGER REFERENCES categories(id),
    title VARCHAR(255) NOT NULL,    -- "Burger King Menülerde %20 İndirim"
    description TEXT,               -- Kampanya detayları
    image_url TEXT,                 -- Banner görseli
    discount_value VARCHAR(50),     -- "20%", "50 TL" (Sıralama için parse edilecek)
    target_url TEXT,                -- Kullanıcının tıklayacağı link (Affiliate'li)
    start_date TIMESTAMP,
    end_date TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE, -- Kampanya süresi doldu mu?
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

-----

## 4\. Geliştirme Yol Haritası (Roadmap %0 -\> %100)

Projenin hayata geçirilmesi için izlenecek adım adım plan:

### FAZ 1: Altyapı Kurulumu (Infrastructure)

  * [ ] VS Code Remote SSH bağlantısının sağlanması ve gerekli eklentilerin (Python, SQLTools, Docker/Podman) kurulması.
  * [ ] `podman-compose.yml` dosyasının oluşturulması.
  * [ ] PostgreSQL konteynerinin ayağa kaldırılması ve kalıcı veri (volume) ayarlarının yapılması.

### FAZ 2: Veri Kazıma Motoru (Scraper MVP)

  * [ ] `scraper-engine` modülünün oluşturulması.
  * [ ] Playwright kütüphanesinin kurulması.
  * [ ] **İlk Hedef:** Tek bir site (Örn: Trendyol Yemek - Fırsatlar Sayfası) için bot yazılması.
      * *Görev:* Sayfaya git -\> Kampanya başlıklarını çek -\> JSON olarak konsola bas.
  * [ ] Çekilen ham verinin temizlenmesi (Regex ile gereksiz boşlukların ve karakterlerin atılması).

### FAZ 3: Veritabanı Entegrasyonu

  * [ ] Python (SQLAlchemy veya asyncpg) ile veritabanı bağlantısının yapılması.
  * [ ] Scraper'ın çektiği veriyi `campaigns` tablosuna yazması (Upsert mantığı: Varsa güncelle, yoksa ekle).
  * [ ] "Eski Kampanya Temizliği" algoritmasının yazılması (Sitede artık görünmeyen kampanyanın `is_active = False` yapılması).

### FAZ 4: Backend API Geliştirimi

  * [ ] FastAPI projesinin başlatılması.
  * [ ] `GET /campaigns` endpoint'inin yazılması. (Filtreleme: Platforma göre, Kategoriye göre).
  * [ ] Basit bir API Key koruması eklenmesi.

### FAZ 5: Otomasyon ve Canlıya Alma

  * [ ] Python scriptinin her saat başı çalışması için bir zamanlayıcı (Cronjob veya Python APScheduler) kurulması.
  * [ ] Sistemin hatalara karşı loglanması (Hangi bot ne zaman hata verdi?).

-----

## 5\. Yasal ve Etik Bildirim (Disclaimer)

Bu proje "Veri Toplama" (Aggregation) mantığıyla çalışır.

1.  **Kişisel Veri Yok:** Kullanıcıların hesaplarına giriş yapılmaz, sadece herkese açık (public) kampanya sayfaları taranır.
2.  **Trafik Yükü:** Siteler saniyede binlerce kez değil, saatte bir kez (makul insan davranışı hızında) ziyaret edilir.
3.  **Amaç:** Kullanıcıyı ilgili platforma yönlendirerek platforma ticari değer sağlamak (Affiliate/Reklam modeli).

-----

## 6\. Kurulum Komutları (Hızlı Başlangıç)

Sunucunda (VS Code Terminal üzerinden) çalıştırılacak ilk komutlar:

```bash
# 1. Proje klasörünü oluştur
mkdir -p ~/projects/firsatye/{infrastructure,backend-api,scraper-engine,database}

# 2. Sanal ortam (venv) oluştur
cd ~/projects/firsatye
python3 -m venv venv
source venv/bin/activate

# 3. Gerekli temel paketleri yükle
pip install fastapi uvicorn playwright sqlalchemy asyncpg psycopg2-binary
playwright install chromium
```