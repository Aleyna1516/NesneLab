from abc import ABC , abstractmethod
# Tüm giyilebilir cihazların ortak soyut taban sınıfı
class WearableDeviceBase(ABC):
    # Değiştirilememesi için tuple olarak tanımladım
    secilebilecek_ihtimaller = ("paired", "syncing", "offline", "retired")
    # Cihazın temel bilgilerini alıp doğrulayarak atar
    def __init__(self, device_id, owner_name, model, battery_level, status):
        self.device_id = device_id
        self.owner_name = owner_name
        self.model = model
        self.battery_level = battery_level
        self.status = status
    # Cihaz ID'sini döndürür
    @property
    def device_id(self):
        return self._device_id
    # Cihaz ID'sini doğrulayarak atar
    @device_id.setter
    def device_id(self, yeni_id):
        if not isinstance(yeni_id,str):
            raise TypeError("Cihaz ID'si metin olmalı")
        if yeni_id.strip() == "":
            raise ValueError("Cihaz ID'si boş olamaz")
        self._device_id = yeni_id.strip()
    # Sahip adını döndürür
    @property
    def owner_name(self):
        return self._owner_name
    # Sahip adını doğrulayarak atar
    @owner_name.setter
    def owner_name(self, yeni_sahip):
        if not isinstance(yeni_sahip, str):
            raise TypeError("Sahip adı metin olmalı")
        if yeni_sahip.strip() == "":
            raise ValueError("Sahip adı boş olamaz")
        self._owner_name = yeni_sahip.strip()
    # Cihaz Modelini döndürür
    @property
    def model(self):
        return self._model
    # Cihaz modelini doğrulayarak atar
    @model.setter
    def model(self, yeni_model):
        if not isinstance(yeni_model, str):
            raise TypeError("Model metin olmalı")
        if yeni_model.strip() == "":
            raise ValueError("Model boş olamaz")
        self._model = yeni_model.strip()
    # Pil seviyesini döndürür
    @property
    def battery_level(self):
        return self._battery_level
    # Pil seviyesini 0-100 aralığında doğrulayarak atar
    @battery_level.setter
    def battery_level(self, yeni_batarya):
        if not isinstance(yeni_batarya, int) or isinstance(yeni_batarya, bool):
            raise TypeError("Pil seviyesi tam sayı olmalı")
        if not 0 <= yeni_batarya <= 100:
            raise ValueError("Pil seviyesi 0 ile 100 arasında olmalı")
        self._battery_level = yeni_batarya
    # Cihaz durumunu döndürür
    @property
    def status(self):
        return self._status
    # Durumu geçerli değerlerle sınırlayarak atar
    @status.setter
    def status(self, yeni_statu):
        if yeni_statu not in self.secilebilecek_ihtimaller:
            raise ValueError(f"Geçersiz durum: {yeni_statu} Geçerli durumlar: {self.secilebilecek_ihtimaller}")
        self._status = yeni_statu