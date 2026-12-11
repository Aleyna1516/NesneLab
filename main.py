from datetime import date, datetime, time, timedelta

# MODÜL 1 - Cihaz Yönetimi
from app.module_1.repository import DeviceRepository
from app.module_1.implementations import DeviceService, FitnessBand, SmartWatch

# MODÜL 2 - Ölçüm Yönetimi
from app.module_2.repository import MeasurementRepository
from app.module_2.implementations import (
    MeasurementService,
    StepMeasurement,
    HeartRateMeasurement,
    SleepMeasurement,
)

# MODUL 3 - Hedef Yonetimi
from app.module_3.repository import GoalRepository
from app.module_3.implementations import GoalService

# MODÜL 4 - Uyarı Yönetimi
from app.module_4.repository import AlertRepository, AlertService, AlertController

def main():
    print("\n========== GİYİLEBİLİR SAĞLIK TAKİP SİSTEMİ ==========\n")

    owner_name = "Demo Kullanici"
    today = date.today()
    now = datetime.now()

    # 1. MODÜL: CİHAZ OLUŞTURMA VE KULLANICIYLA EŞLEŞTİRME
    print("1. CİHAZ YÖNETİMİ")
    device_repository = DeviceRepository()
    device_service = DeviceService(device_repository)
    band = FitnessBand("DEV-001", owner_name, "Fitness Band Pro", 15, "offline", True)
    watch = SmartWatch("DEV-002", owner_name, "Smart Watch", 75, "offline", "AMOLED")
    device_service.pair_device(band)
    device_service.pair_device(watch)
    print("Fitness Band ve Smart Watch kullanıcıyla eşleştirildi.")
    print("Fitness Band durumu:", band.status)
    print("Smart Watch durumu:", watch.status)

    # 2. MODÜL: EŞLEŞMİŞ CİHAZDAN ÖLÇÜM KABUL ETME
    print("\n2. ÖLÇÜM YÖNETİMİ")
    measurement_repository = MeasurementRepository()
    measurement_service = MeasurementService(
        repository=measurement_repository,
        device_checker=device_service.is_device_paired,
    )
    step_measurement = measurement_service.create_step_measurement("STEP-001", "DEV-001", 8500, now, step_goal=10000)
    heart_measurement = measurement_service.create_heart_rate_measurement("HR-001", "DEV-001", 185, now, resting_heart_rate=65, user_age=25)
    sleep_measurement = measurement_service.create_sleep_measurement("SLEEP-001", "DEV-001", 7.5, now, sleep_stage="deep", target_hours=8)

    measurement_service.validate_measurement("STEP-001")
    measurement_service.validate_measurement("HR-001")
    measurement_service.validate_measurement("SLEEP-001")

    print("Adım, nabız ve uyku ölçümleri alındı.")
    print("Ölçümlerin doğrulama işlemi tamamlandı.")

    # 3. MODUL: HEDEF YONETIMI

    print("\n3. HEDEF YONETIMI")
    goal_repository = GoalRepository()
    goal_service = GoalService(goal_repository)
    # Adim hedefi olusturma
    step_goal = goal_service.create_goal(
        "step",
        "GOAL-001",
        owner_name,
        10000,
        today,
        step_length=0.75)

    # Uyku hedefi olusturma
    sleep_goal = goal_service.create_goal(
        "sleep",
        "GOAL-002",
        owner_name,
        8.0,
        today,
        bedtime=time(23, 0))
    # Olcumlerle hedef ilerlemesini guncelleme
    goal_service.update_daily_steps(
        "GOAL-001",
        [step_measurement],
        band)
    goal_service.update_sleep_duration(
        "GOAL-002",
        [sleep_measurement],
        band )
    print("Adim hedefi:", owner_name)
    print("Tamamlanma yuzdesi:", step_goal.completion_percentage())

    print("\nUyku hedefi:", owner_name)
    print("Tamamlanma yuzdesi:", sleep_goal.completion_percentage())

    # Suresi gecmis hedef olusturma
    expired_goal = goal_service.create_goal(
        "step",
        "GOAL-003",
        owner_name,
        10000,
        today - timedelta(days=2),
        step_length=0.75)
    # Suresi gecen hedefleri isaretleme
    goal_service.mark_expired_goals(today)
    print(
        "\nKacirilan hedef sayisi:",
        goal_service.get_goal_statistics(owner_name)["status_counts"]["missed"])

    # 4. MODÜL: UYARI YÖNETİMİ
    print("\n4. UYARI YÖNETİMİ")
    alert_repository = AlertRepository()
    alert_service = AlertService(alert_repository)
    alert_controller = AlertController(alert_service)

    # Düşük pil uyarısı
    device_alert = alert_controller.create_alert_from_device(
        1, band, now
    )

    # Olağandışı nabız uyarısı
    heart_alert = alert_controller.create_alert_from_measurement(
        2, heart_measurement, band, now
    )

    # Kaçırılan hedef uyarısı
    goal_alert = alert_controller.create_alert_from_goal(
        3, expired_goal, now
    )

    print("Düşük pil uyarısı:", device_alert is not None)
    print("Olağandışı nabız uyarısı:", heart_alert is not None)
    print("Kaçırılan hedef uyarısı:", goal_alert is not None)

    print("\nUyarı özeti:")
    print(alert_controller.get_alert_type_summary())

    print("\n========== TÜM MODÜLLER ÇALIŞTI ==========")


if __name__ == "__main__":
    main()