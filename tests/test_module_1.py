import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.module_1.base import WearableDeviceBase
from app.module_1.implementations import SmartWatch, FitnessBand, SmartRing, DeviceService
from app.module_1.repository import DeviceRepository
from app.module_1.exceptions import DeviceError, DeviceNotFoundError, DuplicateDeviceError, RetiredDeviceError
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
    # Metin olmayan ekran türünün TypeError verdiğini kontrol eder
    def test_invalid_screen_type_type(self):
        for screen in (None, 5, ["LCD"], True):
            with self.subTest(screen=screen):
                with self.assertRaises(TypeError):
                    SmartWatch("W-051", "Hakan", "Huawei GT", 66, "offline", screen)
    # Geçersiz ekran türü metinlerinin ValueError verdiğini kontrol eder
    def test_invalid_screen_type_value(self):
        for screen in ("OLED", "", "amoled", "IPS"):
            with self.subTest(screen=screen):
                with self.assertRaises(ValueError):
                    SmartWatch("W-052", "Hakan", "Huawei GT", 66, "offline", screen)
    # Tüm geçerli ekran türlerinin kabul edildiğini kontrol eder
    def test_valid_screen_types(self):
        for screen in SmartWatch.VALID_SCREENS:
            with self.subTest(screen=screen):
                watch = SmartWatch("W-053", "Aleyna", "Galaxy Watch", 70, "paired", screen)
                self.assertEqual(watch.screen_type, screen)
    # Akıllı saatin özet metnini doğru ürettiğini kontrol eder
    def test_get_info(self):
        watch = SmartWatch("W-054", "Aleyna", "Galaxy Watch", 80, "paired", "AMOLED")
        self.assertEqual(watch.get_info(), "SmartWatch Galaxy Watch (Aleyna - Pil: 80% - Ekran: AMOLED)")
    # Akıllı saatin tahmini kullanım süresini doğru hesapladığını kontrol eder
    def test_estimated_usage_hours(self):
        watch = SmartWatch("W-055", "Can", "Apple Watch", 80, "paired", "LCD")
        empty_watch = SmartWatch("W-056", "Can", "Apple Watch", 0, "offline", "e-ink")
        self.assertEqual(watch.estimated_usage_hours(), 40.0)
        self.assertEqual(empty_watch.estimated_usage_hours(), 0.0)
    # Akıllı saatin sözlüğe dönüşümünü ve sözlükten yeniden üretimini kontrol eder
    def test_to_dict_and_from_dict(self):
        watch = SmartWatch("W-057", "Selin", "Garmin Venu", 65, "syncing", "AMOLED")
        data = watch.to_dict()
        self.assertEqual(data, {"device_id": "W-057", "owner_name": "Selin", "model": "Garmin Venu", "battery_level": 65, "status": "syncing", "screen_type": "AMOLED"})
        restored = SmartWatch.from_dict(data)
        self.assertIsInstance(restored, SmartWatch)
        self.assertEqual(restored.to_dict(), data)
    # Akıllı saat sözlüğünde eksik veya fazla alan varsa hata verdiğini kontrol eder
    def test_from_dict_invalid_keys(self):
        missing_data = {"device_id": "W-058", "owner_name": "Ali", "model": "Watch", "battery_level": 50, "status": "offline"}
        extra_data = {"device_id": "W-058", "owner_name": "Ali", "model": "Watch", "battery_level": 50, "status": "offline", "screen_type": "LCD", "color": "black"}
        with self.assertRaises(ValueError):
            SmartWatch.from_dict(missing_data)
        with self.assertRaises(ValueError):
            SmartWatch.from_dict(extra_data)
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
    # Bool olmayan su geçirmezlik değerlerinin TypeError verdiğini kontrol eder
    def test_invalid_water_resistance_types(self):
        for value in (0, 1, None, [True]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    FitnessBand("B-004", "Ece", "Mi Band", 75, "offline", value)
    # Bilekliğin özet metnini su geçirmezlik durumuna göre doğru ürettiğini kontrol eder
    def test_get_info(self):
        resistant = FitnessBand("B-005", "Kaan", "FitBit", 90, "paired", True)
        non_resistant = FitnessBand("B-006", "Ece", "Mi Band", 40, "offline", False)
        self.assertEqual(resistant.get_info(), "FitnessBand FitBit (Kaan - Pil: 90% - Su geçirmez)")
        self.assertEqual(non_resistant.get_info(), "FitnessBand Mi Band (Ece - Pil: 40% - Su geçirmez değil)")
    # Bilekliğin tahmini kullanım süresini doğru hesapladığını kontrol eder
    def test_estimated_usage_hours(self):
        band = FitnessBand("B-007", "Kaan", "Mi Band", 55, "paired", True)
        empty_band = FitnessBand("B-008", "Kaan", "Mi Band", 0, "offline", False)
        self.assertEqual(band.estimated_usage_hours(), 55.0)
        self.assertEqual(empty_band.estimated_usage_hours(), 0.0)
    # Bilekliğin sözlüğe dönüşümünü ve sözlükten yeniden üretimini kontrol eder
    def test_to_dict_and_from_dict(self):
        band = FitnessBand("B-009", "Aleyna", "Mi Band 9", 72, "paired", False)
        data = band.to_dict()
        self.assertEqual(data, {"device_id": "B-009", "owner_name": "Aleyna", "model": "Mi Band 9", "battery_level": 72, "status": "paired", "water_resistant": False})
        restored = FitnessBand.from_dict(data)
        self.assertIsInstance(restored, FitnessBand)
        self.assertEqual(restored.to_dict(), data)
    # Bileklik sözlüğünde eksik veya fazla alan varsa hata verdiğini kontrol eder
    def test_from_dict_invalid_keys(self):
        missing_data = {"device_id": "B-010", "owner_name": "Ece", "model": "FitBit", "battery_level": 60, "status": "offline"}
        extra_data = {"device_id": "B-010", "owner_name": "Ece", "model": "FitBit", "battery_level": 60, "status": "offline", "water_resistant": True, "strap": "silicone"}
        with self.assertRaises(ValueError):
            FitnessBand.from_dict(missing_data)
        with self.assertRaises(ValueError):
            FitnessBand.from_dict(extra_data)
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
    # Yüzük ölçüsü sınır değerlerinin kabul edildiğini kontrol eder
    def test_ring_size_boundaries_valid(self):
        self.assertEqual(SmartRing("R-005", "Zeynep", "Oura Ring", 70, "paired", 5).ring_size, 5)
        self.assertEqual(SmartRing("R-006", "Zeynep", "Oura Ring", 70, "paired", 15).ring_size, 15)
    # Aralık dışındaki yüzük ölçülerinin ValueError verdiğini kontrol eder
    def test_ring_size_out_of_range(self):
        for size in (4, 16, 0, -5):
            with self.subTest(size=size):
                with self.assertRaises(ValueError):
                    SmartRing("R-007", "Ahmet", "Galaxy Ring", 60, "offline", size)
    # Tam sayı olmayan yüzük ölçülerinin TypeError verdiğini kontrol eder
    def test_ring_size_type_error(self):
        for size in ("8", 8.5, True, False, None):
            with self.subTest(size=size):
                with self.assertRaises(TypeError):
                    SmartRing("R-008", "Ahmet", "Galaxy Ring", 60, "offline", size)
    # Akıllı yüzüğün özet metnini doğru ürettiğini kontrol eder
    def test_get_info(self):
        ring = SmartRing("R-009", "Zeynep", "Galaxy Ring", 60, "paired", 9)
        self.assertEqual(ring.get_info(), "SmartRing Galaxy Ring (Zeynep - Pil: 60% - Yüzük ölçüsü: 9)")
    # Akıllı yüzüğün tahmini kullanım süresini doğru hesapladığını kontrol eder
    def test_estimated_usage_hours(self):
        ring = SmartRing("R-010", "Ayşe", "Oura Ring", 60, "paired", 10)
        empty_ring = SmartRing("R-011", "Ayşe", "Oura Ring", 0, "offline", 7)
        self.assertEqual(ring.estimated_usage_hours(), 90.0)
        self.assertEqual(empty_ring.estimated_usage_hours(), 0.0)
    # Akıllı yüzüğün sözlüğe dönüşümünü ve sözlükten yeniden üretimini kontrol eder
    def test_to_dict_and_from_dict(self):
        ring = SmartRing("R-012", "Aleyna", "Oura Ring", 85, "syncing", 7)
        data = ring.to_dict()
        self.assertEqual(data, {"device_id": "R-012", "owner_name": "Aleyna", "model": "Oura Ring", "battery_level": 85, "status": "syncing", "ring_size": 7})
        restored = SmartRing.from_dict(data)
        self.assertIsInstance(restored, SmartRing)
        self.assertEqual(restored.to_dict(), data)
    # Akıllı yüzük sözlüğünde eksik veya fazla alan varsa hata verdiğini kontrol eder
    def test_from_dict_invalid_keys(self):
        missing_data = {"device_id": "R-013", "owner_name": "Ayşe", "model": "Oura Ring", "battery_level": 50, "status": "offline"}
        extra_data = {"device_id": "R-013", "owner_name": "Ayşe", "model": "Oura Ring", "battery_level": 50, "status": "offline", "ring_size": 8, "material": "titanium"}
        with self.assertRaises(ValueError):
            SmartRing.from_dict(missing_data)
        with self.assertRaises(ValueError):
            SmartRing.from_dict(extra_data)
# WearableDeviceBase sınıfının ortak davranışlarını test eder
class TestDeviceBase(unittest.TestCase):
    # Soyut sınıftan doğrudan nesne üretilemediğini kontrol eder
    def test_abstract_class_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            WearableDeviceBase("W-300", "Ali", "Model X", 50, "offline")
    # Geçerli durumların değiştirilemez tuple olduğunu kontrol eder
    def test_valid_statuses_is_tuple(self):
        self.assertIsInstance(WearableDeviceBase.VALID_STATUSES, tuple)
        self.assertEqual(len(WearableDeviceBase.VALID_STATUSES), 4)
    # Metin alanlarındaki baştaki ve sondaki boşlukların temizlendiğini kontrol eder
    def test_text_fields_are_stripped(self):
        device = SmartWatch("  W-301  ", "  Selin  ", "  Pixel Watch  ", 50, "offline", "LCD")
        self.assertEqual(device.device_id, "W-301")
        self.assertEqual(device.owner_name, "Selin")
        self.assertEqual(device.model, "Pixel Watch")
    # Metin olmayan cihaz kimliğinin reddedildiğini kontrol eder
    def test_device_id_type_error(self):
        for value in (5, None, 3.5, ["W-302"], True):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    SmartWatch(value, "Ali", "Model X", 50, "offline", "LCD")
    # Boş cihaz kimliğinin reddedildiğini kontrol eder
    def test_device_id_empty_value_error(self):
        for value in ("", " ", "   "):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    SmartWatch(value, "Ali", "Model X", 50, "offline", "LCD")
    # Boş sahip adının reddedildiğini kontrol eder
    def test_owner_name_empty_value_error(self):
        with self.assertRaises(ValueError) as context:
            SmartWatch("W-304", "  ", "Model X", 50, "offline", "LCD")
        self.assertEqual(str(context.exception), "owner_name boş olamaz")
    # Sahip adının sonradan geçerli değerle değiştirilebildiğini kontrol eder
    def test_owner_name_setter_updates_value(self):
        device = SmartWatch("W-305", "Ali", "Model X", 50, "offline", "LCD")
        device.owner_name = "  Mehmet "
        self.assertEqual(device.owner_name, "Mehmet")
    # Tam sayı olmayan pil değerlerinin reddedildiğini kontrol eder
    def test_battery_type_error(self):
        for value in ("50", 50.5, True, False, None, [50]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    SmartWatch("W-309", "Ali", "Model X", value, "offline", "LCD")
    # Aralık dışındaki pil değerlerinin reddedildiğini kontrol eder
    def test_battery_range_error(self):
        for value in (-1, 101, 500, -100):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    SmartWatch("W-310", "Ali", "Model X", value, "offline", "LCD")
    # Pil sınır değerlerinin kabul edildiğini kontrol eder
    def test_battery_boundaries_are_valid(self):
        self.assertEqual(SmartWatch("W-311", "Ali", "Model X", 0, "offline", "LCD").battery_level, 0)
        self.assertEqual(SmartWatch("W-312", "Ali", "Model X", 100, "offline", "LCD").battery_level, 100)
    # Pil hata mesajlarının doğru olduğunu kontrol eder
    def test_battery_error_messages(self):
        with self.assertRaises(TypeError) as context:
            SmartWatch("W-313", "Ali", "Model X", "50", "offline", "LCD")
        self.assertEqual(str(context.exception), "Pil seviyesi tam sayı olmalı")
        with self.assertRaises(ValueError) as context:
            SmartWatch("W-314", "Ali", "Model X", 150, "offline", "LCD")
        self.assertEqual(str(context.exception), "Pil seviyesi 0 ile 100 arasında olmalı")
    # Geçersiz pil değerinin eski değeri bozmadığını kontrol eder
    def test_battery_invalid_keeps_old_value(self):
        device = SmartWatch("W-315", "Ali", "Model X", 64, "offline", "LCD")
        with self.assertRaises(ValueError):
            device.battery_level = 101
        self.assertEqual(device.battery_level, 64)
    # Durum metin değilse TypeError verildiğini kontrol eder
    def test_status_type_error(self):
        for value in (1, None, ["paired"], True):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    SmartWatch("W-316", "Ali", "Model X", 50, value, "LCD")
    # Geçersiz durumun reddedildiğini kontrol eder
    def test_status_invalid_value_error(self):
        for value in ("ofline", "PAIRED", "", "active"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    SmartWatch("W-317", "Ali", "Model X", 50, value, "LCD")
    # Tüm geçerli durumların kabul edildiğini kontrol eder
    def test_all_valid_statuses_are_accepted(self):
        for status in WearableDeviceBase.VALID_STATUSES:
            with self.subTest(status=status):
                self.assertEqual(SmartWatch("W-319", "Ali", "Model X", 50, status, "LCD").status, status)
    # Retired olmadan durumun serbestçe değişebildiğini kontrol eder
    def test_status_can_change_before_retired(self):
        device = SmartWatch("W-320", "Ali", "Model X", 50, "paired", "LCD")
        device.status = "syncing"
        device.status = "offline"
        self.assertEqual(device.status, "offline")
    # Retired cihazın durumunun hiçbir değere değişmediğini kontrol eder
    def test_retired_status_never_changes(self):
        device = SmartWatch("W-321", "Ali", "Model X", 50, "retired", "LCD")
        for status in ("paired", "syncing", "offline", "retired"):
            with self.subTest(status=status):
                with self.assertRaises(ValueError):
                    device.status = status
        self.assertEqual(device.status, "retired")
    # Retired hata mesajının doğru olduğunu kontrol eder
    def test_retired_error_message(self):
        device = SmartWatch("W-322", "Ali", "Model X", 50, "paired", "LCD")
        device.status = "retired"
        with self.assertRaises(ValueError) as context:
            device.status = "paired"
        self.assertEqual(str(context.exception), "Kullanımdan kaldırılmış cihazın durumu değiştirilemez")
    # Pil eşiğin altındaysa düşük sayıldığını kontrol eder
    def test_is_low_battery_true(self):
        for level in (0, 5, 19):
            with self.subTest(level=level):
                self.assertTrue(SmartWatch("W-323", "Ali", "Model X", level, "paired", "LCD").is_low_battery())
    # Pil eşiğe eşit veya üstündeyse düşük sayılmadığını kontrol eder
    def test_is_low_battery_false(self):
        for level in (20, 21, 50, 100):
            with self.subTest(level=level):
                self.assertFalse(SmartWatch("W-324", "Ali", "Model X", level, "paired", "LCD").is_low_battery())
    # Özel eşik değerinin kullanılabildiğini kontrol eder
    def test_is_low_battery_custom_threshold(self):
        device = SmartWatch("W-325", "Ali", "Model X", 40, "paired", "LCD")
        self.assertTrue(device.is_low_battery(50))
        self.assertFalse(device.is_low_battery(40))
        self.assertFalse(device.is_low_battery(30))
    # Tam sayı olmayan eşik değerinin reddedildiğini kontrol eder
    def test_is_low_battery_threshold_type_error(self):
        device = SmartWatch("W-326", "Ali", "Model X", 40, "paired", "LCD")
        for value in ("20", 20.5, True, None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    device.is_low_battery(value)
    # Aralık dışındaki eşik değerinin reddedildiğini kontrol eder
    def test_is_low_battery_threshold_range_error(self):
        device = SmartWatch("W-327", "Ali", "Model X", 40, "paired", "LCD")
        for value in (-1, 101):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    device.is_low_battery(value)
    # Geçerli pil güncellemesinin değeri değiştirdiğini kontrol eder
    def test_update_battery_valid(self):
        device = SmartWatch("W-328", "Ali", "Model X", 40, "paired", "LCD")
        device.update_battery(95)
        self.assertEqual(device.battery_level, 95)
    # Retired kontrolünün durumu doğru yansıttığını kontrol eder
    def test_is_retired(self):
        self.assertFalse(SmartWatch("W-330", "Ali", "Model X", 50, "paired", "LCD").is_retired())
        self.assertTrue(SmartWatch("W-331", "Ali", "Model X", 50, "retired", "LCD").is_retired())
    # Aktif durumların doğru ayırt edildiğini kontrol eder
    def test_is_active(self):
        expected = {"paired": True, "syncing": True, "offline": False, "retired": False}
        for status, result in expected.items():
            with self.subTest(status=status):
                self.assertEqual(SmartWatch("W-332", "Ali", "Model X", 50, status, "LCD").is_active(), result)
    # Pil kategorilerinin sınır değerlerde doğru hesaplandığını kontrol eder
    def test_battery_category(self):
        expected = {0: "critical", 9: "critical", 10: "low", 19: "low", 20: "normal", 79: "normal", 80: "full", 100: "full"}
        for level, category in expected.items():
            with self.subTest(level=level):
                self.assertEqual(SmartWatch("W-333", "Ali", "Model X", level, "paired", "LCD").battery_category(), category)
    # Soyut sınıf üzerinden from_dict ile nesne üretilemediğini kontrol eder
    def test_base_from_dict_cannot_build_abstract_class(self):
        data = {"device_id": "W-335", "owner_name": "Ali", "model": "M", "battery_level": 50, "status": "offline"}
        with self.assertRaises(TypeError):
            WearableDeviceBase.from_dict(data)
    # Base from_dict sözlük olmayan veride hata verdiğini kontrol eder
    def test_base_from_dict_not_dict(self):
        with self.assertRaises(TypeError):
            WearableDeviceBase.from_dict(["W-336"])
    # Geçerli durumların tuple olarak döndüğünü kontrol eder
    def test_get_valid_statuses(self):
        statuses = WearableDeviceBase.get_valid_statuses()
        self.assertEqual(statuses, ("paired", "syncing", "offline", "retired"))
        self.assertIsInstance(statuses, tuple)
    # Yüzde kontrolünün geçerli değerlerde True döndüğünü kontrol eder
    def test_is_valid_percentage_true(self):
        for value in (0, 1, 50, 100):
            with self.subTest(value=value):
                self.assertTrue(WearableDeviceBase.is_valid_percentage(value))
    # Yüzde kontrolünün geçersiz değerlerde False döndüğünü kontrol eder
    def test_is_valid_percentage_false(self):
        for value in (-1, 101, 5.5, "50", True, None):
            with self.subTest(value=value):
                self.assertFalse(WearableDeviceBase.is_valid_percentage(value))
    # Metin doğrulamanın boşlukları temizleyip döndürdüğünü kontrol eder
    def test_validate_text_returns_stripped(self):
        self.assertEqual(WearableDeviceBase.validate_text("  Ali ", "owner_name"), "Ali")
    # Metin doğrulamanın alan adını hata mesajına eklediğini kontrol eder
    def test_validate_text_uses_field_name(self):
        with self.assertRaises(TypeError) as context:
            WearableDeviceBase.validate_text(5, "model")
        self.assertEqual(str(context.exception), "model metin olmalı")
        with self.assertRaises(ValueError) as context:
            WearableDeviceBase.validate_text("  ", "model")
        self.assertEqual(str(context.exception), "model boş olamaz")
    # Anahtar doğrulamanın tam ve doğru sözlükte hata vermediğini kontrol eder
    def test_validate_keys_valid(self):
        self.assertIsNone(WearableDeviceBase.validate_keys({"a": 1, "b": 2}, ("a", "b")))
    # Anahtar doğrulamanın sözlük olmayan veride TypeError verdiğini kontrol eder
    def test_validate_keys_type_error(self):
        for invalid in ("metin", ["device_id", "owner_name"], None):
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    WearableDeviceBase.validate_keys(invalid, ("device_id", "owner_name"))
    # Anahtar doğrulamanın fazla ve eksik alan mesajlarını kontrol eder
    def test_validate_keys_missing_and_unknown(self):
        with self.assertRaises(ValueError) as context:
            WearableDeviceBase.validate_keys({"a": 1, "z": 2}, ("a", "b"))
        self.assertEqual(str(context.exception), "Geçersiz alan: z")
        with self.assertRaises(ValueError) as context:
            WearableDeviceBase.validate_keys({"a": 1}, ("a", "b"))
        self.assertEqual(str(context.exception), "Eksik giriş yaptınız")
    # Cihaz ID'sinin salt okunur olduğunu, retired korumalarını ve __str__ çıktısını kontrol eder
    def test_read_only_id_retired_guards_and_str(self):
        watch = SmartWatch("W-337", "Aleyna", "Galaxy Watch", 80, "paired", "AMOLED")
        self.assertEqual(str(watch), watch.get_info())
        with self.assertRaises(AttributeError):
            watch.device_id = "W-999"
        watch.status = "retired"
        with self.assertRaises(RetiredDeviceError):
            watch.update_battery(50)
        with self.assertRaises(RetiredDeviceError):
            watch.owner_name = "Mehmet"
        self.assertEqual(watch.device_id, "W-337")
        self.assertEqual(watch.battery_level, 80)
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
    # Depoda cihaz varlık kontrolünün doğru çalıştığını test eder
    def test_exists(self):
        watch = SmartWatch("W-107", "Aleyna", "Galaxy Watch", 70, "offline", "AMOLED")
        self._repository.add(watch)
        self.assertTrue(self._repository.exists("W-107"))
        self.assertTrue(self._repository.exists("  W-107  "))
        self.assertFalse(self._repository.exists("W-999"))
        with self.assertRaises(ValueError):
            self._repository.exists("   ")
        with self.assertRaises(TypeError):
            self._repository.exists(107)
    # Cihaz türüne göre filtrelemenin doğru çalıştığını test eder
    def test_filter_by_type(self):
        watch = SmartWatch("W-108", "Aleyna", "Galaxy Watch", 80, "paired", "AMOLED")
        band = FitnessBand("B-205", "Can", "Mi Band", 60, "paired", True)
        ring = SmartRing("R-303", "Deniz", "Oura Ring", 75, "offline", 8)
        self._repository.add(watch)
        self._repository.add(band)
        self._repository.add(ring)
        self.assertEqual(self._repository.filter_by_type(SmartWatch), [watch])
        self.assertEqual(self._repository.filter_by_type(FitnessBand), [band])
        self.assertEqual(len(self._repository.filter_by_type(WearableDeviceBase)), 3)
        for invalid_type in (int, "SmartWatch", None):
            with self.subTest(invalid_type=invalid_type):
                with self.assertRaises(TypeError):
                    self._repository.filter_by_type(invalid_type)
    # Depodaki sahip listesini ve temizleme işlemini test eder
    def test_owner_names_and_clear(self):
        self._repository.add(SmartWatch("W-109", "Zeynep", "Watch", 70, "paired", "LCD"))
        self._repository.add(FitnessBand("B-206", "Aleyna", "Band", 60, "paired", True))
        self._repository.add(SmartRing("R-304", "Aleyna", "Ring", 50, "offline", 8))
        self.assertEqual(self._repository.get_owner_names(), ["Aleyna", "Zeynep"])
        self._repository.clear()
        self.assertEqual(self._repository.count(), 0)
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
    # Cihazın durumunun servis üzerinden güncellendiğini kontrol eder
    def test_update_status(self):
        syncing_band = FitnessBand("B-210", "Aleyna", "Fitbit", 64, "offline", False)
        self._service.pair_device(syncing_band)
        self._service.update_status("B-210", "syncing")
        self.assertEqual(syncing_band.status, "syncing")
    # Geçersiz durum verilince hata oluştuğunu ve eski durumun korunduğunu kontrol eder
    def test_update_status_invalid(self):
        safe_ring = SmartRing("R-211", "Zeynep", "Galaxy Ring", 90, "offline", 11)
        self._service.pair_device(safe_ring)
        with self.assertRaises(ValueError):
            self._service.update_status("R-211", "ofline")
        self.assertEqual(safe_ring.status, "paired")
    # Cihazın pil seviyesinin servis üzerinden güncellenebilmesi kontrol eder
    def test_update_battery(self):
        charging_watch = SmartWatch("W-220", "Selin", "Garmin", 20, "offline", "e-ink")
        self._service.pair_device(charging_watch)
        self._service.update_battery("W-220", 85)
        self.assertEqual(charging_watch.battery_level, 85)
    # Geçersiz pil değerinde hata oluştuğunu ve eski değerin korunduğunu kontrol eder
    def test_update_battery_invalid(self):
        stable_watch = SmartWatch("W-221", "Elif", "Apple Watch", 55, "offline", "LCD")
        self._service.pair_device(stable_watch)
        with self.assertRaises(ValueError):
            self._service.update_battery("W-221", 150)
        with self.assertRaises(TypeError):
            self._service.update_battery("W-221", "50")
        self.assertEqual(stable_watch.battery_level, 55)
    # Olmayan cihazın durumu ve pili değiştirme kontrolü
    def test_update_not_found(self):
        with self.assertRaises(LookupError):
            self._service.update_status("Yok", "syncing")
        with self.assertRaises(LookupError):
            self._service.update_battery("Yok", 50)
    # Geçersiz veya boş repository verildiğinde hata vermesini test eder
    def test_service_invalid_repository(self):
        with self.assertRaises(ValueError):
            DeviceService(None)
        with self.assertRaises(TypeError):
            DeviceService("geçersiz")
    # Servis üzerinden kullanıcıya ait cihazların listelenmesini test eder
    def test_get_devices_by_owner(self):
        watch = SmartWatch("W-230", "Aleyna", "Galaxy Watch", 80, "offline", "AMOLED")
        band = FitnessBand("B-230", "Aleyna", "Mi band", 55, "offline", True)
        ring = SmartRing("R-230", "Deniz", "Oura Ring", 70, "offline", 8)
        self._service.pair_device(watch)
        self._service.pair_device(band)
        self._service.pair_device(ring)
        aleyna_devices = self._service.get_devices_by_owner("Aleyna")
        self.assertEqual(len(aleyna_devices), 2)
    # Düşük pilli cihazların varsayılan ve özel eşikle filtrelenmesini test eder
    def test_get_low_battery_devices(self):
        low_watch = SmartWatch("W-231", "Can", "Galaxy Watch", 15, "offline", "AMOLED")
        full_band = FitnessBand("B-231", "Ece", "Mi Band", 80, "offline", True)
        self._service.pair_device(low_watch)
        self._service.pair_device(full_band)
        low_defauld = self._service.get_low_battery_devices()
        self.assertEqual(len(low_defauld), 1)
        self.assertIs(low_defauld[0], low_watch)
        low_custom = self._service.get_low_battery_devices(85)
        self.assertEqual(len(low_custom), 2)
        with self.assertRaises(ValueError): 
            self._service.get_low_battery_devices(-5)
    # Servis üzerinden cihaz silme ve aktif/paired durum kontrolünü test eder
    def test_remove_and_status_checks(self):
        watch = SmartWatch("W-234", "Aleyna", "Watch", 80, "offline", "AMOLED")
        self._service.pair_device(watch)
        self.assertTrue(self._service.is_device_paired("W-234"))
        self.assertTrue(self._service.is_device_active("W-234"))
        self._service.update_status("W-234", "syncing")
        self.assertFalse(self._service.is_device_paired("W-234"))
        self.assertTrue(self._service.is_device_active("W-234"))
        self.assertFalse(self._service.is_device_active("YOK"))
        removed = self._service.remove_device("W-234")
        self.assertIs(removed, watch)
        self.assertFalse(self._repository.exists("W-234"))
        with self.assertRaises(DeviceNotFoundError):
            self._service.remove_device("W-234")
        # Cihaz devretme, kullanımdan kaldırma ve hata durumlarını test eder
    def test_transfer_and_retire_device(self):
        watch = SmartWatch("W-232", "Aleyna", "Watch", 70, "offline", "LCD")
        self._service.pair_device(watch)
        with self.assertRaises(DuplicateDeviceError):
            self._service.pair_device(SmartWatch("W-232", "Can", "Watch", 50, "offline", "LCD"))
        self._service.transfer_device("W-232", "Mehmet")
        self.assertEqual(watch.owner_name, "Mehmet")
        self._service.retire_device("W-232")
        self.assertTrue(watch.is_retired())
        with self.assertRaises(RetiredDeviceError):
            self._service.transfer_device("W-232", "Ayşe")
        with self.assertRaises(RetiredDeviceError):
            self._service.retire_device("W-232")
    # Servis istatistik, pil kategorisi, kritik pil ve özet rapor metotlarını test eder
    def test_service_reports_and_summaries(self):
        watch = SmartWatch("W-233", "Aleyna", "Galaxy Watch", 80, "offline", "AMOLED")
        band = FitnessBand("B-233", "Aleyna", "Mi Band", 8, "offline", True)
        ring = SmartRing("R-233", "Deniz", "Oura Ring", 4, "retired", 8)
        self._service.pair_device(watch)
        self._service.pair_device(band)
        self._repository.add(ring)
        self.assertEqual(self._service.get_device_count_by_owner("Aleyna"), 2)
        self.assertEqual(self._service.get_average_battery("Aleyna"), 44.0)
        self.assertEqual(self._service.get_total_usage_hours("Aleyna"), 48.0)
        self.assertEqual(self._service.get_owner_report("Aleyna"), [watch.get_info(), band.get_info()])
        self.assertEqual(self._service.get_status_summary(), {"paired": 2, "syncing": 0, "offline": 0, "retired": 1})
        self.assertEqual(self._service.get_devices_by_type(SmartWatch), [watch])
        self.assertEqual(self._service.get_critical_battery_devices(), [band])
        self.assertEqual(self._service.get_battery_categories(), {"W-233": "full", "B-233": "critical", "R-233": "critical"})
        with self.assertRaises(DeviceNotFoundError):
            self._service.get_average_battery("Yok")
# Özel cihaz hata sınıflarını ve kalıtımlarını test eder
class TestDeviceErrors(unittest.TestCase):
    # DeviceError sınıfının varsayılan ve özel mesajlarını kontrol eder
    def test_device_error_messages(self):
        default_err = DeviceError()
        custom_err = DeviceError("Özel hata")
        self.assertIsInstance(default_err, Exception)
        self.assertEqual(str(default_err), "Cihaz işlemi başarısız")
        self.assertEqual(str(custom_err), "Özel hata")
    # DeviceNotFoundError sınıfının DeviceError ve LookupError kalıtımını kontrol eder
    def test_device_not_found_error(self):
        err = DeviceNotFoundError()
        self.assertIsInstance(err, DeviceError)
        self.assertIsInstance(err, LookupError)
        self.assertEqual(str(err), "Cihaz bulunamadı")
    # DuplicateDeviceError sınıfının DeviceError ve ValueError kalıtımını kontrol eder
    def test_duplicate_device_error(self):
        err = DuplicateDeviceError()
        self.assertIsInstance(err, DeviceError)
        self.assertIsInstance(err, ValueError)
        self.assertEqual(str(err), "Bu ID ile kayıtlı cihaz zaten var")
    # RetiredDeviceError sınıfının DeviceError ve ValueError kalıtımını kontrol eder
    def test_retired_device_error(self):
        err = RetiredDeviceError()
        self.assertIsInstance(err, DeviceError)
        self.assertIsInstance(err, ValueError)
        self.assertEqual(str(err), "Kullanımdan kaldırılmış cihaz üzerinde işlem yapılamaz")
    # Özel hataların üst sınıflarıyla da yakalanabildiğini kontrol eder
    def test_catch_custom_errors_by_hierarchy(self):
        with self.assertRaises(DeviceError):
            raise DeviceNotFoundError("Bulunamadı")
        with self.assertRaises(LookupError):
            raise DeviceNotFoundError()
        with self.assertRaises(ValueError):
            raise DuplicateDeviceError()
        with self.assertRaises(ValueError):
            raise RetiredDeviceError()
if __name__ == "__main__":
    unittest.main()