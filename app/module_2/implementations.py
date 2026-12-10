from datetime import datetime, timedelta
from typing import Callable, Dict, List, Optional, Type

from app.module_2.base import MeasurementBase
from app.module_2.exceptions import (
    DeviceNotPairedError,
    InvalidMeasurementValueError,
)
from app.module_2.repository import MeasurementRepository


# Adim sayisi olcumlerini yoneten alt sinif.
class StepMeasurement(MeasurementBase):
    MIN_STEPS = 0
    MAX_STEPS = 100000
    DEFAULT_STRIDE_LENGTH_M = 0.75
    CALORIES_PER_STEP = 0.04

    # Adim olcumu nesnesini hedef ve adim uzunlugu ile baslatir.
    def __init__(
        self,
        measurement_id: str,
        device_id: str,
        value: float,
        recorded_at,
        step_goal: int = 10000,
        stride_length_m: float = DEFAULT_STRIDE_LENGTH_M,
        status: str = "raw",
    ):
        super().__init__(measurement_id, device_id, value, recorded_at, status)
        self.step_goal = step_goal
        self.stride_length_m = stride_length_m

    # Gunluk adim hedefini dondurur.
    @property
    def step_goal(self) -> int:
        return self._step_goal

    # Gunluk adim hedefini pozitif tam sayi olarak dogrular ve atar.
    @step_goal.setter
    def step_goal(self, new_goal: int) -> None:
        if isinstance(new_goal, bool) or not isinstance(new_goal, int) or new_goal <= 0:
            raise InvalidMeasurementValueError("step_goal pozitif bir tam sayi olmalidir.")
        self._step_goal = new_goal

    # Adim uzunlugunu metre cinsinden dondurur.
    @property
    def stride_length_m(self) -> float:
        return self._stride_length_m

    # Adim uzunlugunu mantikli metre araliginda dogrular ve atar.
    @stride_length_m.setter
    def stride_length_m(self, new_length: float) -> None:
        if isinstance(new_length, bool) or not isinstance(new_length, (int, float)):
            raise InvalidMeasurementValueError("stride_length_m sayisal olmalidir.")
        if not (0.3 <= float(new_length) <= 2.0):
            raise InvalidMeasurementValueError("stride_length_m 0.3 ile 2.0 metre arasinda olmalidir.")
        self._stride_length_m = float(new_length)

    # Adim sayisinin gecerli sinirlar icinde olup olmadigini kontrol eder.
    def validate_value(self) -> bool:
        return self.MIN_STEPS <= self.value <= self.MAX_STEPS

    # Adim olcumu birimini dondurur.
    def get_unit(self) -> str:
        return "adim"

    # Adim hedefinin yuzde kacinin tamamlandigini hesaplar.
    def get_goal_completion_percentage(self) -> float:
        return round((self.value / self.step_goal) * 100, 2)

    # Gunluk adim hedefine ulasilip ulasilmadigini dondurur.
    def is_goal_reached(self) -> bool:
        return self.value >= self.step_goal

    # Atilan adimlara gore tahmini mesafeyi kilometre olarak hesaplar.
    def estimate_distance_km(self) -> float:
        return self.calculate_distance_from_steps(self.value, self.stride_length_m)

    # Atilan adimlara gore tahmini yakilan kaloriyi hesaplar.
    def estimate_calories(self) -> float:
        return round(self.value * self.CALORIES_PER_STEP, 2)

    # Adim sayisina gore gunluk aktivite seviyesini siniflandirir.
    def get_activity_level(self) -> str:
        if self.value < 5000:
            return "dusuk"
        if self.value < 10000:
            return "orta"
        return "yuksek"

    # Adim olcumune ozel ozet metrik sozlugu uretir.
    def calculate_summary_metric(self) -> dict:
        return {
            "steps": int(self.value),
            "step_goal": self.step_goal,
            "goal_completion_pct": self.get_goal_completion_percentage(),
            "goal_reached": self.is_goal_reached(),
            "estimated_distance_km": self.estimate_distance_km(),
            "estimated_calories": self.estimate_calories(),
            "activity_level": self.get_activity_level(),
        }

    # Adim olcumunu ek alanlarla birlikte sozluge cevirir.
    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "step_goal": self.step_goal,
            "stride_length_m": self.stride_length_m,
            "goal_reached": self.is_goal_reached(),
        })
        return data

    # Verilen adim sayisi ve adim uzunlugundan kilometre mesafesi hesaplar.
    @staticmethod
    def calculate_distance_from_steps(steps: float, stride_length_m: float = DEFAULT_STRIDE_LENGTH_M) -> float:
        if steps < 0 or stride_length_m <= 0:
            raise InvalidMeasurementValueError("Adim sayisi negatif, adim uzunlugu sifir veya negatif olamaz.")
        return round((steps * stride_length_m) / 1000, 3)

    # Sozluk verisinden StepMeasurement nesnesi olusturur.
    @classmethod
    def from_dict(cls, data: dict) -> "StepMeasurement":
        return cls(
            measurement_id=data["measurement_id"],
            device_id=data["device_id"],
            value=data["value"],
            recorded_at=data["recorded_at"],
            step_goal=data.get("step_goal", 10000),
            stride_length_m=data.get("stride_length_m", cls.DEFAULT_STRIDE_LENGTH_M),
            status=data.get("status", "raw"),
        )

# Nabiz olcumlerini yoneten alt sinif.
class HeartRateMeasurement(MeasurementBase):
    MIN_BPM = 30.0
    MAX_BPM = 220.0
    DEFAULT_RESTING_HR = 65.0
    DEFAULT_AGE = 25

    # Nabiz olcumu nesnesini dinlenme nabzi ve yas bilgisiyle baslatir.
    def __init__(
        self,
        measurement_id: str,
        device_id: str,
        value: float,
        recorded_at,
        resting_heart_rate: float = DEFAULT_RESTING_HR,
        user_age: int = DEFAULT_AGE,
        status: str = "raw",
    ):
        super().__init__(measurement_id, device_id, value, recorded_at, status)
        self.resting_heart_rate = resting_heart_rate
        self.user_age = user_age

    # Dinlenme nabzi degerini dondurur.
    @property
    def resting_heart_rate(self) -> float:
        return self._resting_heart_rate

    # Dinlenme nabzini gecerli aralikta dogrular ve atar.
    @resting_heart_rate.setter
    def resting_heart_rate(self, new_resting_hr: float) -> None:
        if isinstance(new_resting_hr, bool) or not isinstance(new_resting_hr, (int, float)):
            raise InvalidMeasurementValueError("resting_heart_rate sayisal olmalidir.")
        if not (30.0 <= float(new_resting_hr) <= 120.0):
            raise InvalidMeasurementValueError("resting_heart_rate 30 ile 120 bpm arasinda olmalidir.")
        self._resting_heart_rate = float(new_resting_hr)

    # Kullanici yasini dondurur.
    @property
    def user_age(self) -> int:
        return self._user_age

    # Kullanici yasini gecerli tam sayi araliginda dogrular ve atar.
    @user_age.setter
    def user_age(self, new_age: int) -> None:
        if isinstance(new_age, bool) or not isinstance(new_age, int):
            raise InvalidMeasurementValueError("user_age tam sayi olmalidir.")
        if not (5 <= new_age <= 120):
            raise InvalidMeasurementValueError("user_age 5 ile 120 arasinda olmalidir.")
        self._user_age = new_age

    # Nabiz degerinin 30-220 bpm sinirlari icinde olup olmadigini kontrol eder.
    def validate_value(self) -> bool:
        return self.MIN_BPM <= self.value <= self.MAX_BPM

    # Nabiz olcumu birimini dondurur.
    def get_unit(self) -> str:
        return "bpm"

    # Yasa gore tahmini maksimum nabzi hesaplar.
    def get_max_heart_rate(self) -> int:
        return self.estimate_max_bpm(self.user_age)

    # Nabzin olagan disi dusuk veya yuksek olup olmadigini kontrol eder.
    def is_abnormal(self) -> bool:
        return self.value < 50.0 or self.value > 180.0

    # Nabzin hangi egzersiz bolgesinde oldugunu belirler.
    def get_heart_rate_zone(self) -> str:
        ratio = self.value / self.get_max_heart_rate()
        if ratio < 0.50:
            return "dinlenme"
        if ratio < 0.70:
            return "yag_yakimi"
        if ratio < 0.85:
            return "kardiyo"
        return "zirve"

    # Nabiz rezervinin yuzde kacinin kullanildigini hesaplar.
    def get_reserve_usage_percentage(self) -> float:
        reserve = self.get_max_heart_rate() - self.resting_heart_rate
        if reserve <= 0:
            return 0.0
        usage = ((self.value - self.resting_heart_rate) / reserve) * 100
        return round(max(0.0, usage), 2)

    # Nabiz olcumune ozel ozet metrik sozlugu uretir.
    def calculate_summary_metric(self) -> dict:
        return {
            "bpm": self.value,
            "resting_heart_rate": self.resting_heart_rate,
            "max_heart_rate": self.get_max_heart_rate(),
            "heart_rate_zone": self.get_heart_rate_zone(),
            "reserve_usage_pct": self.get_reserve_usage_percentage(),
            "is_abnormal": self.is_abnormal(),
        }

    # Nabiz olcumunu ek alanlarla birlikte sozluge cevirir.
    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "resting_heart_rate": self.resting_heart_rate,
            "user_age": self.user_age,
            "heart_rate_zone": self.get_heart_rate_zone(),
            "is_abnormal": self.is_abnormal(),
        })
        return data

    # Verilen yasa gore tahmini maksimum nabzi hesaplar.
    @staticmethod
    def estimate_max_bpm(age: int) -> int:
        if isinstance(age, bool) or not isinstance(age, int) or not (5 <= age <= 120):
            raise InvalidMeasurementValueError("Yas 5 ile 120 arasinda bir tam sayi olmalidir.")
        return 220 - age

    # Sozluk verisinden HeartRateMeasurement nesnesi olusturur.
    @classmethod
    def from_dict(cls, data: dict) -> "HeartRateMeasurement":
        return cls(
            measurement_id=data["measurement_id"],
            device_id=data["device_id"],
            value=data["value"],
            recorded_at=data["recorded_at"],
            resting_heart_rate=data.get("resting_heart_rate", cls.DEFAULT_RESTING_HR),
            user_age=data.get("user_age", cls.DEFAULT_AGE),
            status=data.get("status", "raw"),
        )

# Uyku suresi ve evresi olcumlerini yoneten alt sinif.
class SleepMeasurement(MeasurementBase):
    MIN_HOURS = 0.0
    MAX_HOURS = 24.0
    VALID_STAGES = ("awake", "light", "deep", "rem")
    DEFAULT_TARGET_HOURS = 8.0

    # Uyku olcumu nesnesini uyku evresi ve hedef sure ile baslatir.
    def __init__(
        self,
        measurement_id: str,
        device_id: str,
        value: float,
        recorded_at,
        sleep_stage: str = "deep",
        target_hours: float = DEFAULT_TARGET_HOURS,
        status: str = "raw",
    ):
        super().__init__(measurement_id, device_id, value, recorded_at, status)
        self.sleep_stage = sleep_stage
        self.target_hours = target_hours

    # Uyku evresini dondurur.
    @property
    def sleep_stage(self) -> str:
        return self._sleep_stage

    # Uyku evresini gecerli evreler arasindan dogrular ve atar.
    @sleep_stage.setter
    def sleep_stage(self, new_stage: str) -> None:
        if not isinstance(new_stage, str) or new_stage.strip().lower() not in self.VALID_STAGES:
            raise InvalidMeasurementValueError(f"sleep_stage su degerlerden biri olmalidir: {self.VALID_STAGES}")
        self._sleep_stage = new_stage.strip().lower()

    # Gunluk hedef uyku suresini saat cinsinden dondurur.
    @property
    def target_hours(self) -> float:
        return self._target_hours

    # Hedef uyku suresini mantikli saat araliginda dogrular ve atar.
    @target_hours.setter
    def target_hours(self, new_target: float) -> None:
        if isinstance(new_target, bool) or not isinstance(new_target, (int, float)):
            raise InvalidMeasurementValueError("target_hours sayisal olmalidir.")
        if not (1.0 <= float(new_target) <= 16.0):
            raise InvalidMeasurementValueError("target_hours 1.0 ile 16.0 saat arasinda olmalidir.")
        self._target_hours = float(new_target)

    # Uyku suresinin 0-24 saat sinirlari icinde olup olmadigini kontrol eder.
    def validate_value(self) -> bool:
        return self.MIN_HOURS <= self.value <= self.MAX_HOURS

    # Uyku olcumu birimini dondurur.
    def get_unit(self) -> str:
        return "saat"

    # Uyku suresinin hedef sureyi karsilayip karsilamadigini kontrol eder.
    def is_sufficient_sleep(self) -> bool:
        return self.value >= self.target_hours

    # Uyku suresi ve evresine gore 0-100 arasi kalite skoru hesaplar.
    def calculate_quality_score(self) -> float:
        stage_weights = {"awake": 0.4, "light": 0.75, "rem": 0.9, "deep": 1.0}
        duration_ratio = min(self.value / self.target_hours, 1.0)
        score = duration_ratio * stage_weights[self.sleep_stage] * 100
        return round(score, 2)

    # Uyku kalitesi skoruna gore seviye etiketi dondurur.
    def get_quality_label(self) -> str:
        score = self.calculate_quality_score()
        if score < 50:
            return "zayif"
        if score < 80:
            return "orta"
        return "iyi"

    # Uyku olcumune ozel ozet metrik sozlugu uretir.
    def calculate_summary_metric(self) -> dict:
        return {
            "sleep_hours": self.value,
            "sleep_minutes": self.hours_to_minutes(self.value),
            "sleep_stage": self.sleep_stage,
            "target_hours": self.target_hours,
            "is_sufficient": self.is_sufficient_sleep(),
            "quality_score": self.calculate_quality_score(),
            "quality_label": self.get_quality_label(),
        }

    # Uyku olcumunu ek alanlarla birlikte sozluge cevirir.
    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "sleep_stage": self.sleep_stage,
            "target_hours": self.target_hours,
            "quality_score": self.calculate_quality_score(),
        })
        return data

    # Saat cinsinden uyku suresini dakikaya cevirir.
    @staticmethod
    def hours_to_minutes(hours: float) -> int:
        if isinstance(hours, bool) or not isinstance(hours, (int, float)) or hours < 0:
            raise InvalidMeasurementValueError("Saat degeri negatif olmayan sayisal bir deger olmalidir.")
        return int(round(hours * 60))

    # Sozluk verisinden SleepMeasurement nesnesi olusturur.
    @classmethod
    def from_dict(cls, data: dict) -> "SleepMeasurement":
        return cls(
            measurement_id=data["measurement_id"],
            device_id=data["device_id"],
            value=data["value"],
            recorded_at=data["recorded_at"],
            sleep_stage=data.get("sleep_stage", "deep"),
            target_hours=data.get("target_hours", cls.DEFAULT_TARGET_HOURS),
            status=data.get("status", "raw"),
        )

# Olcum kayit, dogrulama, arsivleme ve analiz is kurallarini yoneten servis sinifi.
class MeasurementService:
    # Servisi repository ve istege bagli cihaz eslesme kontrolcusu ile baslatir.
    def __init__(
        self,
        repository: MeasurementRepository,
        device_checker: Optional[Callable[[str], bool]] = None,
    ) -> None:
        if not isinstance(repository, MeasurementRepository):
            raise InvalidMeasurementValueError("Gecerli bir MeasurementRepository verilmelidir.")
        self._repository = repository
        self._device_checker = device_checker

    # Cihazin eslesmis olup olmadigini kontrol eder.
    def _ensure_device_is_paired(self, device_id: str) -> None:
        if self._device_checker is not None and not self._device_checker(device_id):
            raise DeviceNotPairedError(f"Cihaz eslesmemis veya aktif degil: {device_id}")

    # Hazir bir olcum nesnesini cihaz kontrolunden gecirerek depoya kaydeder.
    def record_measurement(self, measurement: MeasurementBase) -> MeasurementBase:
        if not isinstance(measurement, MeasurementBase):
            raise InvalidMeasurementValueError("Sadece MeasurementBase nesneleri kaydedilebilir.")
        self._ensure_device_is_paired(measurement.device_id)
        return self._repository.add(measurement)

    # Yeni bir adim olcumu olusturur ve depoya kaydeder.
    def create_step_measurement(
        self,
        measurement_id: str,
        device_id: str,
        value: float,
        recorded_at,
        step_goal: int = 10000,
        stride_length_m: float = StepMeasurement.DEFAULT_STRIDE_LENGTH_M,
    ) -> StepMeasurement:
        measurement = StepMeasurement(
            measurement_id=measurement_id,
            device_id=device_id,
            value=value,
            recorded_at=recorded_at,
            step_goal=step_goal,
            stride_length_m=stride_length_m,
        )
        return self.record_measurement(measurement)

    # Yeni bir nabiz olcumu olusturur ve depoya kaydeder.
    def create_heart_rate_measurement(
        self,
        measurement_id: str,
        device_id: str,
        value: float,
        recorded_at,
        resting_heart_rate: float = HeartRateMeasurement.DEFAULT_RESTING_HR,
        user_age: int = HeartRateMeasurement.DEFAULT_AGE,
    ) -> HeartRateMeasurement:
        measurement = HeartRateMeasurement(
            measurement_id=measurement_id,
            device_id=device_id,
            value=value,
            recorded_at=recorded_at,
            resting_heart_rate=resting_heart_rate,
            user_age=user_age,
        )
        return self.record_measurement(measurement)

    # Yeni bir uyku olcumu olusturur ve depoya kaydeder.
    def create_sleep_measurement(
        self,
        measurement_id: str,
        device_id: str,
        value: float,
        recorded_at,
        sleep_stage: str = "deep",
        target_hours: float = SleepMeasurement.DEFAULT_TARGET_HOURS,
    ) -> SleepMeasurement:
        measurement = SleepMeasurement(
            measurement_id=measurement_id,
            device_id=device_id,
            value=value,
            recorded_at=recorded_at,
            sleep_stage=sleep_stage,
            target_hours=target_hours,
        )
        return self.record_measurement(measurement)

    # Olcumu kendi kuralina gore dogrular veya reddeder.
    def validate_measurement(self, measurement_id: str) -> MeasurementBase:
        measurement = self._repository.get_by_id(measurement_id)
        if measurement.validate_value():
            measurement.mark_validated()
        else:
            measurement.mark_rejected()
        return self._repository.update(measurement)

    # Olcumu dogrudan reddedilmis olarak isaretler.
    def reject_measurement(self, measurement_id: str) -> MeasurementBase:
        measurement = self._repository.get_by_id(measurement_id)
        measurement.mark_rejected()
        return self._repository.update(measurement)

    # Belirli bir olcumu arsivler.
    def archive_measurement(self, measurement_id: str) -> MeasurementBase:
        measurement = self._repository.get_by_id(measurement_id)
        measurement.archive()
        return self._repository.update(measurement)

    # Verilen tarihten onceki dogrulanmis veya reddedilmis olcumleri arsivler.
    def archive_old_measurements(self, before_date) -> int:
        cutoff = MeasurementBase.parse_timestamp(before_date)
        archived_count = 0
        for measurement in self._repository.get_all():
            if measurement.recorded_at < cutoff and measurement.status in ("validated", "rejected"):
                measurement.archive()
                self._repository.update(measurement)
                archived_count += 1
        return archived_count

    # ID ile tek bir olcum kaydini getirir.
    def get_measurement(self, measurement_id: str) -> MeasurementBase:
        return self._repository.get_by_id(measurement_id)

    # ID ile bir olcum kaydini depodan siler.
    def delete_measurement(self, measurement_id: str) -> MeasurementBase:
        return self._repository.delete(measurement_id)

    # Belirli bir cihaza ait tum olcumleri listeler.
    def list_by_device(self, device_id: str) -> List[MeasurementBase]:
        return self._repository.filter_by_device(device_id)

    # Tarih araligina ve istege bagli cihaza gore olcumleri listeler.
    def list_by_date_range(
        self,
        start_date,
        end_date,
        device_id: Optional[str] = None,
    ) -> List[MeasurementBase]:
        records = self._repository.filter_by_date_range(start_date, end_date)
        if device_id is not None:
            target = device_id.strip()
            records = [m for m in records if m.device_id == target]
        return records

    # Belirli bir gun icin dogrulanmis olcumlerin ozet raporunu uretir.
    def generate_daily_summary(self, target_date, device_id: Optional[str] = None) -> dict:
        day_dt = MeasurementBase.parse_timestamp(target_date)
        start_of_day = day_dt.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = day_dt.replace(hour=23, minute=59, second=59, microsecond=999999)
        records = self.list_by_date_range(start_of_day, end_of_day, device_id=device_id)
        validated_records = [m for m in records if m.status == "validated"]

        grouped: Dict[str, List[float]] = {}
        for item in validated_records:
            type_name = item.__class__.__name__
            grouped.setdefault(type_name, []).append(item.value)

        averages = {
            type_name: round(sum(values) / len(values), 2)
            for type_name, values in grouped.items()
        }
        return {
            "date": start_of_day.date().isoformat(),
            "device_id": device_id,
            "total_records": len(records),
            "validated_count": len(validated_records),
            "averages_by_type": averages,
        }

    # Bitis tarihinden geriye 7 gunluk dogrulanmis olcum ortalamasini hesaplar.
    def calculate_weekly_average(
        self,
        end_date,
        measurement_cls: Type[MeasurementBase],
        device_id: Optional[str] = None,
    ) -> Optional[float]:
        if not isinstance(measurement_cls, type) or not issubclass(measurement_cls, MeasurementBase):
            raise InvalidMeasurementValueError("Gecerli bir MeasurementBase alt sinifi verilmelidir.")
        end_dt = MeasurementBase.parse_timestamp(end_date)
        start_dt = end_dt - timedelta(days=6)
        records = self.list_by_date_range(start_dt, end_dt, device_id=device_id)
        matching = [
            m.value
            for m in records
            if isinstance(m, measurement_cls) and m.status == "validated"
        ]
        if not matching:
            return None
        return round(sum(matching) / len(matching), 2)

    # Cok bicimlilik ornegi 1: Farkli olcum turlerini tek dongude dogrular.
    def validate_batch(self, measurements: List[MeasurementBase]) -> Dict[str, List[MeasurementBase]]:
        result: Dict[str, List[MeasurementBase]] = {"validated": [], "rejected": []}
        for measurement in measurements:
            if not isinstance(measurement, MeasurementBase):
                raise InvalidMeasurementValueError("Listedeki tum ogeler MeasurementBase olmalidir.")
            if measurement.validate_value():
                measurement.mark_validated()
                result["validated"].append(measurement)
            else:
                measurement.mark_rejected()
                result["rejected"].append(measurement)
            if self._repository.exists(measurement.measurement_id):
                self._repository.update(measurement)
        return result

    # Cok bicimlilik ornegi 2: Farkli olcum turleri icin ortak arayuzle ozet uretir.
    def build_polymorphic_summaries(self, measurements: List[MeasurementBase]) -> List[dict]:
        summaries: List[dict] = []
        for measurement in measurements:
            if not isinstance(measurement, MeasurementBase):
                raise InvalidMeasurementValueError("Listedeki tum ogeler MeasurementBase olmalidir.")
            summaries.append({
                "measurement_id": measurement.measurement_id,
                "type": measurement.__class__.__name__,
                "unit": measurement.get_unit(),
                "status": measurement.status,
                "summary": measurement.calculate_summary_metric(),
            })
        return summaries

    # Belirli bir gun ve olcum turune ait dogrulanmis degerleri listeler.
    def _get_daily_validated_values(self, target_date, measurement_cls: Type[MeasurementBase], device_id: Optional[str] = None) -> List[float]:
        if not isinstance(measurement_cls, type) or not issubclass(measurement_cls, MeasurementBase):
            raise InvalidMeasurementValueError("Gecerli bir MeasurementBase alt sinifi verilmelidir.")
        day_dt = MeasurementBase.parse_timestamp(target_date)
        start_of_day = day_dt.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = day_dt.replace(hour=23, minute=59, second=59, microsecond=999999)
        records = self.list_by_date_range(start_of_day, end_of_day, device_id=device_id)
        return [m.value for m in records if isinstance(m, measurement_cls) and m.status == "validated"]

    # Dogrulanmis olcumleri istege bagli cihaz filtresiyle listeler.
    def get_validated_measurements(self, device_id: Optional[str] = None) -> List[MeasurementBase]:
        if device_id is not None:
            return self._repository.filter_by_device_and_status(device_id, "validated")
        return self._repository.filter_by_status("validated")

    # Reddedilmis olcumleri istege bagli cihaz filtresiyle listeler.
    def get_rejected_measurements(self, device_id: Optional[str] = None) -> List[MeasurementBase]:
        if device_id is not None:
            return self._repository.filter_by_device_and_status(device_id, "rejected")
        return self._repository.filter_by_status("rejected")

    # Uyari modulu icin olagan disi dogrulanmis nabiz olcumlerini listeler.
    def get_abnormal_heart_rates(self, device_id: Optional[str] = None) -> List[HeartRateMeasurement]:
        records = self.get_validated_measurements(device_id=device_id)
        return [m for m in records if isinstance(m, HeartRateMeasurement) and m.is_abnormal()]

    # Hedef ve uyari modulleri icin yetersiz uyku kayitlarini listeler.
    def get_low_sleep_records(self, device_id: Optional[str] = None) -> List[SleepMeasurement]:
        records = self.get_validated_measurements(device_id=device_id)
        return [m for m in records if isinstance(m, SleepMeasurement) and not m.is_sufficient_sleep()]

    # Belirli bir olcum turu icin adet, min, max, ortalama ve medyan hesaplar.
    def calculate_type_statistics(self, measurement_cls: Type[MeasurementBase], device_id: Optional[str] = None) -> dict:
        if not isinstance(measurement_cls, type) or not issubclass(measurement_cls, MeasurementBase):
            raise InvalidMeasurementValueError("Gecerli bir MeasurementBase alt sinifi verilmelidir.")
        records = self.get_validated_measurements(device_id=device_id)
        values = sorted(m.value for m in records if isinstance(m, measurement_cls))
        if not values:
            return {"count": 0, "min": None, "max": None, "average": None, "median": None}
        mid = len(values) // 2
        if len(values) % 2 == 1:
            median = values[mid]
        else:
            median = (values[mid - 1] + values[mid]) / 2
        average = round(sum(values) / len(values), 2)
        return {"count": len(values), "min": values[0], "max": values[-1], "average": average, "median": round(median, 2)}

    # Iki farkli gunun ayni turdeki dogrulanmis ortalamalarini karsilastirir.
    def compare_daily_averages(self, first_date, second_date, measurement_cls: Type[MeasurementBase], device_id: Optional[str] = None) -> dict:
        first_values = self._get_daily_validated_values(first_date, measurement_cls, device_id=device_id)
        second_values = self._get_daily_validated_values(second_date, measurement_cls, device_id=device_id)
        first_avg = round(sum(first_values) / len(first_values), 2) if first_values else None
        second_avg = round(sum(second_values) / len(second_values), 2) if second_values else None
        if first_avg is None or second_avg is None:
            return {"first_avg": first_avg, "second_avg": second_avg, "delta": None, "change_pct": None, "trend": "yetersiz_veri"}
        delta = round(second_avg - first_avg, 2)
        change_pct = round((delta / first_avg) * 100, 2) if first_avg != 0 else None
        trend = "artis" if delta > 0 else ("azalis" if delta < 0 else "sabit")
        return {"first_avg": first_avg, "second_avg": second_avg, "delta": delta, "change_pct": change_pct, "trend": trend}

    # Bir cihazin guncel olcum durumunu tek bir ozet sozlukte toplar.
    def get_device_health_overview(self, device_id: str) -> dict:
        records = self.list_by_device(device_id)
        steps = [m for m in records if isinstance(m, StepMeasurement) and m.status == "validated"]
        heart_rates = [m for m in records if isinstance(m, HeartRateMeasurement) and m.status == "validated"]
        sleeps = [m for m in records if isinstance(m, SleepMeasurement) and m.status == "validated"]
        validated_count = sum(1 for m in records if m.status == "validated")
        rejected_count = sum(1 for m in records if m.status == "rejected")
        latest_step = steps[-1].value if steps else None
        latest_hr = heart_rates[-1].value if heart_rates else None
        latest_sleep = sleeps[-1].value if sleeps else None
        return {"device_id": device_id, "total_records": len(records), "validated_count": validated_count, "rejected_count": rejected_count, "latest_step": latest_step, "latest_heart_rate": latest_hr, "latest_sleep": latest_sleep}

    # Tum olcum kayitlarini JSON dosyasina aktarir.
    def export_to_json(self, file_path: str) -> str:
        return self._repository.save_to_json(file_path)

    # JSON dosyasindaki olcum kayitlarini servise yukler.
    def import_from_json(self, file_path: str) -> int:
        return self._repository.load_from_json(file_path, self.deserialize_measurement)

    # Sozluk verisini type alanina gore uygun olcum alt sinifina donusturur.
    @staticmethod
    def deserialize_measurement(data: dict) -> MeasurementBase:
        if not isinstance(data, dict) or "type" not in data:
            raise InvalidMeasurementValueError("Sozlukte gecerli bir 'type' alani bulunmalidir.")
        type_map = {"StepMeasurement": StepMeasurement, "HeartRateMeasurement": HeartRateMeasurement, "SleepMeasurement": SleepMeasurement}
        target_cls = type_map.get(data["type"])
        if target_cls is None:
            raise InvalidMeasurementValueError(f"Desteklenmeyen olcum turu: {data['type']}")
        try:
            return target_cls.from_dict(data)
        except KeyError as exc:
            raise InvalidMeasurementValueError(f"Eksik olcum alani: {exc}") from exc

    # Servisin destekledigi tum olcum alt siniflarini dondurur.
    @classmethod
    def get_supported_measurement_types(cls) -> tuple:
        return (StepMeasurement, HeartRateMeasurement, SleepMeasurement)