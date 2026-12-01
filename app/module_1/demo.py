from app.modules.module_1.implementations import SmartWatch, FitnessBand, SmartRing, DeviceService
from app.modules.module_1.repository import DeviceRepository
# Cihaz modülünün örnek senaryosunu çalıştırır
def run_demo():
    print("--CİHAZ YÖNETİM MODÜLÜ DEMOSU--")
    repository = DeviceRepository()
    service = DeviceService(repository)
watch = SmartWatch("W-001", "x", "Galaxy Watch", 80, "offline", "AMOLED")
band = FitnessBand("B-002", "y", "Mi Band", 55, "offline", True)
ring = SmartRing("R-003", "z", "Oura Ring", 30, "offline", 9)
devices =[watch, band, ring]
