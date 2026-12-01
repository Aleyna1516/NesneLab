from app.module_2.base import MeasurementBase
from app.module_2.exceptions import InvalidMeasurementValueError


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