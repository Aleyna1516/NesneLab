from .base import WearableDeviceBase
from .exceptions import DeviceNotFoundError, DuplicateDeviceError, RetiredDeviceError
# Akıllı Saat
class SmartWatch(WearableDeviceBase):
    # Saatte kullanılabilecek ekran türleri
    VALID_SCREENS = ("AMOLED", "LCD", "e-ink")
    # WearableDeviceBase sınıfından türetilmiş bir akıllı saat nesnesi oluşturur
    def __init__(self, device_id, owner_name, model, battery_level, status, screen_type):
        super().__init__(device_id, owner_name, model, battery_level, status)
        self.screen_type = screen_type
    # Ekran türünü döndürür
    @property
    def screen_type(self):
        return self._screen_type
    # Ekran türünü geçerli değerlerle sınırlayarak atar
    @screen_type.setter
    def screen_type(self, new_screen):
        if not isinstance(new_screen, str):
            raise TypeError("Ekran türü metin olmalı")
        if new_screen not in self.VALID_SCREENS:
            raise ValueError("Ekran türü AMOLED, LCD veya e-ink olmalı")
        self._screen_type = new_screen
    # Saatin özeti
    def get_info(self):
        return f"{type(self).__name__} {self.model} ({self.owner_name} - Pil: {self.battery_level}% - Ekran: {self.screen_type})"
    # Saat için pil x 0.5 saat hesaplar
    def estimated_usage_hours(self):
        return self.battery_level * 0.5
    # Akıllı saat bilgilerini sözlük olarak döndürür
    def to_dict(self):
        data = super().to_dict()
        data["screen_type"] = self.screen_type
        return data
    # Sözlükteki verilerden akıllı saat nesnesi üretir
    @classmethod
    def from_dict(cls, data):
        required = ("device_id", "owner_name", "model", "battery_level", "status", "screen_type")
        cls.validate_keys(data, required)
        return cls(data["device_id"], data["owner_name"], data["model"], data["battery_level"], data["status"], data["screen_type"])
# Fitness Bilekliği
class FitnessBand(WearableDeviceBase):
    # WearableDeviceBase sınıfından türetilmiş bir fitness bileklik nesnesi oluşturur
    def __init__(self, device_id, owner_name, model, battery_level, status, water_resistant):
        super().__init__(device_id, owner_name, model, battery_level, status)
        self.water_resistant = water_resistant
    # Su geçirmezlik bilgisini döndürür
    @property
    def water_resistant(self):
        return self._water_resistant
    # Su geçirmezliği bool olarak doğrulayıp atar
    @water_resistant.setter
    def water_resistant(self, new_value):
        if not isinstance(new_value, bool):
            raise TypeError("Su geçirmezlik değeri bool olmalı")
        self._water_resistant = new_value
    # Bilekliğin özeti
    def get_info(self):
        if self.water_resistant:
            water_info = "Su geçirmez"
        else:
            water_info = "Su geçirmez değil"
        return f"{type(self).__name__} {self.model} ({self.owner_name} - Pil: {self.battery_level}% - {water_info})"
    # Bileklik için pil x 1.0 saat hesaplar
    def estimated_usage_hours(self):
        return self.battery_level * 1.0
    # Bileklik bilgilerini sözlük olarak döndürür
    def to_dict(self):
        data = super().to_dict()
        data["water_resistant"] = self.water_resistant
        return data
    # Sözlükteki verilerden fitness bileklik nesnesi üretir
    @classmethod
    def from_dict(cls, data):
        required = ("device_id", "owner_name", "model", "battery_level", "status", "water_resistant")
        cls.validate_keys(data, required)
        return cls(data["device_id"], data["owner_name"], data["model"], data["battery_level"], data["status"], data["water_resistant"])
# Akıllı yüzük
class SmartRing(WearableDeviceBase):
    # WearableDeviceBase sınıfından türetilmiş bir akıllı yüzük nesnesi oluşturur
    def __init__(self, device_id, owner_name, model, battery_level, status, ring_size):
        super().__init__(device_id, owner_name, model, battery_level, status)
        self.ring_size = ring_size
    # Yüzük boyutunu döndürür
    @property
    def ring_size(self):
        return self._ring_size
    # Yüzük boyutunu 5-15 aralığında doğrulayıp atar
    @ring_size.setter
    def ring_size(self, new_size):
        if not isinstance(new_size, int) or isinstance(new_size, bool):
            raise TypeError("Yüzük ölçüsü tam sayı olmalı")
        if not 5 <= new_size <= 15:
            raise ValueError("Yüzük ölçüsü 5 ile 15 arasında olmalı")
        self._ring_size = new_size
    # Yüzüğün özeti
    def get_info(self):
        return f"{type(self).__name__} {self.model} ({self.owner_name} - Pil: {self.battery_level}% - Yüzük ölçüsü: {self.ring_size})"
    # Yüzük için pil x 1.5 saat hesaplar
    def estimated_usage_hours(self):
        return self.battery_level * 1.5
    # Yüzük bilgilerini sözlük olarak döndürür
    def to_dict(self):
        data = super().to_dict()
        data["ring_size"] = self.ring_size
        return data
    # Sözlükteki verilerden akıllı yüzük nesnesi üretir
    @classmethod
    def from_dict(cls, data):
        required = ("device_id", "owner_name", "model", "battery_level", "status", "ring_size")
        cls.validate_keys(data, required)
        return cls(data["device_id"], data["owner_name"], data["model"], data["battery_level"], data["status"], data["ring_size"])
# Cihazlarla ilgili iş kurallarını yöneten servis sınıfı
class DeviceService:
    # Servisi bir repository nesnesi ile başlatır
    def __init__(self, repository):
        self.repository = repository
    # Repository döndürür
    @property
    def repository(self):
        return self._repository
    # Repository doğrulayıp atar
    @repository.setter
    def repository(self, new_repository):
        if new_repository is None:
            raise ValueError("Repository boş olamaz")
        for method_name in ("add", "exists", "get_by_id", "get_all", "filter_by_owner", "filter_by_status", "filter_by_type"):
            if not hasattr(new_repository, method_name):
                raise TypeError("Geçersiz repository nesnesi")
        self._repository = new_repository
    # Cihazı eşleşmiş duruma getirerek depoya ekler
    def pair_device(self, device):
        if not isinstance(device, WearableDeviceBase):
            raise TypeError("Geçersiz cihaz nesnesi")
        if self.repository.exists(device.device_id):
            raise DuplicateDeviceError()
        device.status = "paired"
        self.repository.add(device)
        return device
    # Id'si verilen cihazın durumunu günceller
    def update_status(self, device_id, new_status):
        device = self.repository.get_by_id(device_id)
        device.status = new_status
        return device
    # Id'si verilen cihazın pil seviyesini günceller
    def update_battery(self, device_id, new_level):
        device = self.repository.get_by_id(device_id)
        device.update_battery(new_level)
        return device
    # Belirtilen kullanıcıya ait cihazları döndürür
    def get_devices_by_owner(self, owner_name):
        return self.repository.filter_by_owner(owner_name)
    # Pil seviyesi eşik değerinin altındaki kullanımdaki cihazları döndürür
    def get_low_battery_devices(self, threshold=20):
        low_devices = []
        if not isinstance(threshold, int) or isinstance(threshold, bool):
            raise TypeError("Eşik değeri tam sayı olmalı")
        if not WearableDeviceBase.is_valid_percentage(threshold):
            raise ValueError("Eşik değeri 0 ile 100 arasında olmalı")
        for device in self.repository.get_all():
            if not device.is_retired() and device.is_low_battery(threshold):
                low_devices.append(device)
        return low_devices
    # Cihazın sahibini yeni kullanıcıyla değiştirir
    def transfer_device(self, device_id, new_owner):
        device = self.repository.get_by_id(device_id)
        if device.is_retired():
            raise RetiredDeviceError("Kullanımdan kaldırılmış cihaz transfer edilemez")
        device.owner_name = new_owner
        return device
    # ID'si verilen cihazı kullanımdan kaldırır
    def retire_device(self, device_id):
        device = self.repository.get_by_id(device_id)
        device.status = "retired"
        return device
    # Kullanıcının sahip olduğu cihaz sayısını döndürür
    def get_device_count_by_owner(self, owner_name):
        return len(self.repository.filter_by_owner(owner_name))
    # Kullanıcının cihazlarının ortalama pil seviyesini döndürür
    def get_average_battery(self, owner_name):
        devices = self.repository.filter_by_owner(owner_name)
        if len(devices) == 0:
            raise DeviceNotFoundError("Bu kullanıcıya ait cihaz bulunamadı")
        total = 0
        for device in devices:
            total += device.battery_level
        return total / len(devices)
    # Her durumdaki cihaz sayısını sözlük olarak döndürür
    def get_status_summary(self):
        summary = {}
        for status in WearableDeviceBase.get_valid_statuses():
            summary[status] = len(self.repository.filter_by_status(status))
        return summary
    # Belirtilen türdeki cihazları döndürür
    def get_devices_by_type(self, device_class):
        if not isinstance(device_class, type) or not issubclass(device_class, WearableDeviceBase):
            raise TypeError("Geçersiz cihaz türü")
        return self.repository.filter_by_type(device_class)
    # Pili kritik seviyedeki kullanımda olan cihazları döndürür
    def get_critical_battery_devices(self):
        critical_devices = []
        for device in self.repository.get_all():
            if device.is_active() and device.battery_category() == "critical":
                critical_devices.append(device)
        return critical_devices
    # Cihaz kimliklerini pil kategorileriyle eşleştiren sözlük döndürür
    def get_battery_categories(self):
        categories = {}
        for device in self.repository.get_all():
            categories[device.device_id] = device.battery_category()
        return categories
    # Kullanıcının cihazlarının toplam tahmini kullanım süresini hesaplar
    def get_total_usage_hours(self, owner_name):
        total = 0
        for device in self.repository.filter_by_owner(owner_name):
            total += device.estimated_usage_hours()
        return total
    # Kullanıcıya ait cihazların tek satırlık özetlerini döndürür
    def get_owner_report(self, owner_name):
        report = []
        for device in self.repository.filter_by_owner(owner_name):
            report.append(device.get_info())
        return report
    # ID'si verilen cihazı depodan siler ve silinen cihazı döndürür
    def remove_device(self, device_id):
        device = self.repository.get_by_id(device_id)
        self.repository.remove(device_id)
        return device
    # Cihazın depoda kayıtlı ve aktif (paired veya syncing) olup olmadığını döndürür
    def is_device_active(self, device_id):
        if not self.repository.exists(device_id):
            return False
        return self.repository.get_by_id(device_id).is_active()
    # Cihazın depoda kayıtlı ve eşleşmiş (paired) durumda olup olmadığını döndürür
    def is_device_paired(self, device_id):
        if not self.repository.exists(device_id):
            return False
        return self.repository.get_by_id(device_id).status == "paired"
    # Birden fazla cihazın pilini birlikte günceller, biri hatalıysa hiçbirini değiştirmez
    def update_battery_bulk(self, battery_levels):
        if not isinstance(battery_levels, dict):
            raise TypeError("Pil seviyeleri sözlük olarak verilmeli")
        if not battery_levels:
            raise ValueError("Güncellenecek en az bir cihaz verilmeli")
        for device_id, level in battery_levels.items():
            device = self.repository.get_by_id(device_id)
            if device.is_retired():
                raise RetiredDeviceError("Kullanımdan kaldırılmış cihazın pili güncellenemez")
            if not WearableDeviceBase.is_valid_percentage(level):
                raise ValueError("Pil seviyesi 0 ile 100 arasında tam sayı olmalı")
        for device_id, level in battery_levels.items():
            self.repository.get_by_id(device_id).update_battery(level)
        return len(battery_levels)