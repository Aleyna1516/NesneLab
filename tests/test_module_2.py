import tempfile
from pathlib import Path

import unittest
from datetime import datetime, timedelta

from app.module_2.base import MeasurementBase
from app.module_2.exceptions import (
    DeviceNotPairedError,
    DuplicateMeasurementError,
    InvalidMeasurementValueError,
    InvalidStatusTransitionError,
    MeasurementError,
    MeasurementNotFoundError,
)
from app.module_2.implementations import (
    HeartRateMeasurement,
    MeasurementService,
    SleepMeasurement,
    StepMeasurement,
)
from app.module_2.repository import MeasurementRepository


# MeasurementBase soyut sinifi, kapsulleme ve durum gecislerini test eder.
class TestMeasurementBaseAndExceptions(unittest.TestCase):
    # Her testten once ortak tarih nesnesini hazirlar.
    def setUp(self) -> None:
        self.now = datetime(2026, 12, 8, 10, 30, 0)

    # Soyut temel siniftan dogrudan nesne uretilemedigini dogrular.
    def test_cannot_instantiate_abstract_base(self) -> None:
        with self.assertRaises(TypeError):
            MeasurementBase("M-1", "DEV-1", 100, self.now)

    # Tum ozel hata siniflarinin MeasurementError alt sinifi oldugunu test eder.
    def test_exception_hierarchy(self) -> None:
        self.assertTrue(issubclass(InvalidMeasurementValueError, MeasurementError))
        self.assertTrue(issubclass(InvalidStatusTransitionError, MeasurementError))
        self.assertTrue(issubclass(MeasurementNotFoundError, MeasurementError))
        self.assertTrue(issubclass(DuplicateMeasurementError, MeasurementError))
        self.assertTrue(issubclass(DeviceNotPairedError, MeasurementError))

    # Gecersiz measurement_id ve device_id degerlerinin reddedildigini test eder.
    def test_invalid_ids_raise_error(self) -> None:
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("", "DEV-1", 1000, self.now)
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("   ", "DEV-1", 1000, self.now)
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("M-1", "", 1000, self.now)
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("M-1", 12345, 1000, self.now)

    # Sayisal olmayan veya bool tipindeki olcum degerlerinin reddedildigini test eder.
    def test_invalid_value_types_raise_error(self) -> None:
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("M-1", "DEV-1", "bin", self.now)
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("M-1", "DEV-1", True, self.now)
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("M-1", "DEV-1", None, self.now)

    # ISO formatindaki tarih metninin datetime nesnesine donustugunu test eder.
    def test_recorded_at_iso_string_parsing(self) -> None:
        item = StepMeasurement("M-1", "DEV-1", 2500, "2026-12-08T12:15:00")
        self.assertIsInstance(item.recorded_at, datetime)
        self.assertEqual(item.recorded_at, datetime(2026, 12, 8, 12, 15, 0))

    # Gecersiz tarih formati veya tipinde hata firlatildigini test eder.
    def test_invalid_recorded_at_raises_error(self) -> None:
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("M-1", "DEV-1", 2500, "08-12-2026-hatali")
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("M-1", "DEV-1", 2500, 20261208)

    # Gecerli durum gecislerinin (raw -> validated/rejected -> archived) calistigini test eder.
    def test_valid_status_transitions(self) -> None:
        item_valid = StepMeasurement("M-1", "DEV-1", 3000, self.now)
        self.assertEqual(item_valid.status, "raw")
        item_valid.mark_validated()
        self.assertEqual(item_valid.status, "validated")
        item_valid.archive()
        self.assertEqual(item_valid.status, "archived")

        item_reject = StepMeasurement("M-2", "DEV-1", -10, self.now)
        item_reject.mark_rejected()
        self.assertEqual(item_reject.status, "rejected")
        item_reject.archive()
        self.assertEqual(item_reject.status, "archived")

    # Gecersiz durum gecislerinin ve bilinmeyen durumlarin engellendigini test eder.
    def test_invalid_status_transitions_raise_error(self) -> None:
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("M-1", "DEV-1", 3000, self.now, status="bilinmeyen")

        item = StepMeasurement("M-1", "DEV-1", 3000, self.now)
        with self.assertRaises(InvalidStatusTransitionError):
            item.archive()

        item.mark_validated()
        with self.assertRaises(InvalidStatusTransitionError):
            item.mark_rejected()

        item.archive()
        with self.assertRaises(InvalidStatusTransitionError):
            item.mark_validated()

    # Statik ve sinif metotlarinin beklenen degerleri dondurdugunu test eder.
    def test_base_static_and_class_methods(self) -> None:
        self.assertTrue(MeasurementBase.is_valid_status("raw"))
        self.assertFalse(MeasurementBase.is_valid_status("deleted"))
        self.assertEqual(MeasurementBase.get_valid_statuses(), ("raw", "validated", "rejected", "archived"))
        transitions = MeasurementBase.get_allowed_transitions()
        self.assertIn("validated", transitions["raw"])
        parsed = MeasurementBase.parse_timestamp("2026-12-08T09:00:00")
        self.assertEqual(parsed, datetime(2026, 12, 8, 9, 0, 0))


# StepMeasurement alt sinifinin tum ozellik ve hesaplamalarini test eder.
class TestStepMeasurement(unittest.TestCase):
    # Her testten once ortak tarih nesnesini hazirlar.
    def setUp(self) -> None:
        self.now = datetime(2026, 12, 8, 11, 0, 0)

    # Adim olcumu olusturma ve birim kontrolunu test eder.
    def test_create_step_measurement(self) -> None:
        step = StepMeasurement("STEP-1", "DEV-1", 8000, self.now, step_goal=10000, stride_length_m=0.8)
        self.assertEqual(step.measurement_id, "STEP-1")
        self.assertEqual(step.device_id, "DEV-1")
        self.assertEqual(step.value, 8000.0)
        self.assertEqual(step.step_goal, 10000)
        self.assertEqual(step.stride_length_m, 0.8)
        self.assertEqual(step.get_unit(), "adim")
        self.assertIn("STEP-1", str(step))

    # Gecerli ve gecersiz adim degerlerinin dogrulama sonucunu test eder.
    def test_step_validate_value_boundaries(self) -> None:
        self.assertTrue(StepMeasurement("S-1", "D-1", 0, self.now).validate_value())
        self.assertTrue(StepMeasurement("S-2", "D-1", 100000, self.now).validate_value())
        self.assertFalse(StepMeasurement("S-3", "D-1", -1, self.now).validate_value())
        self.assertFalse(StepMeasurement("S-4", "D-1", 100001, self.now).validate_value())

    # Gecersiz step_goal ve stride_length_m degerlerinde hata firlatildigini test eder.
    def test_step_invalid_properties_raise_error(self) -> None:
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("S-1", "D-1", 5000, self.now, step_goal=0)
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("S-1", "D-1", 5000, self.now, step_goal=-500)
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("S-1", "D-1", 5000, self.now, step_goal=True)
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("S-1", "D-1", 5000, self.now, stride_length_m=0.2)
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement("S-1", "D-1", 5000, self.now, stride_length_m=2.5)

    # Mesafe, kalori, aktivite seviyesi ve ozet metrik hesaplamalarini test eder.
    def test_step_metrics_and_summary(self) -> None:
        low_step = StepMeasurement("S-LOW", "D-1", 3000, self.now)
        self.assertEqual(low_step.get_activity_level(), "dusuk")

        mid_step = StepMeasurement("S-MID", "D-1", 8000, self.now, step_goal=10000, stride_length_m=0.8)
        self.assertEqual(mid_step.get_goal_completion_percentage(), 80.0)
        self.assertFalse(mid_step.is_goal_reached())
        self.assertEqual(mid_step.estimate_distance_km(), 6.4)
        self.assertEqual(mid_step.estimate_calories(), 320.0)
        self.assertEqual(mid_step.get_activity_level(), "orta")

        high_step = StepMeasurement("S-HIGH", "D-1", 12000, self.now, step_goal=10000)
        self.assertTrue(high_step.is_goal_reached())
        self.assertEqual(high_step.get_activity_level(), "yuksek")
        summary = high_step.calculate_summary_metric()
        self.assertEqual(summary["steps"], 12000)
        self.assertTrue(summary["goal_reached"])

    # Statik mesafe hesabi ve sozluk donusumlerini (to_dict/from_dict) test eder.
    def test_step_static_and_serialization(self) -> None:
        self.assertEqual(StepMeasurement.calculate_distance_from_steps(1000, 0.75), 0.75)
        with self.assertRaises(InvalidMeasurementValueError):
            StepMeasurement.calculate_distance_from_steps(-10, 0.75)

        original = StepMeasurement("S-DICT", "D-1", 9500, self.now, step_goal=12000, stride_length_m=0.78)
        data = original.to_dict()
        restored = StepMeasurement.from_dict(data)
        self.assertEqual(restored.measurement_id, original.measurement_id)
        self.assertEqual(restored.value, original.value)
        self.assertEqual(restored.step_goal, original.step_goal)
        self.assertEqual(restored.stride_length_m, original.stride_length_m)


# HeartRateMeasurement alt sinifinin tum ozellik ve hesaplamalarini test eder.
class TestHeartRateMeasurement(unittest.TestCase):
    # Her testten once ortak tarih nesnesini hazirlar.
    def setUp(self) -> None:
        self.now = datetime(2026, 12, 8, 12, 0, 0)

    # Nabiz olcumu olusturma ve sinir deger dogrulamasini test eder.
    def test_create_and_validate_heart_rate(self) -> None:
        hr = HeartRateMeasurement("HR-1", "DEV-1", 72, self.now, resting_heart_rate=60, user_age=22)
        self.assertEqual(hr.get_unit(), "bpm")
        self.assertTrue(hr.validate_value())
        self.assertFalse(hr.is_abnormal())

        self.assertTrue(HeartRateMeasurement("HR-MIN", "DEV-1", 30, self.now).validate_value())
        self.assertTrue(HeartRateMeasurement("HR-MAX", "DEV-1", 220, self.now).validate_value())
        self.assertFalse(HeartRateMeasurement("HR-LOW", "DEV-1", 29, self.now).validate_value())
        self.assertFalse(HeartRateMeasurement("HR-HIGH", "DEV-1", 221, self.now).validate_value())

    # Gecersiz dinlenme nabzi ve yas degerlerinde hata firlatildigini test eder.
    def test_heart_rate_invalid_properties_raise_error(self) -> None:
        with self.assertRaises(InvalidMeasurementValueError):
            HeartRateMeasurement("HR-1", "DEV-1", 75, self.now, resting_heart_rate=25)
        with self.assertRaises(InvalidMeasurementValueError):
            HeartRateMeasurement("HR-1", "DEV-1", 75, self.now, resting_heart_rate=130)
        with self.assertRaises(InvalidMeasurementValueError):
            HeartRateMeasurement("HR-1", "DEV-1", 75, self.now, user_age=3)
        with self.assertRaises(InvalidMeasurementValueError):
            HeartRateMeasurement("HR-1", "DEV-1", 75, self.now, user_age=130)
        with self.assertRaises(InvalidMeasurementValueError):
            HeartRateMeasurement.estimate_max_bpm(2)

    # Nabiz bolgesi, anormal nabiz tespiti ve rezerv kullanimini test eder.
    def test_heart_rate_zones_and_summary(self) -> None:
        hr_rest = HeartRateMeasurement("H-1", "D-1", 80, self.now, resting_heart_rate=60, user_age=20)
        self.assertEqual(hr_rest.get_max_heart_rate(), 200)
        self.assertEqual(hr_rest.get_heart_rate_zone(), "dinlenme")

        hr_fat = HeartRateMeasurement("H-2", "D-1", 120, self.now, resting_heart_rate=60, user_age=20)
        self.assertEqual(hr_fat.get_heart_rate_zone(), "yag_yakimi")

        hr_cardio = HeartRateMeasurement("H-3", "D-1", 140, self.now, resting_heart_rate=60, user_age=20)
        self.assertEqual(hr_cardio.get_heart_rate_zone(), "kardiyo")
        self.assertEqual(hr_cardio.get_reserve_usage_percentage(), 57.14)

        hr_peak = HeartRateMeasurement("H-4", "D-1", 185, self.now, resting_heart_rate=60, user_age=20)
        self.assertEqual(hr_peak.get_heart_rate_zone(), "zirve")
        self.assertTrue(hr_peak.is_abnormal())

        summary = hr_cardio.calculate_summary_metric()
        self.assertEqual(summary["heart_rate_zone"], "kardiyo")
        self.assertFalse(summary["is_abnormal"])

    # Nabiz olcumu sozluk donusumlerini (to_dict/from_dict) test eder.
    def test_heart_rate_serialization(self) -> None:
        original = HeartRateMeasurement("HR-DICT", "D-2", 95, self.now, resting_heart_rate=64, user_age=24)
        restored = HeartRateMeasurement.from_dict(original.to_dict())
        self.assertEqual(restored.measurement_id, original.measurement_id)
        self.assertEqual(restored.resting_heart_rate, 64.0)
        self.assertEqual(restored.user_age, 24)


# SleepMeasurement alt sinifinin tum ozellik ve hesaplamalarini test eder.
class TestSleepMeasurement(unittest.TestCase):
    # Her testten once ortak tarih nesnesini hazirlar.
    def setUp(self) -> None:
        self.now = datetime(2026, 12, 8, 7, 30, 0)

    # Uyku olcumu olusturma, buyuk/kucuk harf normalize etme ve sinir testlerini yapar.
    def test_create_and_validate_sleep(self) -> None:
        sleep = SleepMeasurement("SLP-1", "DEV-2", 8.0, self.now, sleep_stage="DEEP", target_hours=8.0)
        self.assertEqual(sleep.get_unit(), "saat")
        self.assertEqual(sleep.sleep_stage, "deep")
        self.assertTrue(sleep.validate_value())
        self.assertTrue(sleep.is_sufficient_sleep())

        self.assertFalse(SleepMeasurement("SLP-LOW", "DEV-2", -0.5, self.now).validate_value())
        self.assertFalse(SleepMeasurement("SLP-HIGH", "DEV-2", 25.0, self.now).validate_value())

    # Gecersiz uyku evresi ve hedef uyku suresi degerlerini test eder.
    def test_sleep_invalid_properties_raise_error(self) -> None:
        with self.assertRaises(InvalidMeasurementValueError):
            SleepMeasurement("SLP-1", "DEV-2", 7.0, self.now, sleep_stage="coma")
        with self.assertRaises(InvalidMeasurementValueError):
            SleepMeasurement("SLP-1", "DEV-2", 7.0, self.now, target_hours=0.5)
        with self.assertRaises(InvalidMeasurementValueError):
            SleepMeasurement("SLP-1", "DEV-2", 7.0, self.now, target_hours=20.0)
        with self.assertRaises(InvalidMeasurementValueError):
            SleepMeasurement.hours_to_minutes(-2)

    # Uyku kalite skoru, seviye etiketleri ve ozet metrigini test eder.
    def test_sleep_quality_and_summary(self) -> None:
        poor = SleepMeasurement("S-1", "D-2", 4.0, self.now, sleep_stage="awake", target_hours=8.0)
        self.assertEqual(poor.calculate_quality_score(), 20.0)
        self.assertEqual(poor.get_quality_label(), "zayif")

        medium = SleepMeasurement("S-2", "D-2", 6.0, self.now, sleep_stage="light", target_hours=8.0)
        self.assertEqual(medium.calculate_quality_score(), 56.25)
        self.assertEqual(medium.get_quality_label(), "orta")

        good = SleepMeasurement("S-3", "D-2", 8.0, self.now, sleep_stage="deep", target_hours=8.0)
        self.assertEqual(good.calculate_quality_score(), 100.0)
        self.assertEqual(good.get_quality_label(), "iyi")
        summary = good.calculate_summary_metric()
        self.assertEqual(summary["sleep_minutes"], 480)
        self.assertTrue(summary["is_sufficient"])

    # Uyku olcumu sozluk donusumlerini (to_dict/from_dict) test eder.
    def test_sleep_serialization(self) -> None:
        original = SleepMeasurement("SLP-DICT", "D-2", 7.5, self.now, sleep_stage="rem", target_hours=8.5)
        restored = SleepMeasurement.from_dict(original.to_dict())
        self.assertEqual(restored.measurement_id, original.measurement_id)
        self.assertEqual(restored.sleep_stage, "rem")
        self.assertEqual(restored.target_hours, 8.5)

# MeasurementRepository sinifinin CRUD ve filtreleme islemlerini test eder.
class TestMeasurementRepository(unittest.TestCase):
    # Her testten once bos repository ve ornek olcumler hazirlar.
    def setUp(self) -> None:
        self.repo = MeasurementRepository()
        self.base_time = datetime(2026, 12, 9, 10, 0, 0)
        self.step = StepMeasurement("M-1", "DEV-1", 8000, self.base_time)
        self.hr = HeartRateMeasurement("M-2", "DEV-1", 75, self.base_time + timedelta(hours=2))
        self.sleep = SleepMeasurement("M-3", "DEV-2", 7.5, self.base_time - timedelta(days=1))

    # Kayit ekleme, ID ile bulma ve tekrar ekleme hatalarini test eder.
    def test_add_get_find_and_duplicate(self) -> None:
        self.repo.add(self.step)
        self.assertEqual(self.repo.count(), 1)
        self.assertTrue(self.repo.exists("M-1"))
        self.assertEqual(self.repo.get_by_id("M-1"), self.step)
        self.assertIsNone(self.repo.find_by_id("YOK"))

        with self.assertRaises(DuplicateMeasurementError):
            self.repo.add(self.step)
        with self.assertRaises(InvalidMeasurementValueError):
            self.repo.add("gecersiz_nesne")
        with self.assertRaises(MeasurementNotFoundError):
            self.repo.get_by_id("YOK")

    # Kayit guncelleme, silme ve temizleme islemlerini test eder.
    def test_update_delete_and_clear(self) -> None:
        self.repo.add(self.step)
        self.step.mark_validated()
        self.repo.update(self.step)
        self.assertEqual(self.repo.get_by_id("M-1").status, "validated")

        deleted = self.repo.delete("M-1")
        self.assertEqual(deleted.measurement_id, "M-1")
        self.assertEqual(self.repo.count(), 0)

        with self.assertRaises(MeasurementNotFoundError):
            self.repo.delete("M-1")
        with self.assertRaises(MeasurementNotFoundError):
            self.repo.update(self.hr)
        with self.assertRaises(InvalidMeasurementValueError):
            self.repo.update("gecersiz_nesne")

        self.repo.add(self.hr)
        self.repo.add(self.sleep)
        self.repo.clear()
        self.assertEqual(self.repo.count(), 0)

    # Cihaza, tarih araligina, duruma ve ture gore filtrelemeyi test eder.
    def test_repository_filters_and_sorting(self) -> None:
        self.repo.add(self.step)
        self.repo.add(self.hr)
        self.repo.add(self.sleep)

        all_items = self.repo.get_all()
        self.assertEqual([m.measurement_id for m in all_items], ["M-3", "M-1", "M-2"])

        dev1_items = self.repo.filter_by_device("DEV-1")
        self.assertEqual(len(dev1_items), 2)
        self.assertEqual(self.repo.get_latest_by_device("DEV-1").measurement_id, "M-2")
        self.assertIsNone(self.repo.get_latest_by_device("DEV-999"))

        ranged = self.repo.filter_by_date_range(
            self.base_time - timedelta(hours=1),
            self.base_time + timedelta(hours=3),
        )
        self.assertEqual(len(ranged), 2)

        self.step.mark_validated()
        self.assertEqual(len(self.repo.filter_by_status("validated")), 1)
        self.assertEqual(len(self.repo.filter_by_type(SleepMeasurement)), 1)
        self.assertEqual(len(self.repo.export_all_as_dicts()), 3)

    # Gecersiz filtre parametrelerinde istisna firlatildigini test eder.
    def test_repository_invalid_filter_arguments(self) -> None:
        with self.assertRaises(InvalidMeasurementValueError):
            self.repo.filter_by_device("")
        with self.assertRaises(InvalidMeasurementValueError):
            self.repo.filter_by_date_range(self.base_time, self.base_time - timedelta(days=1))
        with self.assertRaises(InvalidMeasurementValueError):
            self.repo.filter_by_status("gecersiz_durum")
        with self.assertRaises(InvalidMeasurementValueError):
            self.repo.filter_by_type(dict)


# MeasurementService sinifinin is kurallarini ve analiz metotlarini test eder.
class TestMeasurementService(unittest.TestCase):
    # Her testten once repository, cihaz kontrolcusu ve servisi hazirlar.
    def setUp(self) -> None:
        self.repo = MeasurementRepository()
        self.paired_devices = {"DEV-1", "DEV-2"}
        self.service = MeasurementService(
            repository=self.repo,
            device_checker=lambda dev_id: dev_id in self.paired_devices,
        )
        self.now = datetime(2026, 12, 9, 14, 0, 0)

    # Gecersiz repository veya eslesmemis cihazla kayit engellemesini test eder.
    def test_service_init_and_device_pairing_check(self) -> None:
        with self.assertRaises(InvalidMeasurementValueError):
            MeasurementService(repository="gecersiz_repo")
        with self.assertRaises(InvalidMeasurementValueError):
            self.service.record_measurement("gecersiz_olcum")
        with self.assertRaises(DeviceNotPairedError):
            self.service.create_step_measurement("S-ERR", "DEV-999", 5000, self.now)

    # Olcum olusturma, dogrulama, reddetme, getirme ve silme akisini test eder.
    def test_create_validate_reject_and_delete(self) -> None:
        s1 = self.service.create_step_measurement("S-1", "DEV-1", 9000, self.now)
        hr_bad = self.service.create_heart_rate_measurement("HR-BAD", "DEV-1", 250, self.now)
        slp = self.service.create_sleep_measurement("SLP-1", "DEV-2", 8.0, self.now)

        self.assertEqual(self.service.validate_measurement("S-1").status, "validated")
        self.assertEqual(self.service.validate_measurement("HR-BAD").status, "rejected")
        self.assertEqual(self.service.reject_measurement("SLP-1").status, "rejected")
        self.assertEqual(self.service.get_measurement("S-1").measurement_id, s1.measurement_id)
        self.assertEqual(len(self.service.list_by_device("DEV-1")), 2)

        self.service.delete_measurement("HR-BAD")
        self.assertFalse(self.repo.exists(hr_bad.measurement_id))
        self.assertTrue(self.repo.exists(slp.measurement_id))

    # Tekil ve tarihe bagli toplu arsivleme kurallarini test eder.
    def test_archive_single_and_old_measurements(self) -> None:
        old_valid = self.service.create_step_measurement("OLD-V", "DEV-1", 7000, self.now - timedelta(days=10))
        self.service.validate_measurement(old_valid.measurement_id)
        self.service.create_step_measurement("OLD-RAW", "DEV-1", 6000, self.now - timedelta(days=10))
        recent = self.service.create_step_measurement("NEW-V", "DEV-1", 8000, self.now)
        self.service.validate_measurement(recent.measurement_id)

        archived_count = self.service.archive_old_measurements(self.now - timedelta(days=5))
        self.assertEqual(archived_count, 1)
        self.assertEqual(self.service.get_measurement("OLD-V").status, "archived")
        self.assertEqual(self.service.get_measurement("OLD-RAW").status, "raw")

        self.service.archive_measurement("NEW-V")
        self.assertEqual(self.service.get_measurement("NEW-V").status, "archived")

    # Gunluk ozet ve haftalik ortalama hesaplamalarini test eder.
    def test_daily_summary_and_weekly_average(self) -> None:
        self.service.create_step_measurement("S-1", "DEV-1", 8000, self.now)
        self.service.create_step_measurement("S-2", "DEV-1", 10000, self.now - timedelta(hours=2))
        self.service.create_step_measurement("S-OLD", "DEV-1", 20000, self.now - timedelta(days=10))
        self.service.create_step_measurement("S-RAW", "DEV-1", 5000, self.now - timedelta(days=1))
        self.service.create_heart_rate_measurement("H-1", "DEV-1", 80, self.now)
        self.service.create_heart_rate_measurement("H-BAD", "DEV-1", 250, self.now)

        for mid in ("S-1", "S-2", "S-OLD", "H-1", "H-BAD"):
            self.service.validate_measurement(mid)

        daily = self.service.generate_daily_summary(self.now, device_id="DEV-1")
        self.assertEqual(daily["total_records"], 4)
        self.assertEqual(daily["validated_count"], 3)
        self.assertEqual(daily["averages_by_type"]["StepMeasurement"], 9000.0)
        self.assertEqual(daily["averages_by_type"]["HeartRateMeasurement"], 80.0)

        weekly_steps = self.service.calculate_weekly_average(self.now, StepMeasurement, device_id="DEV-1")
        self.assertEqual(weekly_steps, 9000.0)

        no_sleep = self.service.calculate_weekly_average(self.now, SleepMeasurement, device_id="DEV-1")
        self.assertIsNone(no_sleep)

        with self.assertRaises(InvalidMeasurementValueError):
            self.service.calculate_weekly_average(self.now, str)

    # Cok bicimlilik metotlarinin (validate_batch ve build_polymorphic_summaries) calismasini test eder.
    def test_polymorphic_batch_validation_and_summaries(self) -> None:
        m1 = self.service.create_step_measurement("P-1", "DEV-1", 10500, self.now)
        m2 = self.service.create_heart_rate_measurement("P-2", "DEV-1", 260, self.now)
        m3 = self.service.create_sleep_measurement("P-3", "DEV-2", 8.0, self.now)

        batch = self.service.validate_batch([m1, m2, m3])
        self.assertEqual(len(batch["validated"]), 2)
        self.assertEqual(len(batch["rejected"]), 1)
        self.assertEqual(batch["rejected"][0].measurement_id, "P-2")

        summaries = self.service.build_polymorphic_summaries([m1, m2, m3])
        self.assertEqual(len(summaries), 3)
        self.assertEqual(summaries[0]["unit"], "adim")
        self.assertEqual(summaries[1]["unit"], "bpm")
        self.assertEqual(summaries[2]["unit"], "saat")

        with self.assertRaises(InvalidMeasurementValueError):
            self.service.validate_batch(["gecersiz"])
        with self.assertRaises(InvalidMeasurementValueError):
            self.service.build_polymorphic_summaries(["gecersiz"])

# MeasurementRepository sinifinin gelismis filtre ve JSON islemlerini test eder.
class TestRepositoryAdvancedAndJson(unittest.TestCase):
    # Her testten once ornek kayitlarla dolu repository hazirlar.
    def setUp(self) -> None:
        self.repo = MeasurementRepository()
        self.now = datetime(2026, 12, 9, 15, 0, 0)
        self.m1 = StepMeasurement("A-1", "DEV-1", 6000, self.now - timedelta(hours=3))
        self.m2 = HeartRateMeasurement("A-2", "DEV-1", 75, self.now)
        self.m3 = SleepMeasurement("A-3", "DEV-2", 7.0, self.now + timedelta(hours=1))
        self.m1.mark_validated()
        self.repo.add(self.m1)
        self.repo.add(self.m2)
        self.repo.add(self.m3)

    # Cihaz-durum, deger araligi, en eski kayit ve sayim metotlarini test eder.
    def test_advanced_filters_and_counts(self) -> None:
        dev1_valid = self.repo.filter_by_device_and_status("DEV-1", "validated")
        self.assertEqual(len(dev1_valid), 1)
        self.assertEqual(dev1_valid[0].measurement_id, "A-1")

        in_range = self.repo.filter_by_value_range(50, 100)
        self.assertEqual([m.measurement_id for m in in_range], ["A-2"])

        self.assertEqual(self.repo.get_oldest_by_device("DEV-1").measurement_id, "A-1")
        self.assertIsNone(self.repo.get_oldest_by_device("DEV-YOK"))
        self.assertEqual(self.repo.count_by_status(), {"validated": 1, "raw": 2})
        self.assertEqual(self.repo.count_by_device(), {"DEV-1": 2, "DEV-2": 1})
        self.assertEqual(self.repo.get_device_ids(), ["DEV-1", "DEV-2"])

        removed = self.repo.delete_by_device("DEV-1")
        self.assertEqual(removed, 2)
        self.assertEqual(self.repo.count(), 1)

    # Gelismis filtrelerde gecersiz girislerin hata firlattigini test eder.
    def test_advanced_filter_invalid_inputs(self) -> None:
        with self.assertRaises(InvalidMeasurementValueError):
            self.repo.filter_by_device_and_status("DEV-1", "hatali")
        with self.assertRaises(InvalidMeasurementValueError):
            self.repo.filter_by_value_range(100, 50)
        with self.assertRaises(InvalidMeasurementValueError):
            self.repo.filter_by_value_range(True, 100)
        with self.assertRaises(InvalidMeasurementValueError):
            self.repo.filter_by_value_range("a", 100)

    # JSON dosyasina yazma, geri okuma ve bozuk dosya hatalarini test eder.
    def test_json_save_load_and_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            file_path = str(Path(tmp_dir) / "measurements.json")
            saved_path = self.repo.save_to_json(file_path)
            self.assertTrue(Path(saved_path).exists())

            new_repo = MeasurementRepository()
            loaded = new_repo.load_from_json(file_path, MeasurementService.deserialize_measurement)
            self.assertEqual(loaded, 3)
            self.assertEqual(new_repo.get_by_id("A-1").status, "validated")
            self.assertIsInstance(new_repo.get_by_id("A-2"), HeartRateMeasurement)
            self.assertIsInstance(new_repo.get_by_id("A-3"), SleepMeasurement)

            bad_json_path = Path(tmp_dir) / "bad.json"
            bad_json_path.write_text("{bozuk json", encoding="utf-8")
            with self.assertRaises(InvalidMeasurementValueError):
                new_repo.load_from_json(str(bad_json_path), MeasurementService.deserialize_measurement)

            not_list_path = Path(tmp_dir) / "obj.json"
            not_list_path.write_text('{"tek": 1}', encoding="utf-8")
            with self.assertRaises(InvalidMeasurementValueError):
                new_repo.load_from_json(str(not_list_path), MeasurementService.deserialize_measurement)

            with self.assertRaises(MeasurementNotFoundError):
                new_repo.load_from_json(str(Path(tmp_dir) / "yok.json"), MeasurementService.deserialize_measurement)
            with self.assertRaises(InvalidMeasurementValueError):
                self.repo.save_to_json("")


# MeasurementService sinifinin istatistik, karsilastirma ve entegrasyon yardimcilarini test eder.
class TestServiceAnalyticsAndIntegration(unittest.TestCase):
    # Her testten once servis ve ortak tarih bilgilerini hazirlar.
    def setUp(self) -> None:
        self.repo = MeasurementRepository()
        self.service = MeasurementService(repository=self.repo)
        self.today = datetime(2026, 12, 9, 16, 0, 0)
        self.yesterday = self.today - timedelta(days=1)

    # Dogrulanmis, reddedilmis, anormal nabiz ve yetersiz uyku sorgularini test eder.
    def test_status_and_alert_helper_queries(self) -> None:
        self.service.create_heart_rate_measurement("H-OK", "DEV-1", 72, self.today)
        self.service.create_heart_rate_measurement("H-HIGH", "DEV-1", 190, self.today)
        self.service.create_heart_rate_measurement("H-LOW", "DEV-1", 45, self.today)
        self.service.create_heart_rate_measurement("H-REJ", "DEV-1", 260, self.today)
        self.service.create_sleep_measurement("SL-LOW", "DEV-1", 5.5, self.today, target_hours=8.0)
        self.service.create_sleep_measurement("SL-OK", "DEV-1", 8.5, self.today, target_hours=8.0)

        for mid in ("H-OK", "H-HIGH", "H-LOW", "H-REJ", "SL-LOW", "SL-OK"):
            self.service.validate_measurement(mid)

        self.assertEqual(len(self.service.get_validated_measurements("DEV-1")), 5)
        self.assertEqual(len(self.service.get_rejected_measurements("DEV-1")), 1)
        self.assertEqual(len(self.service.get_validated_measurements()), 5)
        self.assertEqual(len(self.service.get_rejected_measurements()), 1)

        abnormals = self.service.get_abnormal_heart_rates("DEV-1")
        self.assertEqual({m.measurement_id for m in abnormals}, {"H-HIGH", "H-LOW"})

        low_sleeps = self.service.get_low_sleep_records("DEV-1")
        self.assertEqual([m.measurement_id for m in low_sleeps], ["SL-LOW"])

    # Tur bazli istatistik (min, max, ortalama, tek/cift medyan) hesabini test eder.
    def test_calculate_type_statistics(self) -> None:
        empty_stats = self.service.calculate_type_statistics(StepMeasurement, device_id="DEV-1")
        self.assertEqual(empty_stats["count"], 0)
        self.assertIsNone(empty_stats["median"])

        self.service.create_step_measurement("S-1", "DEV-1", 6000, self.yesterday)
        self.service.create_step_measurement("S-2", "DEV-1", 8000, self.today - timedelta(hours=2))
        self.service.create_step_measurement("S-3", "DEV-1", 10000, self.today)
        for mid in ("S-1", "S-2", "S-3"):
            self.service.validate_measurement(mid)

        odd_stats = self.service.calculate_type_statistics(StepMeasurement, device_id="DEV-1")
        self.assertEqual(odd_stats, {"count": 3, "min": 6000.0, "max": 10000.0, "average": 8000.0, "median": 8000.0})

        self.service.create_step_measurement("S-4", "DEV-1", 12000, self.today + timedelta(hours=1))
        self.service.validate_measurement("S-4")
        even_stats = self.service.calculate_type_statistics(StepMeasurement, device_id="DEV-1")
        self.assertEqual(even_stats["median"], 9000.0)
        self.assertEqual(even_stats["average"], 9000.0)

        with self.assertRaises(InvalidMeasurementValueError):
            self.service.calculate_type_statistics(int)

    # Iki gunun ortalama karsilastirmasi ve trend analizini test eder.
    def test_compare_daily_averages_and_overview(self) -> None:
        no_data = self.service.compare_daily_averages(self.yesterday, self.today, StepMeasurement, device_id="DEV-1")
        self.assertEqual(no_data["trend"], "yetersiz_veri")

        self.service.create_step_measurement("D1-S", "DEV-1", 8000, self.yesterday)
        self.service.create_step_measurement("D2-S", "DEV-1", 10000, self.today)
        self.service.create_heart_rate_measurement("D2-H", "DEV-1", 74, self.today)
        self.service.create_sleep_measurement("D2-SL", "DEV-1", 7.5, self.today)
        for mid in ("D1-S", "D2-S", "D2-H", "D2-SL"):
            self.service.validate_measurement(mid)

        comp_up = self.service.compare_daily_averages(self.yesterday, self.today, StepMeasurement, device_id="DEV-1")
        self.assertEqual(comp_up["delta"], 2000.0)
        self.assertEqual(comp_up["change_pct"], 25.0)
        self.assertEqual(comp_up["trend"], "artis")

        comp_down = self.service.compare_daily_averages(self.today, self.yesterday, StepMeasurement, device_id="DEV-1")
        self.assertEqual(comp_down["trend"], "azalis")

        comp_flat = self.service.compare_daily_averages(self.today, self.today, StepMeasurement, device_id="DEV-1")
        self.assertEqual(comp_flat["trend"], "sabit")

        overview = self.service.get_device_health_overview("DEV-1")
        self.assertEqual(overview["validated_count"], 4)
        self.assertEqual(overview["latest_step"], 10000.0)
        self.assertEqual(overview["latest_heart_rate"], 74.0)
        self.assertEqual(overview["latest_sleep"], 7.5)

    # Servis JSON disa/ice aktarma ve deserialize_measurement hata kontrollerini test eder.
    def test_service_json_and_deserialize_methods(self) -> None:
        supported = MeasurementService.get_supported_measurement_types()
        self.assertEqual(supported, (StepMeasurement, HeartRateMeasurement, SleepMeasurement))

        self.service.create_step_measurement("J-1", "DEV-1", 7500, self.today)
        self.service.validate_measurement("J-1")

        with tempfile.TemporaryDirectory() as tmp_dir:
            json_path = str(Path(tmp_dir) / "service_export.json")
            self.service.export_to_json(json_path)

            fresh_service = MeasurementService(repository=MeasurementRepository())
            count = fresh_service.import_from_json(json_path)
            self.assertEqual(count, 1)
            self.assertEqual(fresh_service.get_measurement("J-1").value, 7500.0)

        with self.assertRaises(InvalidMeasurementValueError):
            MeasurementService.deserialize_measurement({"value": 100})
        with self.assertRaises(InvalidMeasurementValueError):
            MeasurementService.deserialize_measurement({"type": "UnknownType"})
        with self.assertRaises(InvalidMeasurementValueError):
            MeasurementService.deserialize_measurement({"type": "StepMeasurement", "measurement_id": "X"})
if __name__ == "__main__":
    unittest.main()