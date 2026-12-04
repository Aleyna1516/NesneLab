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
    
try:
    print(controller.get_alerts_by_status("Seen"))
except ValueError as b:
    print("Hata:",b)

try:
    print(controller.get_alerts_by_status("Waating"))
except ValueError as c:
    print("Hata:" ,c)

try:
    print(controller.get_alerts_by_date(datetime(2026,12,1)))
except ValueError as d:
    print("Hata:", d)

try:
    print(controller.get_alerts_by_date(datetime(2025,1,1)))
except ValueError as e:
    print("Hata:" ,e)

try:
    print(controller.get_alerts_by_date_range((datetime(2026,1,1)),(datetime(2026,12,31))))
except ValueError as f:
    print("Hata:",f)

try:
    print(controller.get_alerts_by_date_range((datetime(2024,1,1)),(datetime(2024,12,31)))) 
except ValueError as g:
    print("Hata:" ,g) 

try:
    print(controller.get_alerts_by_owner_and_status("Ayşe","Resolved"))
except ValueError as h:
    print("Hata:", h)

try:
    print(controller.get_alerts_by_owner_and_status("Ayşe","Seen"))
except ValueError as p:
    print("Hata:", p)

try:
    print(controller.get_alerts_by_priority_and_status("High","Resolved"))
except ValueError as i :
    print("Hata:",i)

try:
    print(controller.get_alerts_by_priority_and_status("Low","Resolwed"))
except ValueError as j:
    print("Hata:",j)

try:
    print(controller.get_alerts_by_owner_and_priority("Yıldız","Low"))
except ValueError as k:
    print("Hata:",k)

try:
    print(controller.get_alerts_by_owner_and_priority("Yıldız","High"))
except ValueError as l:
    print("Hata:" ,l)

try:
    print(controller.get_alerts_by_owner_and_date("Ayşe",(datetime(2026,12,1))))
except ValueError as m:
    print("Hata:" ,m)

try:
    print(controller.get_alerts_by_owner_and_date("Ayşe",(datetime(2026,12,3))))
except ValueError as n:
    print("Hata:",n)

try:
    print(controller.get_alerts_by_owner_and_date_range("Ayşe",(datetime(2026,1,1)),(datetime(2026,12,31))))
except ValueError as o:
    print("Hata:" ,o)

try:
    print(controller.get_alerts_by_owner_and_date_range("Ayşe",(datetime(2025,1,1)),(datetime(2025,12,31))))
except ValueError as d:
    print("Hata:",d)

try:
    print(controller.get_alerts_by_owner_and_priority_and_status("Ayşe","High","Resolved"))
except ValueError as z:
    print("Hata:" ,z)

try:
    print(controller.get_alerts_by_owner_and_priority_and_status("Ayşe","Low","Seen"))
except ValueError as s:
    print("Hata:",s)

try:
    print(controller.get_alerts_by_priority_and_date_range("High",(datetime(2026,1,1)),(datetime(2026,12,31))))
except ValueError as q:
    print("Hata:",q)

try:
    print(controller.get_alerts_by_priority_and_date_range("Medium",(datetime(2026,1,1)),(datetime(2026,12,31))))
except ValueError as t:
    print("Hata:",t)

try:
    print(controller.get_alerts_by_status_and_date_range("Dismissed",(datetime(2023,1,1)),(datetime(2023,12,31))))
except ValueError as r:
    print("Hata:",r)

try:
    print(controller.get_alerts_by_status_and_date_range("Dismissed",(datetime(2025,1,1)),(datetime(2025,12,31))))
except ValueError as e:
    print("Hata:",e)

try:
    print(controller.get_alerts_by_owner_and_status_and_date_range("Yıldız","Dismissed",(datetime(2023,1,1)),(datetime(2023,12,31))))
except ValueError as w:
    print("Hata:" ,w)

try:
    print(controller.get_alerts_by_owner_and_status_and_date_range("Ecrin","Dismissed",(datetime(2023,1,1)),(datetime(2023,12,31))))
except ValueError as u:
    print("Hata:" ,u)