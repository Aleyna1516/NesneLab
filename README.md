# NesneLab – Giyilebilir Sağlık Takip Sistemi
## 1. Proje Hakkında
NesneLab, kullanıcıların fiziksel aktivitelerini ve sağlık verilerini takip etmelerini sağlamak amacıyla geliştirilen Python tabanlı bir Giyilebilir Sağlık Takip Sistemi projesidir.

Proje; giyilebilir cihazların yönetilmesi, cihazlardan elde edilen sağlık ölçümlerinin alınması ve doğrulanması, kullanıcıların günlük hedeflerinin takip edilmesi ve gerekli durumlarda uyarılar oluşturulmasını kapsamaktadır.

Sistem, Nesne Yönelimli Programlama (OOP) prensipleri doğrultusunda dört ayrı modüle ayrılarak geliştirilmiştir.

## 2. Proje Modülleri

### 2.1 Modül 1 – Cihaz Yönetimi

**Sorumlu üye:** Aleyna Turan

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

**Test komutu:**
```bash
python -m unittest tests/test_module_1.py -v
```

**Demo komutu:**
```bash
python -m app.module_1.demo
```

### 2.2 Modül 2 - Ölçüm Yönetimi

**Sorumlu üye:** Ali Tarık Şimşek

**Modülün amacı:**

Eşleşmiş giyilebilir cihazlardan gelen adım, nabız ve uyku ölçümlerinin kaydedilmesini, doğrulanmasını, arşivlenmesini ve özetlenmesini sağlamak.

**Temel özellikleri:**
- Adım, nabız ve uyku ölçümleri oluşturma ve eşleşmiş cihaz kontrolü yapma
- Ölçümleri tür bazlı kurallara göre doğrulama, reddetme ve arşivleme
- Günlük özet, haftalık ortalama, tür bazlı istatistik (min/max/ortalama/medyan) ve günlük trend karşılaştırması üretme
- Cihaz, tarih aralığı, durum, tür ve değer aralığına göre filtreleme
- Anormal nabız ve yetersiz uyku kayıtlarını tespit etme
- Ölçüm verilerini JSON formatında dışa ve içe aktarma

**Kullanılan sınıflar:**
- `app/module_2/exceptions.py`: `MeasurementError`, `InvalidMeasurementValueError`, `InvalidStatusTransitionError`, `MeasurementNotFoundError`, `DuplicateMeasurementError`, `DeviceNotPairedError`
- `app/module_2/base.py`: `MeasurementBase`
- `app/module_2/implementations.py`: `StepMeasurement`, `HeartRateMeasurement`, `SleepMeasurement`, `MeasurementService`
- `app/module_2/repository.py`: `MeasurementRepository`

**Kullanılan OOP kavramları:**
- Soyutlama (`ABC`, `@abstractmethod`)
- Kalıtım (`MeasurementBase` -> `StepMeasurement`, `HeartRateMeasurement`, `SleepMeasurement`)
- Çok biçimlilik (`validate_batch`, `build_polymorphic_summaries`)
- Kapsülleme (`@property` ve `@setter` doğrulamaları, durum geçiş kuralları)
- Hata yönetimi (özel istisna hiyerarşisi)

**Test komutu:**
```bash
python -m unittest tests/test_module_2.py -v
```

**Demo komutu:**
```bash
python -m app.module_2.demo
```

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

Python: Projenin geliştirilmesinde kullanılan programlama dili.

Visual Studio Code: Kod geliştirme ve düzenleme ortamı.

Git: Sürüm kontrolü ve kod değişikliklerinin takibi.

GitHub: Proje kaynak kodlarının saklanması ve ekip çalışmasının yürütülmesi.

unittest: Modüllerin test edilmesi için kullanılan Python test kütüphanesi.

## 4. Proje Klasör Yapısı


text
NesneLab/
│
├── app/
│   ├── module_1/
│   │   ├── base.py
│   │   ├── implementations.py
│   │   ├── repository.py
│   │   ├── exceptions.py
│   │   └── demo.py
│   │
│   ├── module_2/
│   │   ├── base.py
│   │   ├── implementations.py
│   │   ├── repository.py
│   │   ├── exceptions.py
│   │   └── demo.py
│   │
│   ├── module_3/
│   │   ├── base.py
│   │   ├── implementations.py
│   │   ├── repository.py
│   │   └── demo.py
│   │
│   └── module_4/
│       ├── base.py
│       ├── implementations.py
│       ├── repository.py
│       └── demo.py
│
├── tests/
│   ├── test_module_1.py
│   ├── test_module_2.py
│   ├── test_module_3.py
│   └── test_module_4.py
│
├── main.py
├── README.md
└── github.txt


## 5. Kurulum ve Çalıştırma

### 5.1 Projenin İndirilmesi

Projeyi GitHub üzerinden bilgisayara indirmek için terminalde aşağıdaki komutlar çalıştırılır:

bash
git clone [GitHub Repo Bağlantısı]
cd NesneLab


### 5.2 Projenin Çalıştırılması

Projenin ana entegrasyon senaryosunu çalıştırmak için proje ana dizininde aşağıdaki komut kullanılır:

bash
python main.py


### 5.3 Modül Demolarının Çalıştırılması

Her modülü ayrı ayrı çalıştırmak için aşağıdaki komutlar kullanılır:

*Modül 1 – Cihaz Yönetimi*

bash
python -m app.module_1.demo


*Modül 2 – Ölçüm Yönetimi*

bash
python -m app.module_2.demo


*Modül 3 – Hedef Yönetimi*

bash
python -m app.module_3.demo


*Modül 4 – Uyarı Yönetimi*

bash
python -m app.module_4.demo


## 6. Testler

Proje kapsamında geliştirilen modüllerin doğru çalıştığını kontrol etmek amacıyla Python unittest kütüphanesi kullanılarak birim testleri hazırlanmıştır.

### 6.1 Tüm Testlerin Çalıştırılması

Projede bulunan tüm testleri çalıştırmak için:

bash
python -m unittest discover -s tests -v


### 6.2 Modüllerin Ayrı Ayrı Test Edilmesi

*Modül 1 – Cihaz Yönetimi*

bash
python -m unittest tests.test_module_1


*Modül 2 – Ölçüm Yönetimi*

bash
python -m unittest tests.test_module_2


*Modül 3 – Hedef Yönetimi*

bash
python -m unittest tests.test_module_3


*Modül 4 – Uyarı Yönetimi*

bash
python -m unittest tests.test_module_4

Testler sonucunda modüllerin beklenen davranışları gerçekleştirip gerçekleştirmediği kontrol edilir. Başarılı testler "OK" çıktısı ile raporlanır.

## 7. Ekip Bilgileri

*Ekip Numarası:* 23

*Ekip Adı:* NesneLab

*Proje Konusu:* Giyilebilir Sağlık Takip Sistemi

### 7.1 Ekip Üyeleri ve Görev Dağılımı

| Ekip Üyesi | GitHub Kullanıcı Adı | Sorumlu Olduğu Modül |
|---|---|---|
| Aleyna Turan | Aleyna1516 | Modül 1 – Cihaz Yönetimi |
| Ali Tarık Şimşek | hantofBZ | Modül 2 – Ölçüm Yönetimi |
| Gizem Alsaç | gizemalsac | Modül 3 – Hedef Yönetimi |
| Ayşe Ecrin Yıldız | ayseecrin26 | Modül 4 – Uyarı Yönetimi |

### 7.2 Öğrencilerin Geliştirdiği Dosyalar ve Sınıflar

- *Aleyna Turan – Modül 1:* Cihaz Yönetimi
  - "app/module_1/base.py"
  - "app/module_1/demo.py"
  - "app/module_1/implementations.py"
  - "app/module_1/repository.py"
  - "app/module_1/exceptions.py"
  - "tests/test_module_1.py"
  - "WearableDeviceBase"
  - "SmartWatch"
  - "FitnessBand"
  - "SmartRing"
  - "DeviceRepository"
  - "DeviceService"
  - "DeviceError"
  - "DeviceNotFoundError"
  - "DuplicateDeviceError"
  - "RetiredDeviceError"
- *Ali Tarık Şimşek - Modül 2:* Ölçüm Yönetimi
  - `app/module_2/exceptions.py`
  - `app/module_2/base.py`
  - `app/module_2/implementations.py`
  - `app/module_2/repository.py`
  - `app/module_2/demo.py`
  - `tests/test_module_2.py`
  - `main.py` (Modül 2 - Ölçüm Yönetimi entegrasyonu)
  - `MeasurementBase`
  - `StepMeasurement`
  - `HeartRateMeasurement`
  - `SleepMeasurement`
  - `MeasurementRepository`
  - `MeasurementService`
  - `MeasurementError`, `InvalidMeasurementValueError`, `InvalidStatusTransitionError`, `MeasurementNotFoundError`, `DuplicateMeasurementError`, `DeviceNotPairedError`

- *Gizem Alsaç – Modül 3:* Hedef Yönetimi
  - "app/module_3/base.py"
  - "app/module_3/implementations.py"
  - "app/module_3/repository.py"
  - "GoalBase"
  - "DailyStepGoal"
  - "SleepDurationGoal"
  - "ActiveMinutesGoal"
  - "GoalRepository"
  - "GoalService"

- *Ayşe Ecrin Yıldız – Modül 4:* Uyarı Yönetimi
  - Sorumlu olduğu modüle ait kaynak kodları, sınıflar ve testler.