import unittest
from datetime import datetime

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
    SleepMeasurement,
    StepMeasurement,
)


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


if __name__ == "__main__":
    unittest.main()