from datetime import datetime, timedelta

from app.module_2.exceptions import (
    DeviceNotPairedError,
    DuplicateMeasurementError,
    InvalidMeasurementValueError,
    InvalidStatusTransitionError,
)
from app.module_2.implementations import (
    HeartRateMeasurement,
    MeasurementService,
    SleepMeasurement,
    StepMeasurement,
)
from app.module_2.repository import MeasurementRepository


# Basliklari ekrana duzenli formatta yazdirir.
def print_section(title: str) -> None:
    print(f"\n{'=' * 55}")
    print(f" {title}")
    print(f"{'=' * 55}")


# Cihaz eslesme kontrolunu simule eden ornek kontrol fonksiyonu.
def sample_device_checker(device_id: str) -> bool:
    paired_devices = {"DEV-001", "DEV-002"}
    return device_id in paired_devices


# Hata yonetimi senaryolarini calistirip yakalanan istisnalari gosterir.
def demonstrate_error_handling(service: MeasurementService, now: datetime) -> None:
    print_section("5. Hata Yonetimi Senaryolari")

    try:
        service.create_step_measurement("ERR-1", "DEV-999", 5000, now)
    except DeviceNotPairedError as exc:
        print(f"[Yakalandi - DeviceNotPairedError] {exc}")

    try:
        service.create_step_measurement("STEP-1", "DEV-001", 4000, now)
    except DuplicateMeasurementError as exc:
        print(f"[Yakalandi - DuplicateMeasurementError] {exc}")

    try:
        service.create_heart_rate_measurement("ERR-2", "DEV-001", "yetmis", now)
    except InvalidMeasurementValueError as exc:
        print(f"[Yakalandi - InvalidMeasurementValueError] {exc}")

    try:
        archived_item = service.get_measurement("STEP-OLD")
        archived_item.mark_validated()
    except InvalidStatusTransitionError as exc:
        print(f"[Yakalandi - InvalidStatusTransitionError] {exc}")


# Modul 2'nin tum ozelliklerini bagimsiz bir senaryoda calistirir.
def run_demo() -> None:
    repository = MeasurementRepository()
    service = MeasurementService(repository=repository, device_checker=sample_device_checker)
    now = datetime(2026, 12, 7, 14, 0, 0)

    print_section("1. Olcum Kayitlari Olusturma")
    m1 = service.create_step_measurement("STEP-1", "DEV-001", 8500, now, step_goal=10000)
    m2 = service.create_step_measurement("STEP-2", "DEV-001", 11200, now - timedelta(days=2), step_goal=10000)
    m3 = service.create_heart_rate_measurement("HR-1", "DEV-001", 78, now, resting_heart_rate=62, user_age=21)
    m4 = service.create_heart_rate_measurement("HR-BAD", "DEV-001", 250, now, resting_heart_rate=62, user_age=21)
    m5 = service.create_sleep_measurement("SLP-1", "DEV-002", 7.5, now, sleep_stage="deep", target_hours=8.0)
    m6 = service.create_step_measurement("STEP-OLD", "DEV-001", 6200, now - timedelta(days=15))

    for item in repository.get_all():
        print(item)

    print_section("2. Cok Bicimlilik Ornegi 1: Toplu Dogrulama (validate_batch)")
    batch_result = service.validate_batch([m1, m2, m3, m4, m5, m6])
    print(f"Dogrulanan kayit sayisi: {len(batch_result['validated'])}")
    print(f"Reddedilen kayit sayisi: {len(batch_result['rejected'])}")
    for rejected in batch_result["rejected"]:
        print(f"  -> Reddedilen: {rejected}")

    print_section("3. Cok Bicimlilik Ornegi 2: Polimorfik Ozetler")
    summaries = service.build_polymorphic_summaries([m1, m3, m5])
    for item in summaries:
        print(f"- {item['measurement_id']} ({item['type']}): {item['summary']}")

    print_section("4. Gunluk Ozet, Haftalik Ortalama ve Arsivleme")
    daily = service.generate_daily_summary(now, device_id="DEV-001")
    print(f"DEV-001 Gunluk Ozeti: {daily}")

    weekly_steps = service.calculate_weekly_average(now, StepMeasurement, device_id="DEV-001")
    print(f"DEV-001 Haftalik Adim Ortalamasi: {weekly_steps}")

    archived_count = service.archive_old_measurements(now - timedelta(days=7))
    print(f"Arsivlenen eski olcum sayisi: {archived_count}")

    demonstrate_error_handling(service, now)
    print("\nModul 2 demo senaryosu basariyla tamamlandi.")


if __name__ == "__main__":
    run_demo()