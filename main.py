from app.module_1.repository import DeviceRepository
from app.module_1.implementations import DeviceService, FitnessBand, SmartWatch
def main():
    print("\n========== GİYİLEBİLİR SAĞLIK TAKİP SİSTEMİ ==========\n")
    owner_name = "Demo Kullanici"
    # 1. MODÜL: CİHAZ OLUŞTURMA VE KULLANICIYLA EŞLEŞTİRME
    print("1. CİHAZ YÖNETİMİ")
    device_repository = DeviceRepository()
    device_service = DeviceService(device_repository)
    band = FitnessBand("DEV-001", owner_name, "Fitness Band Pro", 15, "offline", True)
    watch = SmartWatch("DEV-002", owner_name," Smart Watch", 75, "offline", "AMOLED")
    device_service.pair_device(band)
    device_service.pair_device(watch)
    print("Fitness Band ve Smart Watch kullanıcıyla eşleştirildi.")
    print("Fitness Band durumu:", band.status)
    print("Smart Watch durumu:", watch.status)
if __name__== "__main__":
    main()