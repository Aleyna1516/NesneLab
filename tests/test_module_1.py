import unittest
from app.module_1.base import WearableDeviceBase
from app.module_1.implementations import SmartWatch, FitnessBand, SmartRing, DeviceService
from app.module_1.repository import DeviceRepository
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
            SmartWatch("W-002", "Aleyna", "Galaxy Watch", 150, "offline", "AMOLED")
    # Pil seviyesi güncellendiğinde yeni değerin kaydedildiğini kontrol eder
    def test_update_battery(self):
        watch = SmartWatch("W-003", "Aleyna", "Galaxy Watch", 80, "paired", "AMOLED")
        watch.update_battery(50)
        self.assertEqual(watch.battery_level, 50)
    # Pil seviyesi düşük olduğunda düşük pil uyarısının çalışmasını test eder
    def test_low_battery(self):
        watch = SmartWatch("W-004", "Aleyna", "Galaxy Watch", 10, "paired", "AMOLED")
        self.assertTrue(watch.is_low_battery())
    # Pil seviyesi yeterli olduğunda düşük pil uyarısının çalışmadığını test eder
    def test_normal_battery(self):
        watch = SmartWatch("W-005", "Aleyna", "Galaxy Watch", 80, "paired", "AMOLED")
        self.assertFalse(watch.is_low_battery())
    # Cihazın durumunun doğru şekilde güncellenmesini test eder
    def test_update_status(self):
        watch = SmartWatch("W-006", "Aleyna", "Galaxy Watch", 80, "offline", "AMOLED")
        watch.status = "paired"
        self.assertEqual(watch.status, "paired")
    # Kullanımdan kaldırılmış cihazın durumunun değiştirilmesini reddeder
    def test_retired_status_cannot_be_changed(self):
        watch = SmartWatch("W-007", "Aleyna", "Galaxy Watch", 80, "retired", "AMOLED")
        with self.assertRaises(ValueError):
            watch.status = "paired"
class TestFitnessBand(unittest.TestCase):
    # Fitness Bilekliğinin doğru oluşturulmasını test eder
    def test_fitness_band_creation(self):
        band = FitnessBand("B-001", "Aleyna", "Mi Band", 90, "paired", True)
        self.assertEqual(band.device_id, "B-001")
        self.assertEqual(band.owner_name, "Aleyna")
        self.assertEqual(band.battery_level, 90)
        self.assertEqual(band.water_resistant, True)
    # Fitness Bilekliğine geçersiz suya dayanıklık değeri verilmesini test eder
    def test_invalid_water_resistance(self):
        with self.assertRaises(TypeError):
            FitnessBand("B-003", "Aleyna", "Mi Band", 80, "offline", "evet")
class TestSmartRing(unittest.TestCase):
    # Akıllı yüzüğün doğru oluşturulmasını test eder
    def test_smart_ring_creation(self):
        ring = SmartRing("R-001", "Aleyna", "Oura Ring", 85, "paired", 8)
        self.assertEqual(ring.device_id, "R-001")
        self.assertEqual(ring.owner_name, "Aleyna")
        self.assertEqual(ring.battery_level, 85)
        self.assertEqual(ring.ring_size, 8)
    # Geçersiz yüzük ölçüsü girildiğinde hata oluşmasını test eder
    def test_invalid_ring_size(self):
        with self.assertRaises(ValueError):
            SmartRing("R-004", "Aleyna", "Oura Ring", 80, "offline", 20)
if __name__ == "__main__":
    unittest.main()