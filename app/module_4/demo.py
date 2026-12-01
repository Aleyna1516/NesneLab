from app.module_4.implementations import BatteryAlert, GoalReminderAlert, AbnormalValueAlert
from app.module_4.repository import AlertRepository
from app.module_4.service import AlertService
from app.module_4.controller import AlertController

repository = AlertRepository()
service = AlertService(repository)
controller = AlertController(service)

alert = BatteryAlert(
    1,
    "Ayşe",
    "Batarya seviyesi kritik.",
    "Yüksek",
    "2026-12-01",
    "Aktif",
    101)
controller.create_alert(alert)
print(controller.get_alert(1))

alert2=GoalReminderAlert(
    2,
    "Ecrin",
    "Hedef Hatırlatması",
    "Orta",
    "2026-01-26"
    "Aktif",
    5)
controller.create_alert(alert2)
print(controller.get_alert(2))

alert3=AbnormalValueAlert(
    3,
    "Yıldız",
    "Anormal Değerler",
    "Düşük",
    "2030-09-21",
    "Aktif",
    "Sıcaklık",
    39.5)
controller.create_alert(alert3)
print(controller.get_alert(3))
print(controller.get_all_alerts())
print(controller.get_user_alert("Ayşe"))
print(controller.get_priority_alerts("Yüksek"))
try:
    print(controller.get_alert(9999))
except ValueError as v:
    print("Hata:" , v)
try:
    print(controller.get_user_alerts("Mehmet"))
except ValueError as k:
    print("Hata:",k)
try:
    print(controller.get_priority_alerts("Çok Yüksek"))
except ValueError as l:
    print("Hata:",l)

controller.delete_alert(2)
print(controller.get_all_alerts())
try:
    controller.delete_alert(999)
except ValueError as m:
    print("Hata:" , m)
