from app.module_4.implementations import BatteryAlert, GoalReminderAlert, AbnormalValueAlert
from app.module_4.repository import AlertRepository
from app.module_4.repository import AlertService, AlertController
from datetime import datetime
repository = AlertRepository()
service = AlertService(repository)
controller = AlertController(service)

print("="*60)
print("GİYİLEBİLİR SAĞLIK TAKİP SİSTEMİ".center(60))
print("MODÜL 4 - UYARI YÖNETİMİ".center(60))
print("="*60)

print("\n" + "="*60)
print("1. UYARI OLUŞTURMA".center(60))
print("="*60)

alert1 = BatteryAlert(
    1,
    "Ayşe",
    "Batarya seviyesi kritik.",
    "High",
    datetime(2026,12,1),
    "New",
    "101")
controller.create_alert(alert1)

alert2=GoalReminderAlert(
    2,
    "Ecrin",
    "Hedef Hatırlatması",
    "Medium",
    datetime(2026,1,26),
    "Seen",
    "5")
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
    print("-"*60)

try:
    print(controller.get_alert(9999))
except ValueError as v:
    print("Hata:" , v)

print("\n" + "="*60)
print("2. KULLANICIYA GÖRE LİSTELEME".center(60))
print("="*60)

# Belirli bir kullanıcıya ait uyarıları listeler.
try:
    print(controller.get_user_alerts("Ayşe"))
    print("-"*60)
except ValueError as o:
    print("Hata:" ,o)

try:
    print(controller.get_user_alerts("Mehmet"))
except ValueError as k:
    print("Hata:",k)

print("\n" + "="*60)
print("3. ÖNCELİĞE GÖRE FİLTRELEME".center(60))
print("="*60)

# Belirli öncelik seviyesine sahip uyarıları listeler.
try:
    print(controller.get_priority_alerts("High"))
    print("-"*60)
except ValueError as y:
    print("Hata:",y)

try:
    print(controller.get_priority_alerts("Very High"))
except ValueError as l:
    print("Hata:",l)

print("\n" + "="*60)
print("4. ÖNCELİĞE GÖRE SIRALAMA".center(60))
print("="*60)

# Uyarıları en yüksek öncelikten en düşük önceliğe doğru sıralar.
for alert in controller.get_alerts_sorted_by_priority():
    print(f"{alert.priority} - {alert.owner_name}")
    print("-"*60)

print("\n" + "="*60)
print("5. UYARI SİLME".center(60))
print("="*60)

# Belirtilen ID'ye sahip uyarıyı siler. 
controller.delete_alert(2)
print("2 numaralı uyarı başarıyla silindi.")
print("Silme işleminden sonra kalan uyarılar:")

for alert in controller.get_all_alerts():
    print(alert)
    print("-"*60)

try:
    controller.delete_alert(2)
except ValueError as b:
    print("Hata:" ,b)

try:
    controller.delete_alert(999)
except ValueError as m:
    print("Hata:" , m)

print("\n" + "="*60)
print("6. DURUM YÖNETİMİ".center(60))
print("="*60)

# Uyarıyı görüldü olarak işaretler.
try:
    controller.mark_as_seen(1)
    print("Güncel durum:",controller.get_alert(1).status)
except ValueError as h:
     print("Hata:",h)
# Geçersiz durum girişini kontrol eder.
try:
    print(controller.update_status(1,"Waiting"))
except ValueError as a:
    print("Hata:" ,a)

# Uyarıyı kapatır.
controller.dismiss_alert(1)
print("Güncel durum:",controller.get_alert(1).status)

# Kapatılmış uyarının tekrar açılmasını kontrol eder.
try:
    controller.update_status(3,"New")
except ValueError as e:
    print("Hata:",e)

print("\n" + "="*60)
print("7. OTOMATİK UYARI OLUŞTURMA".center(60))
print("="*60)

# Düşük pil seviyesine göre otomatik batarya uyarısı oluşturur.
try:
    print(controller.create_battery_alert(4,"Ayşe",datetime.now(),"101",8))
except ValueError as g:
    print("Hata:",g)

# Tamamlanamayan hedef için otomatik uyarı oluşturur.
try:
    print(controller.create_goal_alert(5,"Yıldız",datetime.now(),"H001","Missed"))
except ValueError as p:
    print("Hata:",p)

# Olağan dışı ölçüm için otomatik uyarı oluşturur.
try:
    print(controller.create_abnormal_alert(6,"Yıldız",datetime.now(),"Nabız",185,True))
except ValueError as c:
    print("Hata:",c)

# Pil seviyesi yeterliyse uyarı oluşturulmadığını gösterir.
try:
    alert=controller.create_battery_alert(7,"Ayşe",datetime.now(),"101",80)
    if alert is None:
        print("pil seviyesi yeterli,uyarı oluşturulmadı.")
except ValueError as q:
    print("Hata:",q)

print("\n" + "="*60)
print("8. TEKRAR EDEN UYARILARI BİRLEŞTİRME".center(60))
print("="*60)

# Tekrar eden aktif uyarıların yeniden kaydedilmesini engeller.
try:
    alert=controller.create_battery_alert(7,"Ayşe",datetime.now(),"101",8)
    if alert.alert_id==4:
        print("Tekrar eden uyarı mevcut uyarıyla birleştirildi.")
        print(alert)
except ValueError as i:
    print("Hata:",i)

print("\n" + "="*60)
print("9. UYARI ÇÖZÜMLEME".center(60))
print("="*60)

# Uyarının çözüldü durumuna geçirilmesini gösterir.
try:
    controller.update_status(6,"Resolved") 
    print("Güncel durum:",controller.get_alert(6).status)
except ValueError as w:
    print("Hata:",w)

print("\n" + "="*60)
print("10. GÜNCEL ÖNCELİK SIRALAMASI".center(60))
print("="*60)

# Tüm uyarıları öncelik seviyelerine göre sıralar.
for alert in controller.get_alerts_sorted_by_priority():
    print(f"Uyarının ıd'si:{alert.alert_id} | Uyarının önceliği: {alert.priority} | Kullanıcı adı:{alert.owner_name}")

print("\n" + "="*60)
print("11. ÇOK BİÇİMLİLİK - UYARI TÜRÜ ÖZETİ".center(60))
print("="*60)

# Uyarı türlerine göre toplam kayıt sayılarını gösterir.
summary=controller.get_alert_type_summary()
for alert,count in summary.items():
    print(f"{alert}:{count}")

print("\n" + "="*60)
print("12. ÇOK BİÇİMLİLİK - UYARI AYRINTILARI".center(60))
print("="*60)

# Farklı uyarı türlerinin kendilerine özgü ayrıntılarını gösterir.
report=controller.get_alert_details_report()
for alert in report:
    print(f"{alert["alert_id"]} | {alert["alert_type"]} | {alert["details"]}")

print("\n" + "="*60)
print("13. KULLANICIYA ÖZEL UYARI İSTATİSTİKLERİ".center(60))
print("="*60)

# Kullanıcıya ait uyarıların durum bazlı istatistiklerini gösterir.
statistics=controller.get_user_alert_statistics("Ayşe")
for key,value in statistics.items():
    print(f"{key}:{value}")

print("\n" + "="*60)
print("14. TOPLU UYARI YÖNETİMİ".center(60))
print("="*60)

# Kullanıcının yeni uyarılarını toplu olarak görüldü yapar.
seen_count=controller.mark_all_as_seen("Ayşe")
print(f"Görüldü olarak işaretlenen uyarı sayısı: {seen_count}")

# Kullanıcının aktif uyarılarını toplu olarak kapatır.
dismissed_count=controller.dismiss_all_alerts("Ayşe")
print(f"Kapatılan uyarı sayısı: {dismissed_count}")

for alert in controller.get_user_alerts("Ayşe"):
    print(f"Uyarı ID: {alert.alert_id} | Durum: {alert.status}")
