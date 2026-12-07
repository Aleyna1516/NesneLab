import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
# Üstteki kodlar run tuşuna basıldıktan sonra modülün açılabilmesi için 
from app.module_1 import WearableDeviceBase, SmartWatch, FitnessBand, SmartRing, DeviceService, DeviceRepository
# Demoyu çalıştırmak için python -m app.module_1.demo
# Cihaz modülünün örnek senaryosunu çalıştırır
def run_demo():
    # Cihaz yönetim modülü demosu
    repository = DeviceRepository()
    service = DeviceService(repository)
    watch = SmartWatch("W-001", "Aleyna", "Galaxy Watch", 80, "offline", "AMOLED")
    band = FitnessBand("B-002", "Aleyna", "Mi Band", 55, "offline", True)
    ring = SmartRing("R-003", "Ayşe", "Oura Ring", 30, "offline", 9)
    devices = [watch, band, ring]
    # Cihazlar eşleştiriliyor
    for device in devices:
        service.pair_device(device)
        print(device.get_info())
        print(device.status)
    # Sözlükten cihaz üretiliyor
    ring_data = {"device_id": "R-004", "owner_name": "Aleyna", "model": "Oura Ring", "battery_level": 80, "status": "offline","ring_size": 7}
    dict_ring = SmartRing.from_dict(ring_data)
    service.pair_device(dict_ring)
    print(dict_ring.get_info())
    print(dict_ring.to_dict())
    # Pil seviyeleri güncelleniyor
    service.update_battery("R-003", 12)
    print(repository.get_by_id("R-003").battery_level)
    service.update_battery("R-004", 7)
    # Pili azalan cihazlar
    low_devices = service.get_low_battery_devices()
    for device in low_devices:
        print(device.get_info())
    # Kullanıcıya göre listeleme
    aleyna_devices = service.get_devices_by_owner("Aleyna")
    print(len(aleyna_devices))
    for device in aleyna_devices:
        print(device.get_info())
    # Çok biçimlilik tahmini kullanım süresi
    for device in repository.get_all():
        print(type(device).__name__, device.estimated_usage_hours())
    # Durum güncelleme ve filtreleme
    service.update_status("W-001", "syncing")
    for device in repository.filter_by_status("syncing"):
        print(device.get_info())
    # Cihaz kullanımdan kaldırılıyor
    service.retire_device("B-002")
    print(repository.get_by_id("B-002").status)
    # Geçersiz girişlerde hata yönetimi deneniyor
    try:
        service.update_battery("W-001", 150)
    except ValueError as e:
        print(f"Hata: {e}")
    try:
        service.update_battery("W-001", "50")
    except TypeError as e:
        print(f"Hata: {e}")
    try:
        service.update_status("B-002", "syncing")
    except ValueError as e:
        print(f"Hata: {e}")
    try:
        service.transfer_device("B-002", "Mehmet")
    except ValueError as e:
        print(f"Hata: {e}")
    try:
        SmartWatch.from_dict({"device_id": "W-009"})
    except ValueError as e:
        print(f"Hata: {e}")
    try:
        repository.add(watch)
    except ValueError as e:
        print(f"Hata: {e}")
    service.transfer_device("W-001", "Ayşe")
    print(repository.get_by_id("W-001").owner_name)
    # Geçerli durum listesi ve depodan silme işlemi deneniyor
    print(WearableDeviceBase.get_valid_statuses())
    repository.remove("R-003")
    print(repository.count())
    try:
        repository.get_by_id("R-003")
    except LookupError as e:
        print(f"Hata: {e}")
# Demo doğrudan çalıştığında senaryo başlatılır
if __name__ == "__main__":
    run_demo()