from abc import ABC, abstractmethod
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
        self._device_id = self.metin_dogrula(yeni_id, "device_id")
    # Sahip adını döndürür
    @property
    def owner_name(self):
        return self._owner_name
    # Sahip adını doğrulayarak atar
    @owner_name.setter
    def owner_name(self, yeni_sahip):
        self._owner_name = self.metin_dogrula(yeni_sahip, "owner_name")
    # Cihaz Modelini döndürür
    @property
    def model(self):
        return self._model
    # Cihaz modelini doğrulayarak atar
    @model.setter
    def model(self, yeni_model):
        self._model = self.metin_dogrula(yeni_model,"model")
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
        if not isinstance(yeni_statu, str):
            raise TypeError("Durum metin olmalı")
        if yeni_statu not in self.secilebilecek_ihtimaller:
            raise ValueError(f"Geçersiz durum: {yeni_statu} Geçerli durumlar: {self.secilebilecek_ihtimaller}")
        self._status = yeni_statu
    # Cihazın tek satırlık özetini döndürür
    @abstractmethod
    def bilgi(self):
        pass
    # Pil seviyesine göre tahmini kullanım süresini saat olarak döndürür
    @abstractmethod
    def tahmini_kullanim_saati(self):
        pass
    # Pil seviyesi eşiğin altındaysa True döndürür
    def pil_dusuk_mu(self,esik=20):
        if not self.gecerli_mi(esik):
            raise ValueError("Eşik değeri 0 ile 100 arasında tam sayı olmalı")
        return self.battery_level < esik
    # Pil seviyesini günceller
    def pil_guncelle(self,yeni_seviye):
        self.battery_level = yeni_seviye
    # Sözlükteki verilerden cihaz nesnesi üretir
    @classmethod
    def sozlukten_olustur(cls, veri):
        gerekli = ("device_id","owner_name","model","battery_level","status")
        x = 0
        if isinstance(veri,dict):
            for anahtar in veri:
                x += 1 
                if anahtar not in gerekli:
                    raise ValueError(f"Geçersiz alan: {anahtar}")
            if x != len(gerekli):
                raise ValueError("Eksik giriş yaptınız")
            return cls(veri["device_id"],veri["owner_name"],veri["model"],veri["battery_level"],veri["status"])
        raise TypeError("Veri sözlük olmalı")
    # Geçerli durum değerlerini döndürür
    @classmethod
    def gecerli_durumlar(cls):
        return cls.secilebilecek_ihtimaller
    # Pil değeri geçerli mi diye kontrol eder
    @staticmethod
    def gecerli_mi(deger):
        if isinstance(deger, int) and not isinstance(deger, bool) and 0 <= deger <= 100 :
            return True
        return False
    # Metin alanlarını tek merkezden doğrular ve boşluklarını temizler
    @staticmethod
    def metin_dogrula(deger, alan_adi):
        if not isinstance(deger, str):
            raise TypeError(f"{alan_adi} metin olmalı")
        if deger.strip() == "":
            raise ValueError(f"{alan_adi} bos olamaz")
        return deger.strip()