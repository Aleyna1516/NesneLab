from abc import ABC, abstractmethod
from datetime import datetime
from app.module_2.exceptions import InvalidMeasurementValueError, InvalidStatusTransitionError
# Tum olcum turleri icin soyut temel sinif
class MeasurementBase(ABC):
    VALID_STATUSES = ("raw", "validated", "rejected", "archived")
    ALLOWED_TRANSITIONS = {
        "raw": ("validated", "rejected"),
        "validated": ("archived",),
        "rejected": ("archived",),
        "archived": (),
    }
    # Temel olcum ozelliklerini dogrulayarak baslatir.
    def __init__(self, measurement_id: str, device_id: str, value: float, recorded_at, status: str = "raw"):
        self._status = None
        self.measurement_id = measurement_id
        self.device_id = device_id
        self.value = value
        self.recorded_at = recorded_at
        self.status = status

    #Ölçüm kimliğini dondurur
    @property
    def measurement_id(self) -> str:
        return self._measurement_id
    #Ölçüm kimliğini bos olmayan metin olarak atar
    @measurement_id.setter
    def measurement_id(self, new_id: str) -> None:
        if not isinstance(new_id, str) or not new_id.strip():
            raise InvalidMeasurementValueError("measurement_id boş olmayan bir metin olmalıdır.")
        self._measurement_id = new_id.strip()

    #Ölüçüm değerini dondurur
    @property
    def value(self) -> float:
        return self._value
    #Ölçüm değerini sayisal olarak doğrular ve atar
    @value.setter
    def value(self, new_value: float) -> None:
        if isinstance(new_value, bool) or not isinstance(new_value, (int, float)):
            raise InvalidMeasurementValueError("Ölçüm değeri sayisal olmalidir")
        self._value = float(new_value)
    
    # Cihaz kimligini dondurur
    @property
    def device_id(self) -> str:
        return self._device_id
    #Cihaz kimligini bos olmayan metin atar
    @device_id.setter
    def device_id(self, new_id: str) -> None:
        if not isinstance(new_id, str) or not new_id.strip():
            raise InvalidMeasurementValueError("device_id boş olmayan bir metin olmalıdır.")
        self._device_id = new_id.strip()

    #Ölçümün kaydedildiği zamannı döndürür
    @property
    def recorded_at(self) -> datetime:
        return self._recorded_at

    # ÖlÇÜm zamanını datetime nesnesi olarak doğrular ve atar.
    @recorded_at.setter
    def recorded_at(self, new_date) -> None:
        if isinstance(new_date, datetime):
            self._recorded_at = new_date
        elif isinstance(new_date, str):
            try:
                self._recorded_at = datetime.fromisoformat(new_date)
            except ValueError as exc:
                raise InvalidMeasurementValueError("Gecersiz tarih formati.") from exc
        else:
            raise InvalidMeasurementValueError("recorded_at datetime veya ISO metni olmalidir.")

    # Ölçümün mevcut durumunu dondurur.
    @property
    def status(self) -> str:
        return self._status

    # Olcum durumunu gecis kurallarina gore gunceller.
    @status.setter
    def status(self, new_status: str) -> None:
        if new_status not in self.VALID_STATUSES:
            raise InvalidMeasurementValueError(f"Gecersiz durum: {new_status}")
        if self._status is not None and new_status not in self.ALLOWED_TRANSITIONS[self._status]:
            raise InvalidStatusTransitionError(f"{self._status} durumundan {new_status} durumuna gecilemez.")
        self._status = new_status

        # Olcum degerinin ilgili ture gore gecerli olup olmadigini kontrol eder.
    @abstractmethod
    def validate_value(self) -> bool:
        pass

    # Olcum turune ait birimi dondurur.
    @abstractmethod
    def get_unit(self) -> str:
        pass

    # Olcum turune ozel ozet metrik sozlugu uretir.
    @abstractmethod
    def calculate_summary_metric(self) -> dict:
        pass

    # Olcumu dogrulanmis durumuna gecirir.
    def mark_validated(self) -> None:
        self.status = "validated"

    # Olcumu reddedilmis durumuna gecirir.
    def mark_rejected(self) -> None:
        self.status = "rejected"

    # Olcumu arsivlenmis durumuna gecirir.
    def archive(self) -> None:
        self.status = "archived"

    # Olcum bilgilerini sozluk formatinda dondurur.
    def to_dict(self) -> dict:
        return {
            "measurement_id": self.measurement_id,
            "device_id": self.device_id,
            "value": self.value,
            "unit": self.get_unit(),
            "recorded_at": self.recorded_at.isoformat(),
            "status": self.status,
            "type": self.__class__.__name__,
        }

    # Olcum nesnesinin okunabilir metin temsilini dondurur.
    def __str__(self) -> str:
        return (
            f"[{self.__class__.__name__}] ID={self.measurement_id} | "
            f"Cihaz={self.device_id} | Deger={self.value} {self.get_unit()} | "
            f"Durum={self.status}"
        )

    # Verilen durumun gecerli durumlar arasinda olup olmadigini kontrol eder.
    @staticmethod
    def is_valid_status(status: str) -> bool:
        return status in MeasurementBase.VALID_STATUSES

    # Tarih bilgisini datetime nesnesine donusturur.
    @staticmethod
    def parse_timestamp(recorded_at) -> datetime:
        if isinstance(recorded_at, datetime):
            return recorded_at
        if isinstance(recorded_at, str):
            try:
                return datetime.fromisoformat(recorded_at)
            except ValueError as exc:
                raise InvalidMeasurementValueError("Gecersiz tarih formati.") from exc
        raise InvalidMeasurementValueError("recorded_at datetime veya ISO metni olmalidir.")

    # Izin verilen durum gecis kurallarinin kopyasini dondurur.
    @classmethod
    def get_allowed_transitions(cls) -> dict:
        return dict(cls.ALLOWED_TRANSITIONS)

    # Gecerli tum olcum durumlarini dondurur.
    @classmethod
    def get_valid_statuses(cls) -> tuple:
        return cls.VALID_STATUSES