# NesneLab – Giyilebilir Sağlık Takip Sistemi
## 1. Proje Hakkında
[Projenin amacı ve genel açıklaması eklenecektir.]

## 2. Proje Modülleri

### 2.1 Modül 1 – Cihaz Yönetimi

**Modülün amacı:**
Kullanıcıların giyilebilir sağlık takip cihazlarını sisteme tanıtmasını, cihazları kullanıcı hesaplarıyla eşleştirmesini ve cihazların bağlantı, pil ve kullanım durumlarını yönetmesini sağlamak.

**Temel özellikleri:**
- Akıllı saat (SmartWatch), fitness bilekliği (FitnessBand) ve akıllı yüzük (SmartRing) cihazlarının oluşturulması
- Cihazların kullanıcılarla eşleştirilmesi
- Cihaz eşleştirme durumunun kontrol edilmesi
- Cihaz bağlantı durumlarının takip edilmesi
- Cihazların pil seviyelerinin görüntülenmesi ve güncellenmesi
- Düşük pil seviyesinin tespit edilmesi
- Cihazların kullanım dışı bırakılması (retire)
- Cihazların listelenmesi ve cihaz durumlarının raporlanması
- Toplu pil seviyesi güncelleme işlemlerinin gerçekleştirilmesi

**Kullanılan sınıflar:**
- 'WearableDeviceBase': Giyilebilir cihazlar için soyut temel sınıf.
- 'SmartWatch': Akıllı saat cihazını temsil eder.
- 'FitnessBand': Fitness bilekliğini temsil eder.
- 'SmartRing': Akıllı yüzük cihazını temsil eder.
- 'DeviceRepository': Cihaz verilerinin saklanmasını ve yönetilmesini sağlar.
- 'DeviceService': Cihaz işlemlerinin ve iş kurallarının yürütülmesini sağlar.

**Kullanılan OOP kavramları:**
- **Soyutlama (Abstraction):** `WearableDeviceBase` sınıfı ile ortak cihaz özellikleri ve davranışları tanımlanmıştır.
- **Kalıtım (Inheritance):** 'SmartWatch', 'FitnessBand' ve 'SmartRing' sınıfları temel cihaz sınıfından türetilmiştir.
- **Çok biçimlilik (Polymorphism):** Farklı cihaz türleri ortak arayüz üzerinden yönetilebilir.
- **Kapsülleme (Encapsulation):** Cihaz özelliklerine kontrollü erişim ve güncelleme sağlanmıştır.
- **Hata yönetimi (Exception Handling):** Geçersiz cihaz işlemleri ve hatalı durumlar için hata yönetimi uygulanmıştır.

### 2.2 Modül 2 – Ölçüm Yönetimi
- Modülün amacı:
- Temel özellikleri:
- Kullanılan sınıflar:
- Kullanılan OOP kavramları:
- Test ve çalıştırma komutları:

### 2.3 Modül 3 – Hedef Yönetimi

**Modülün amacı:**

Kullanıcıların fiziksel aktivite ve uyku hedefleri oluşturmasını, hedef ilerlemelerini takip etmesini ve raporlamasını sağlamak.

**Temel özellikleri:**
- Günlük adım, uyku süresi ve aktif dakika hedefleri oluşturma
- Hedef ilerlemesini güncelleme
- Hedefleri duraklatma ve devam ettirme
- Süresi geçen hedefleri belirleme
- Kullanıcı hedeflerini listeleme
- Hedef istatistikleri ve haftalık rapor oluşturma
- Ölçümlerle hedef ilerlemesini güncelleme
- Hedef verilerini dışa ve içe aktarma

**Kullanılan OOP kavramları:**
- Soyutlama
- Kalıtım
- Çok biçimlilik
- Kapsülleme
- Hata yönetimi

**Test komutu:**
```bash
python -m unittest tests.test_module_3 -v
```

**Demo komutu:**
```bash
python -m app.module_3.demo
```

### 2.4 Modül 4 – Uyarı Yönetimi
- Modülün amacı:
- Temel özellikleri:
- Kullanılan sınıflar:
- Kullanılan OOP kavramları:
- Test ve çalıştırma komutları:

## 3. Kullanılan Teknolojiler
[Ekip tarafından doldurulacaktır.]

## 4. Proje Klasör Yapısı
[Ekip tarafından doldurulacaktır.]

## 5. Kurulum ve Çalıştırma
[Ekip tarafından doldurulacaktır.]

## 6. Testler
[Ekip tarafından doldurulacaktır.]

## 7. Ekip Bilgileri
[Ekip üyeleri ve görev dağılımı eklenecektir.]
