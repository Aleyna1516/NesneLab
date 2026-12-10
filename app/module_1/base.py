from abc import ABC, abstractmethod
from .exceptions import RetiredDeviceError
# Tüm giyilebilir cihazların ortak soyut taban sınıfı
class WearableDeviceBase(ABC):
    # Geçerli cihaz durumlarını değiştirilemez bir tuple içinde saklanır
    VALID_STATUSES = ("paired", "syncing", "offline", "retired")
    # Cihazın temel bilgilerini alıp doğrulayarak atar
    def __init__(self, device_id, owner_name, model, battery_level, status):
        self.device_id = device_id
        self.owner_name = owner_name
        self.model = model
        self.battery_level = battery_level
        self.status = status
    # Cihaz kullanımdan kaldırılmışsa değişiklik yapılmasını engeller
    def _ensure_not_retired(self, message="Kullanımdan kaldırılmış cihaz üzerinde işlem yapılamaz"):
        if hasattr(self, "_status") and self._status == "retired":
            raise RetiredDeviceError(message)
    # Cihaz ID'sini döndürür
    @property
    def device_id(self):
        return self._device_id
    # İlk atamada doğrulayarak kaydeder, sonradan değiştirilmesini engeller
    @device_id.setter
    def device_id(self, new_id):
        if hasattr(self, "_device_id"):
            raise AttributeError("device_id sonradan değiştirilemez")
        self._device_id = self.validate_text(new_id, "device_id")
    # Sahip adını döndürür
    @property
    def owner_name(self):
        return self._owner_name
    # Sahip adını doğrulayarak atar
    @owner_name.setter
    def owner_name(self, new_owner):
        self._ensure_not_retired("Kullanımdan kaldırılmış cihazın sahibi değiştirilemez")
        self._owner_name = self.validate_text(new_owner, "owner_name")
    # Cihaz modelini döndürür
    @property
    def model(self):
        return self._model
    # Cihaz modelini doğrulayarak atar
    @model.setter
    def model(self, new_model):
        self._ensure_not_retired("Kullanımdan kaldırılmış cihazın modeli değiştirilemez")
        self._model = self.validate_text(new_model, "model")
    # Pil seviyesini döndürür
    @property
    def battery_level(self):
        return self._battery_level
    # Pil seviyesini 0-100 aralığında doğrulayarak atar
    @battery_level.setter
    def battery_level(self, new_level):
        self._ensure_not_retired("Kullanımdan kaldırılmış cihazın pil seviyesi değiştirilemez")
        if not isinstance(new_level, int) or isinstance(new_level, bool):
            raise TypeError("Pil seviyesi tam sayı olmalı")
        if not 0 <= new_level <= 100:
            raise ValueError("Pil seviyesi 0 ile 100 arasında olmalı")
        self._battery_level = new_level
    # Cihaz durumunu döndürür
    @property
    def status(self):
        return self._status
    # Durumu geçerli değerlerle sınırlayarak atar
    @status.setter
    def status(self, new_status):
        self._ensure_not_retired("Kullanımdan kaldırılmış cihazın durumu değiştirilemez")
        if not isinstance(new_status, str):
            raise TypeError("Durum metin olmalı")
        if new_status not in self.VALID_STATUSES:
            raise ValueError(f"Geçersiz durum: {new_status} Geçerli durumlar: {self.VALID_STATUSES}")
        self._status = new_status
    # Cihazın tek satırlık özetini döndürür
    @abstractmethod
    def get_info(self):
        pass
    # Pil seviyesine göre tahmini kullanım süresini saat olarak döndürür
    @abstractmethod
    def estimated_usage_hours(self):
        pass
    # Pil seviyesi eşiğin altındaysa True döndürür
    def is_low_battery(self, threshold=20):
        if not isinstance(threshold, int) or isinstance(threshold, bool):
            raise TypeError("Eşik değeri tam sayı olmalı")
        if not self.is_valid_percentage(threshold):
            raise ValueError("Eşik değeri 0 ile 100 arasında olmalı")
        return self.battery_level < threshold
    # Pil seviyesini günceller
    def update_battery(self, new_level):
        self.battery_level = new_level
    # Cihaz kullanımdan kaldırılmış mı diye kontrol eder
    def is_retired(self):
        return self.status == "retired"
    # Cihaz eşleşmiş veya senrkonize durumdaysa True döndürür
    def is_active(self):
        if self.status == "paired" or self.status == "syncing":
            return True
        return False
    # Pil seviyesine göre kategori adını döndürür
    def battery_category(self):
        if self.battery_level < 10:
            return "critical"
        if self.battery_level < 20:
            return "low"
        if self.battery_level < 80:
            return "normal"
        return "full"
    # Cihazın temel alanlarını sözlük olarak döndürür
    def to_dict(self):
        return {"device_id": self.device_id, "owner_name": self.owner_name, "model": self.model, "battery_level": self.battery_level, "status": self.status}
    # Cihazın okunabilir metin temsilini döndürür
    def __str__(self):
        return self.get_info()
    # Geliştirici için cihaz nesnesinin detaylı temsilini döndürür
    def __repr__(self):
        return f"{type(self).__name__}(device_id={self.device_id!r}, owner_name={self.owner_name!r}, model={self.model!r}, battery_level={self.battery_level!r}, status={self.status!r})"
    # Sözlükteki verilerden cihaz nesnesi üretir
    @classmethod
    def from_dict(cls, data):
        required = ("device_id", "owner_name", "model", "battery_level", "status")
        cls.validate_keys(data, required)
        return cls(data["device_id"], data["owner_name"], data["model"], data["battery_level"], data["status"])
    # Geçerli durum değerlerini döndürür
    @classmethod
    def get_valid_statuses(cls):
        return cls.VALID_STATUSES
    # Değerin 0-100 arasında olup olmadığını kontrol eder
    @staticmethod
    def is_valid_percentage(value):
        if isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 100:
            return True
        return False
    # Metin alanlarını tek merkezden doğrular ve boşluklarını temizler
    @staticmethod
    def validate_text(value, field_name):
        if not isinstance(value, str):
            raise TypeError(f"{field_name} metin olmalı")
        if value.strip() == "":
            raise ValueError(f"{field_name} boş olamaz")
        return value.strip()
    # Sözlüğün türünü fazla ve eksik alanlarını kontrol eder
    @staticmethod
    def validate_keys(data, required):
        if not isinstance(data, dict):
            raise TypeError("Veri sözlük olmalı")
        for key in data:
            if key not in required:
                raise ValueError(f"Geçersiz alan: {key}")
        if len(data) != len(required):
            raise ValueError("Eksik giriş yaptınız")