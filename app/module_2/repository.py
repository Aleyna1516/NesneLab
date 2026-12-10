import json
from pathlib import Path
from typing import Callable, Dict, List, Optional, Type

from app.module_2.base import MeasurementBase
from app.module_2.exceptions import DuplicateMeasurementError, InvalidMeasurementValueError, MeasurementNotFoundError


# Olcum nesnelerini bellek ici sozlukte yoneten repository sinifi.
class MeasurementRepository:
    # Bos olcum deposunu baslatir.
    def __init__(self) -> None:
        self._storage: Dict[str, MeasurementBase] = {}

    # Depoya yeni bir olcum kaydi ekler.
    def add(self, measurement: MeasurementBase) -> MeasurementBase:
        if not isinstance(measurement, MeasurementBase):
            raise InvalidMeasurementValueError("Sadece MeasurementBase turleri eklenebilir.")
        if measurement.measurement_id in self._storage:
            raise DuplicateMeasurementError(f"Bu ID zaten kayitli: {measurement.measurement_id}")
        self._storage[measurement.measurement_id] = measurement
        return measurement

    # Verilen ID'ye sahip olcumu depodan siler ve dondurur.
    def delete(self, measurement_id: str) -> MeasurementBase:
        if measurement_id not in self._storage:
            raise MeasurementNotFoundError(f"Silinecek olcum bulunamadi: {measurement_id}")
        return self._storage.pop(measurement_id)

    # Mevcut bir olcum kaydini gunceller.
    def update(self, measurement: MeasurementBase) -> MeasurementBase:
        if not isinstance(measurement, MeasurementBase):
            raise InvalidMeasurementValueError("Sadece MeasurementBase turleri guncellenebilir.")
        if measurement.measurement_id not in self._storage:
            raise MeasurementNotFoundError(f"Guncellenecek olcum bulunamadi: {measurement.measurement_id}")
        self._storage[measurement.measurement_id] = measurement
        return measurement

    # Verilen ID'ye sahip olcumu getirir, yoksa hata firlatir.
    def get_by_id(self, measurement_id: str) -> MeasurementBase:
        if measurement_id not in self._storage:
            raise MeasurementNotFoundError(f"Olcum bulunamadi: {measurement_id}")
        return self._storage[measurement_id]

    # Verilen ID'ye sahip olcumu getirir, yoksa None dondurur.
    def find_by_id(self, measurement_id: str) -> Optional[MeasurementBase]:
        return self._storage.get(measurement_id)

    # Depodaki tum olcumleri zamana gore sirali liste olarak dondurur.
    def get_all(self) -> List[MeasurementBase]:
        return sorted(self._storage.values(), key=lambda m: m.recorded_at)

    # Belirli bir cihaza ait tum olcumleri listeler.
    def filter_by_device(self, device_id: str) -> List[MeasurementBase]:
        if not isinstance(device_id, str) or not device_id.strip():
            raise InvalidMeasurementValueError("device_id bos olmayan bir metin olmalidir.")
        target = device_id.strip()
        return [m for m in self.get_all() if m.device_id == target]

    # Verilen baslangic ve bitis tarihleri arasindaki olcumleri listeler.
    def filter_by_date_range(self, start_date, end_date) -> List[MeasurementBase]:
        start_dt = MeasurementBase.parse_timestamp(start_date)
        end_dt = MeasurementBase.parse_timestamp(end_date)
        if start_dt > end_dt:
            raise InvalidMeasurementValueError("Baslangic tarihi bitis tarihinden buyuk olamaz.")
        return [m for m in self.get_all() if start_dt <= m.recorded_at <= end_dt]

    # Belirli bir duruma sahip olcumleri listeler.
    def filter_by_status(self, status: str) -> List[MeasurementBase]:
        if not MeasurementBase.is_valid_status(status):
            raise InvalidMeasurementValueError(f"Gecersiz durum filtresi: {status}")
        return [m for m in self.get_all() if m.status == status]

    # Belirli bir olcum alt sinifina ait kayitlari listeler.
    def filter_by_type(self, measurement_cls: Type[MeasurementBase]) -> List[MeasurementBase]:
        if not isinstance(measurement_cls, type) or not issubclass(measurement_cls, MeasurementBase):
            raise InvalidMeasurementValueError("Gecerli bir MeasurementBase alt sinifi verilmelidir.")
        return [m for m in self.get_all() if isinstance(m, measurement_cls)]

    # Belirli bir cihazin en son kaydedilen olcumunu dondurur.
    def get_latest_by_device(self, device_id: str) -> Optional[MeasurementBase]:
        device_records = self.filter_by_device(device_id)
        if not device_records:
            return None
        return device_records[-1]

    # Depodaki toplam olcum sayisini dondurur.
    def count(self) -> int:
        return len(self._storage)

    # Verilen ID'nin depoda bulunup bulunmadigini kontrol eder.
    def exists(self, measurement_id: str) -> bool:
        return measurement_id in self._storage

    # Depodaki tum kayitlari temizler.
    def clear(self) -> None:
        self._storage.clear()

    # Depodaki tum olcumleri sozluk listesi olarak disa aktarir.
    def export_all_as_dicts(self) -> List[dict]:
        return [m.to_dict() for m in self.get_all()]

    # Belirli bir cihaz ve duruma gore olcumleri filtreler.
    def filter_by_device_and_status(self, device_id: str, status: str) -> List[MeasurementBase]:
        if not MeasurementBase.is_valid_status(status):
            raise InvalidMeasurementValueError(f"Gecersiz durum filtresi: {status}")
        return [m for m in self.filter_by_device(device_id) if m.status == status]

    # Degeri verilen alt ve ust sinirlar arasinda olan olcumleri listeler.
    def filter_by_value_range(self, min_value: float, max_value: float) -> List[MeasurementBase]:
        if isinstance(min_value, bool) or isinstance(max_value, bool):
            raise InvalidMeasurementValueError("Sinir degerleri sayisal olmalidir.")
        if not isinstance(min_value, (int, float)) or not isinstance(max_value, (int, float)):
            raise InvalidMeasurementValueError("Sinir degerleri sayisal olmalidir.")
        if min_value > max_value:
            raise InvalidMeasurementValueError("Alt sinir ust sinirdan buyuk olamaz.")
        return [m for m in self.get_all() if min_value <= m.value <= max_value]

    # Belirli bir cihazin en eski olcum kaydini dondurur.
    def get_oldest_by_device(self, device_id: str) -> Optional[MeasurementBase]:
        device_records = self.filter_by_device(device_id)
        if not device_records:
            return None
        return device_records[0]

    # Her durumdaki olcum sayisini sozluk olarak dondurur.
    def count_by_status(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for measurement in self._storage.values():
            counts[measurement.status] = counts.get(measurement.status, 0) + 1
        return counts

    # Her cihaza ait olcum sayisini sozluk olarak dondurur.
    def count_by_device(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for measurement in self._storage.values():
            counts[measurement.device_id] = counts.get(measurement.device_id, 0) + 1
        return counts

    # Depoda kaydi bulunan tum benzersiz cihaz kimliklerini sirali listeler.
    def get_device_ids(self) -> List[str]:
        return sorted({m.device_id for m in self._storage.values()})

    # Belirli bir cihaza ait tum olcumleri siler ve silinen sayiyi dondurur.
    def delete_by_device(self, device_id: str) -> int:
        targets = self.filter_by_device(device_id)
        for measurement in targets:
            self._storage.pop(measurement.measurement_id, None)
        return len(targets)

    # Depodaki tum olcumleri JSON dosyasina kaydeder.
    def save_to_json(self, file_path: str) -> str:
        if not isinstance(file_path, str) or not file_path.strip():
            raise InvalidMeasurementValueError("Gecerli bir dosya yolu verilmelidir.")
        target_path = Path(file_path)
        payload = json.dumps(self.export_all_as_dicts(), ensure_ascii=False, indent=2)
        target_path.write_text(payload, encoding="utf-8")
        return str(target_path)

    # JSON dosyasindan olcumleri okuyup verilen donusturucu ile depoya yukler.
    def load_from_json(self, file_path: str, builder: Callable[[dict], MeasurementBase]) -> int:
        if not isinstance(file_path, str) or not file_path.strip():
            raise InvalidMeasurementValueError("Gecerli bir dosya yolu verilmelidir.")
        target_path = Path(file_path)
        if not target_path.exists():
            raise MeasurementNotFoundError(f"JSON dosyasi bulunamadi: {file_path}")
        try:
            raw_items = json.loads(target_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise InvalidMeasurementValueError("Gecersiz JSON dosya icerigi.") from exc
        if not isinstance(raw_items, list):
            raise InvalidMeasurementValueError("JSON icerigi olcum listesi olmalidir.")
        loaded_count = 0
        for item in raw_items:
            measurement = builder(item)
            self.add(measurement)
            loaded_count += 1
        return loaded_count