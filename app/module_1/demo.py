import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
# Üstteki kodlar run tuşuna basıldıktan sonra modülün açılabilmesi için
from app.module_1 import WearableDeviceBase, SmartWatch, FitnessBand, SmartRing, DeviceService, DeviceRepository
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
        print(device, "-", device.status)
    # Sözlükten cihaz üretiliyor
    ring_data = {"device_id": "R-004", "owner_name": "Aleyna", "model": "Oura Ring", "battery_level": 80, "status": "offline", "ring_size": 7}
    dict_ring = SmartRing.from_dict(ring_data)
    service.pair_device(dict_ring)
    print("Sözlükten üretilen:", dict_ring)
    print("Sözlük hali:", dict_ring.to_dict())
    # Pil seviyeleri güncelleniyor
    service.update_battery("R-003", 12)
    print("R-003 yeni pil:", repository.get_by_id("R-003").battery_level)
    service.update_battery("R-004", 7)
    # Pili azalan ve kritik cihazlar listeleniyor
    print("Düşük pilli cihazlar:")
    for device in service.get_low_battery_devices():
        print(" -", device)
    print("Kritik pilli aktif cihazlar:")
    for device in service.get_critical_battery_devices():
        print(" -", device)
    print("Pil kategorileri:", service.get_battery_categories())
    # Kullanıcıya göre listeleme ve raporlama
    aleyna_devices = service.get_devices_by_owner("Aleyna")
    print("Aleyna cihaz sayısı:", len(aleyna_devices), "| Servis:", service.get_device_count_by_owner("Aleyna"))
    print("Aleyna ortalama pil:", round(service.get_average_battery("Aleyna"), 1))
    print("Aleyna toplam tahmini süre:", service.get_total_usage_hours("Aleyna"))
    for info in service.get_owner_report("Aleyna"):
        print(" -", info)
    # Çok biçimlilik tahmini kullanım süresi
    for device in repository.get_all():
        print(type(device).__name__, device.estimated_usage_hours())
    # Durum güncelleme, filtreleme ve özetler
    service.update_status("W-001", "syncing")
    for device in repository.filter_by_status("syncing"):
        print("Syncing cihaz:", device)
    service.retire_device("B-002")
    print("B-002 durumu:", repository.get_by_id("B-002").status)
    print("Durum özeti:", service.get_status_summary())
    print("Kayıtlı sahipler:", repository.get_owner_names())
    print("Akıllı saatler:", [d.device_id for d in service.get_devices_by_type(SmartWatch)])
    print("W-001 aktif mi / paired mı:", service.is_device_active("W-001"), "/", service.is_device_paired("W-001"))
    print("B-002 aktif mi:", service.is_device_active("B-002"))
    # Geçersiz girişlerde hata yönetimi deneniyor
    try:
        watch.device_id = "W-999"
    except AttributeError as e:
        print(f"Hata: {e}")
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
        service.update_battery("B-002", 90)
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
    print("W-001 yeni sahibi:", repository.get_by_id("W-001").owner_name)
    # Geçerli durum listesi ve depodan silme işlemi deneniyor
    print("Geçerli durumlar:", WearableDeviceBase.get_valid_statuses())
    removed_device = service.remove_device("R-003")
    print("Silinen cihaz:", removed_device)
    print("R-003 depoda var mı:", repository.exists("R-003"), "| Kalan cihaz sayısı:", repository.count())
    try:
        repository.get_by_id("R-003")
    except LookupError as e:
        print(f"Hata: {e}")
# Demo doğrudan çalıştığında senaryo başlatılır
if __name__ == "__main__":
    run_demo()