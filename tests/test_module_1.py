import unittest
from app.module_1.base import WearableDeviceBase
from app.module_1.implementations import SmartWatch, FitnessBand, SmartRing, DeviceService
from app.module_1.repository import DeviceRepository
# SmartWatch sınıfını test eder
class TestSmartWatch(unittest.TestCase):
    # Akıllı saat nesnesinin doğru oluşturulmasını test eder
    def test_smart_watch_creation(self):
        watch = SmartWatch("W-001", "Aleyna", "Galaxy Watch", 80, "offline", "AMOLED")
        self.assertEqual(watch.device_id, "W-001")
        self.assertEqual(watch.owner_name, "Aleyna")
        self.assertEqual(watch.screen_type, "AMOLED")
    # Geçersiz pil seviyesi girildiğinde hata oluşmasını test eder
    def test_invalid_battery(self):
        with self.assertRaises(ValueError):
            SmartWatch("W-002", "Mehmet", "Apple Watch", 150, "offline", "LCD")
    # Pil seviyesi güncellendiğinde yeni değerin kaydedildiğini kontrol eder
    def test_update_battery(self):
        watch = SmartWatch("W-003", "Elif", "Garmin Venu", 80, "paired", "e-ink")
        watch.update_battery(50)
        self.assertEqual(watch.battery_level, 50)
    # Pil seviyesi düşük olduğunda düşük pil uyarısının çalışmasını test eder
    def test_low_battery(self):
        watch = SmartWatch("W-004", "Can", "Galaxy Watch 7", 10, "paired", "AMOLED")
        self.assertTrue(watch.is_low_battery())
    # Pil seviyesi yeterli olduğunda düşük pil uyarısının çalışmadığını test eder
    def test_normal_battery(self):
        watch = SmartWatch("W-005", "Selin", "Apple Watch", 85, "paired", "LCD")
        self.assertFalse(watch.is_low_battery())
    # Cihazın durumunun doğru şekilde güncellenmesini test eder
    def test_update_status(self):
        watch = SmartWatch("W-006", "Burak", "Xiaomi Watch", 60, "offline", "AMOLED")
        watch.status = "paired"
        self.assertEqual(watch.status, "paired")
    # Kullanımdan kaldırılmış cihazın durumunun değiştirilmesini reddeder
    def test_retired_status_cannot_be_changed(self):
        watch = SmartWatch("W-007", "Deniz", "Garmin Venu", 45, "retired", "e-ink")
        with self.assertRaises(ValueError):
            watch.status = "paired"
# FitnessBand sınıfını test eder
class TestFitnessBand(unittest.TestCase):
    # Fitness Bilekliğinin doğru oluşturulmasını test eder
    def test_fitness_band_creation(self):
        band = FitnessBand("B-001", "Kaan", "FitBit", 90, "paired", True)
        self.assertEqual(band.device_id, "B-001")
        self.assertEqual(band.owner_name, "Kaan")
        self.assertEqual(band.battery_level, 90)
        self.assertEqual(band.water_resistant, True)
    # Fitness Bilekliğine geçersiz suya dayanıklık değeri verilmesini test eder
    def test_invalid_water_resistance(self):
        with self.assertRaises(TypeError):
            FitnessBand("B-003", "Ece", "Mi Band", 80, "offline", "evet")
# SmartRing sınıfını test eder
class TestSmartRing(unittest.TestCase):
    # Akıllı yüzüğün doğru oluşturulmasını test eder
    def test_smart_ring_creation(self):
        ring = SmartRing("R-001", "Zeynep", "Galaxy Ring", 85, "paired", 8)
        self.assertEqual(ring.device_id, "R-001")
        self.assertEqual(ring.owner_name, "Zeynep")
        self.assertEqual(ring.battery_level, 85)
        self.assertEqual(ring.ring_size, 8)
    # Geçersiz yüzük ölçüsü girildiğinde hata oluşmasını test eder
    def test_invalid_ring_size(self):
        with self.assertRaises(ValueError):
            SmartRing("R-004", "Ahmet", "Oura Ring", 80, "offline", 20)
# DeviceRepository sınıfını test eder
class TestDeviceRepository(unittest.TestCase):
    # Her testten önce boş bir repo hazırlar
    def setUp(self):
        self._repository = DeviceRepository()
    # Cihaz eklenince depoda görünmesini test eder
    def test_add_devices(self):
        watch = SmartWatch("W-101", "Mehmet", "Galaxy Watch", 72, "offline", "LCD")
        self._repository.add(watch)
        self.assertEqual(self._repository.count(), 1)
        self.assertIs(self._repository.get_by_id("W-101"), watch)
    # Aynı ID ile ikinci cihaz eklenebilir mi diye test eder
    def test_add_duplicate_id(self):
        first_watch = SmartWatch("W-102", "Elif", "Garmin", 58, "offline", "e-ink")
        second_watch = SmartWatch("W-102", "Burak", "Fit Watch", 60, "offline", "LCD")  
        self._repository.add(first_watch)
        with self.assertRaises(ValueError):
            self._repository.add(second_watch)
    # Cihaz olmayan nesne ekleyemez
    def test_add_invalid_object(self):
        with self.assertRaises(TypeError):
            self._repository.add("W-004")
    # Olmayan ID aranınca hata verir
    def test_get_by_id_not_found(self):
        with self.assertRaises(LookupError):
            self._repository.get_by_id("Yok")
    # Silinen cihaz depoda bulunamaz
    def test_remove_device(self):
        watch = SmartWatch("W-103", "Aleyna", "Galaxy Watch", 64, "offline", "AMOLED")
        self._repository.add(watch)
        self._repository.remove("W-103")
        self.assertEqual(self._repository.count(), 0)
        with self.assertRaises(LookupError):
            self._repository.get_by_id("W-103")
    # Olmayan cihaz silinemez
    def test_remove_not_found(self):
        with self.assertRaises(LookupError):
            self._repository.remove("Yok")
    # Sahibe göre filtreleme kontrolü
    def test_filter_by_owner(self):
        watch = SmartWatch("W-104", "Aleyna", "Galaxy Watch", 48, "offline", "AMOLED")
        band = FitnessBand("B-202", "Aleyna", "Mi Band", 35, "offline", True)
        ring = SmartRing("R-301", "Deniz", "Oura Ring", 77, "offline", 8)
        self._repository.add(watch)
        self._repository.add(band)
        self._repository.add(ring)
        aleyna_devices = self._repository.filter_by_owner("Aleyna")
        deniz_devices = self._repository.filter_by_owner("Deniz")
        self.assertEqual(len(aleyna_devices), 2)
        self.assertEqual(len(deniz_devices), 1)
    # Duruma göre filtreleme kontrolü
    def test_filter_by_status(self):
        watch = SmartWatch("W-105", "Kaan", "Apple Watch", 66, "paired", "LCD")
        band = FitnessBand("B-203", "Ece", "Fitbit", 52, "paired", False)
        ring = SmartRing("R-302", "Zeynep", "Galaxy Ring", 90, "offline", 11)
        self._repository.add(watch)
        self._repository.add(band)
        self._repository.add(ring)
        paired_devices = self._repository.filter_by_status("paired")
        offline_devices = self._repository.filter_by_status("offline")
        syncing_devices = self._repository.filter_by_status("syncing")
        self.assertEqual(len(paired_devices), 2)
        self.assertEqual(len(offline_devices), 1)
        self.assertEqual(len(syncing_devices), 0)
    # Geçersiz durum filtresi kontrolü
    def test_filter_by_status_invalid(self):
        with self.assertRaises(ValueError):
            self._repository.filter_by_status("ofline")
    # Tüm cihazları listeleme
    def test_get_all(self):
        watch = SmartWatch("W-106", "Burak", "Galaxy Watch", 81, "offline", "AMOLED")
        band = FitnessBand("B-204", "Ece", "Mi Band", 29, "offline", True)
        self._repository.add(watch)
        self._repository.add(band)
        all_devices = self._repository.get_all()
        self.assertEqual(len(all_devices), 2)
# DeviceService sınıfını test eder
class TestDeviceService(unittest.TestCase):
    # Her testten önce boş bir depo ve servis hazırlar
    def setUp(self):
        self._repository = DeviceRepository()
        self._service = DeviceService(self._repository)
    # Cihaz eşleştirilince durumu paired olup, depoya eklendiğini kontrol eder
    def test_paired_device(self):
        new_watch = SmartWatch("W-201", "Mehmet", "Apple Watch", 72, "offline", "LCD")
        self._service.pair_device(new_watch)
        self.assertEqual(new_watch.status, "paired")
        self.assertEqual(self._repository.count(), 1)
    # Cihaz olmayan nesne eşleştirilemez
    def test_pair_invalid_object(self):
        with self.assertRaises(TypeError):
            self._service.pair_device("W-201")
if __name__ == "__main__":
    unittest.main()