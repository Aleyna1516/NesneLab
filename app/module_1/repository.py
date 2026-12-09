from .base import WearableDeviceBase
from .exceptions import DeviceNotFoundError, DuplicateDeviceError
# Cihazları bellekte sözlük şeklinde saklayan depo sınıfı
class DeviceRepository:
    # Boş bir cihaz deposu oluşturur
    def __init__(self):
        self._devices = {}
    # Cihazı depoya ekler
    def add(self, device):
        if not isinstance(device, WearableDeviceBase):
            raise TypeError("Geçersiz cihaz nesnesi")
        if device.device_id in self._devices:
            raise DuplicateDeviceError()
        self._devices[device.device_id] = device
    # Cihazı depodan siler
    def remove(self, device_id):
        clean_id = WearableDeviceBase.validate_text(device_id, "device_id")
        if clean_id not in self._devices:
            raise DeviceNotFoundError()
        del self._devices[clean_id]
    # ID'si verilen cihazı döndürür yoksa hata verir
    def get_by_id(self, device_id):
        clean_id = WearableDeviceBase.validate_text(device_id, "device_id")
        if clean_id in self._devices:
            return self._devices[clean_id]
        raise DeviceNotFoundError()
    # İstenen kullanıcıya ait cihazları döndürür
    def filter_by_owner(self, owner_name):
        name = WearableDeviceBase.validate_text(owner_name, "owner_name")
        owner_devices = []
        for device in self._devices.values():
            if device.owner_name == name:
                owner_devices.append(device)
        return owner_devices
    # Duruma göre cihazları döndürür
    def filter_by_status(self, status):
        stat = WearableDeviceBase.validate_text(status, "status")
        if stat not in WearableDeviceBase.VALID_STATUSES:
            raise ValueError(f"Geçersiz durum: {stat}")
        status_devices = []
        for device in self._devices.values():
            if device.status == stat:
                status_devices.append(device)
        return status_devices
    # Tüm cihazları döndürür
    def get_all(self):
        return list(self._devices.values())
    # Depodaki toplam cihaz sayısını döndürür
    def count(self):
        return len(self._devices)
    # ID' si verilen cihaz depoda varmı diye kontrol eder
    def exists(self, device_id):
        clean_id = WearableDeviceBase.validate_text(device_id, "device_id")
        if clean_id in self._devices:
            return True
        return False
    # Belirtilen sınıfa ait cihazları döndürür
    def filter_by_type(self, device_class):
        type_devices = []
        if not isinstance(device_class, type) or not issubclass(device_class, WearableDeviceBase):
            raise TypeError("Geçersiz cihaz türü")
        for device in self._devices.values():
            if isinstance(device, device_class):
                type_devices.append(device)
        return type_devices
    # Depodaki sahip adlarını tekrarsız ve sıralı döndürür
    def get_owner_names(self):
        owners = []
        for device in self._devices.values():
            if device.owner_name not in owners:
                owners.append(device.owner_name)
        return sorted(owners)
    # Depodaki tüm kayıtları siler
    def clear(self):
        self._devices.clear()