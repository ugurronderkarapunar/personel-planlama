# Personel Planlama

Streamlit ile yazılmış, tek kullanıcılık (proje sahibi) vardiya planlama uygulaması.
Gemi ve makine, personel (Yağcı / Çarkçı / Kaptan), izin, görüş, günlük öneri ve aylık saat hesabı içerir.

## Kurulum

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Çalıştırma

```bash
streamlit run app.py
```

Telefon ve bilgisayardan aynı ağda `Network URL` adresiyle açılır.

## Testler

```bash
python -m pytest -q
```

Testler saat hesabını (arefe 10 / bayram 14 / bayram çıkışı 6), vardiya kurallarını, öneri sıralamasını
ve Türkçe büyük harf dönüşümünü kapsar.

## Klasör yapısı

| Yol | İçerik |
|---|---|
| `app.py` | Giriş sayfası |
| `pages/` | Her Streamlit sayfası ayrı dosyada |
| `core/storage.py` | JSON veri katmanı (atomik yazma) |
| `core/rules.py` | Öneri kuralları (saf fonksiyonlar) |
| `core/hours.py` | Saat hesabı (gün tipi ve çıkışa göre) |
| `core/calendar_tr.py` | Arefe / bayram takvimi |
| `core/validation.py` | Giriş doğrulama |
| `core/errors.py` | Hata kodları ve loglama |
| `core/service.py` | Veriyi toplayıp kuralları çağıran servis katmanı |
| `data/db.json` | Çalışma verisi (oluşturulur, git'e girmez) |
| `data/calendar.json` | Arefe ve bayram günleri (yıllık güncellenir) |
| `logs/errors.log` | Hata kodu, zaman ve detay |

## Hata kodları

Her hata bir kod alır ve ekranda gösterilir. Tam liste `core/errors.py` içindedir.
Örnek: `ERR-PLN-004` uygun aday bulunamadı, `ERR-PLN-006` vardiya kuralı ihlali.

## Kurallar özeti

- Vardiya: normal 6 saat. Haftada en fazla 3 vardiya, ardışık gün seçilemez.
- Aylık kapasite 72 saat. Bayram ve arefe tablosu `core/hours.py` içinde.
- Tersane 8-5 ve Tersane Nöbet günlerinde öneri yapılmaz.
- Vardiya çıkışı: atamanın ertesi günü. O gün başka gemiye önerilmez.
- Puan: çarkçı ve kaptan puanlarının ortalaması (1-5). Veto varsa önerilmez.
- Öneri en fazla 4 aday gösterir. Uygun aday yoksa boş liste yerine uyarı ve `ERR-PLN-004` kaydı.

## Güncelleme

`data/calendar.json` dosyasına her yıl arefe ve bayram günlerini ekleyin. Tarihleri resmi kaynaktan doğrulayın.

## GitHub

```bash
git init
git add .
git commit -m "ilk sürüm"
git branch -M main
git remote add origin https://github.com/KULLANICI/personel-planlama.git
git push -u origin main
```

Streamlit Community Cloud'a bağlamak için repo'yu seçip ana dosya olarak `app.py` yazın.
