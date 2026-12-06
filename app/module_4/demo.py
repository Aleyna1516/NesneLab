from app.module_4.implementations import BatteryAlert, GoalReminderAlert, AbnormalValueAlert
from app.module_4.repository import AlertRepository
from app.module_4.repository import AlertService, AlertController
from datetime import datetime
repository = AlertRepository()
service = AlertService(repository)
controller = AlertController(service)

alert1 = BatteryAlert(
    1,
    "Ayşe",
    "Batarya seviyesi kritik.",
    "High",
    datetime(2026,12,1),
    "New",
    101)
controller.create_alert(alert1)

alert2=GoalReminderAlert(
    2,
    "Ecrin",
    "Hedef Hatırlatması",
    "Medium",
    datetime(2026,1,26),
    "Seen",
    5)
controller.create_alert(alert2)

alert3=AbnormalValueAlert(
    3,
    "Yıldız",
    "Anormal Değerler",
    "Low",
    datetime(2023,6,14),
    "Dismissed",
    "Sıcaklık",
    39.5)
controller.create_alert(alert3)

for alert in controller.get_all_alerts():
    print(alert)

try:
    print(controller.get_alert(9999))
except ValueError as v:
    print("Hata:" , v)

try:
    print(controller.get_user_alerts("Ayşe"))
except ValueError as o:
    print("Hata:" ,o)

try:
    print(controller.get_user_alerts("Mehmet"))
except ValueError as k:
    print("Hata:",k)

try:
    print(controller.get_priority_alerts("High"))
except ValueError as y:
    print("Hata:",y)

try:
    print(controller.get_priority_alerts("Very High"))
except ValueError as l:
    print("Hata:",l)
print("Önceliğe göre sıralama:")
for alert in controller.get_alerts_sorted_by_priority():
    print(f"{alert.priority} - {alert.owner_name}")
controller.delete_alert(2)

for alert in controller.get_all_alerts():
    print(alert)

try:
    controller.delete_alert(2)
except ValueError as b:
    print("Hata:" ,b)

try:
    controller.delete_alert(999)
except ValueError as m:
    print("Hata:" , m)

try:
    controller.update_status(1,"Resolved")
except ValueError as h:
     print("Hata:",h)

try:
    print(controller.update_status(1,"Waiting"))
except ValueError as a:
    print("Hata:" ,a)

print("\n~~~~~~~~~~DURUM YÖNETİMİ~~~~~~~~~~")
controller.update_status(1,"Seen")
print("Güncel durum:",controller.get_alert(1).status)
controller.update_status(1,"Dismissed")
print("Güncel durum:",controller.get_alert(1).status)

try:
    controller.update_status(3,"New")
except ValueError as e:
    print("Hata:",e)
    