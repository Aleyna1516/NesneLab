from app.module_1.base import WearableDeviceBase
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
            raise ValueError("Bu ID ile kayıtlı cihaz zaten var")
        self._devices[device.device_id] = device
    # Cihazı depodan siler
    def remove(self, device_id):
        clean_id = WearableDeviceBase.validate_text(device_id, "device_id")
        if clean_id not in self._devices:
            raise LookupError("Cihaz bulunamadı")
        del self._devices[clean_id]
    # ID'si verilen cihazı döndürür yoksa hata verir
    def get_by_id(self, device_id):
        clean_id = WearableDeviceBase.validate_text(device_id, "device_id")
        if clean_id in self._devices:
            return self._devices[clean_id]
        raise LookupError("Cihaz bulunamadı")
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