from app.module_4.base import AlertBase
from app.module_4.implementations import BatteryAlert, GoalReminderAlert, AbnormalValueAlert
from app.module_1.base import WearableDeviceBase
from app.module_2.implementations import HeartRateMeasurement
from app.module_3.base import GoalBase
# Uyarıların depolanmasını ve yönetilmesini sağlar.
class AlertRepository:
    # Uyarıların saklanacağı boş listeyi oluşturur.
    def __init__(self):
        self.alerts = []
    # Uyarı kimliğinin benzersizliğini kontrol ederek uyarıyı kaydeder.
    def add_alert(self,alert):
        for i in self.alerts:
            if i.alert_id==alert.alert_id:
                raise ValueError("Bu ıd ile kayıtlı bir uyarız zaten mevcut")
        self.alerts.append(alert)
    # Belirtilen kimliğe sahip uyarıyı siler.
    def delete_alert(self,alert_id):
        for alert in self.alerts:
            if alert.alert_id==alert_id:
                self.alerts.remove(alert)
                break
        else:
            raise ValueError("Silinecek veri bulunamadı.")
    # Kimlik numarasına göre uyarıyı getirir.
    def get_by_id(self,alert_id):
        for alert in self.alerts:
            if alert.alert_id==alert_id:
                return alert
        else:
            raise ValueError("Id ile eşleşen uyarı bulunmadı.")
    # Kullanıcı adına göre uyarıları listeler.
    def get_by_user(self,name):
        user_alerts=[]
        for alert in self.alerts:
            if alert.owner_name==name:
                user_alerts.append(alert)
        if not user_alerts:
            raise ValueError("Verilen isimle eşleşen uyarı bulunamadı.")
        return user_alerts
    # Öncelik seviyesine göre uyarıları filtreler.
    def get_by_priority(self,priority):
        priority=AlertBase.is_valid_priority(priority)
        priority_alerts=[]
        for alert in self.alerts:
            if alert.priority==priority:
                priority_alerts.append(alert)
        if not priority_alerts:
            raise ValueError("Belirli öncelik seviyesine sahip uyarı yok")
        return priority_alerts
    # Kayıtlı tüm uyarıların liste kopyasını döndürür.
    def get_all_alerts(self):
        if not self.alerts:
            raise ValueError("Sistemde kayıtlı uyarı bulunamadı")
        return self.alerts.copy()
    # Belirtilen uyarının durumunu günceller.
    def update_status(self,alert_id,new_status):
        alert=self.get_by_id(alert_id)
        alert.status=new_status

# Uyarı yönetimine ilişkin iş kurallarını uygular.   
class AlertService:
    # Uyarı deposu ile servis arasındaki bağlantıyı kurar.
    def __init__(self,repository):
        self.repository=repository
    # Uyarı oluşturur ve tekrar eden aktif uyarıları birleştirir.
    def create_alert(self,alert):
        try:
            self.get_alert(alert.alert_id)
        except ValueError:
            pass
        else: 
            raise ValueError("Bu id ile bir uyarı zaten mevcut.")
        try:
            user_alerts=self.repository.get_by_user(alert.owner_name)
        except ValueError :
            self.repository.add_alert(alert)
            return alert 
        for existing_alert in user_alerts:
            if (existing_alert.get_alert_type()==alert.get_alert_type()
                and existing_alert.message==alert.message
                and existing_alert.get_alert_details()==alert.get_alert_details()
                and existing_alert.priority==alert.priority
                and existing_alert.status in ("New","Seen")):
                return existing_alert
        self.repository.add_alert(alert)
        return alert
    # Uyarının depodan silinmesini sağlar.
    def delete_alert(self,alert_id):
        self.repository.delete_alert(alert_id)
    # Belirtilen kimliğe sahip uyarıyı depodan getirir.
    def get_alert(self,alert_id):
        return self.repository.get_by_id(alert_id)
    # Kullanıcıya ait uyarıları depodan getirir.
    def get_user_alerts(self,name):
        return self.repository.get_by_user(name)
    # Belirtilen öncelik seviyesindeki uyarıları getirir.
    def get_priority_alerts(self,priority):
        return self.repository.get_by_priority(priority)
    # Uyarıları en yüksek öncelikten en düşük önceliğe doğru sıralar.
    def get_alerts_sorted_by_priority(self):
        alerts=self.repository.get_all_alerts()
        priority_order={
            "Critical":4,
            "High":3, 
            "Medium":2, 
            "Low":1}
        sorted_alerts=sorted(alerts,key=lambda alert: priority_order[alert.priority], reverse=True)
        return sorted_alerts
    # Depoda kayıtlı tüm uyarıları getirir.
    def get_all_alerts(self):
        return self.repository.get_all_alerts()
    # İş kurallarına uygun olarak uyarı durumunu günceller.
    def update_status(self,alert_id,new_status):
        alert=self.get_alert(alert_id)
        new_status=alert.is_valid_status(new_status)
        if alert.status=="Dismissed" and new_status!="Dismissed":
            raise ValueError("Kapatılmış uyarı tekrar açılmaz.")
        self.repository.update_status(alert_id,new_status)
    # Yeni uyarıyı görüldü olarak işaretler.
    def mark_as_seen(self,alert_id):
        if self.get_alert(alert_id).status!="New":
            raise ValueError("Sadece yeni durumundaki uyarılar görüldü olarak işaretlenebilir")
        self.update_status(alert_id,"Seen")
        return self.get_alert(alert_id)
    # Kapatılabilir durumdaki uyarıyı kapatır.
    def dismiss_alert(self,alert_id):
        if self.get_alert(alert_id).status=="Dismissed" or self.get_alert(alert_id).status=="Resolved":
            raise ValueError("Kapatılmış veya çzöülmüş uyarı tekrar kapatılmaz.")
        self.update_status(alert_id,"Dismissed")
        return self.get_alert(alert_id)
    # Pil seviyesine göre otomatik uyarı oluşturur ve depoya kaydeder.
    def create_battery_alert(self,alert_id,owner_name,created_at,device_id,battery_level):
        alert=BatteryAlert.create_low_battery_alert(alert_id,owner_name,created_at,device_id,battery_level)
        if alert is None:
            return None
        return self.create_alert(alert)
    # Tamamlanamayan hedef için otomatik uyarı oluşturur ve depoya kaydeder.
    def create_goal_alert(self,alert_id,owner_name,created_at,goal_id,goal_status):
        alert=GoalReminderAlert.create_missed_goal_alert(alert_id,owner_name,created_at,goal_id,goal_status)
        if alert is None:
            return None
        return self.create_alert(alert)
    # Olağan dışı ölçüm için otomatik uyarı oluşturur ve depoya kaydeder.
    def create_abnormal_alert(self,alert_id,owner_name,created_at,measurement_type,measured_value,is_abnormal):
        if not isinstance(is_abnormal,bool):
            raise ValueError("Ölçümün olağan dışı olma durumu boolean olmalıdır.")
        if is_abnormal==False:
            return None
        priority="High"
        message=f"{measurement_type} ölçümünde olağandışı değer tespit edildi: {measured_value}"
        alert=AbnormalValueAlert(alert_id,owner_name,message,priority,created_at,"New",measurement_type,measured_value)
        return self.create_alert(alert)
    # Cihaz bilgilerini kullanarak otomatik batarya uyarısı oluşturur.
    def create_alert_from_device(self,alert_id,device,created_at):
        if not isinstance(device,WearableDeviceBase):
            raise ValueError("Geçerli bir cihaz nesnesi verilmelidir.")
        if device.is_retired():#cihazın kullanımdan kaldırılıp kaldırılmadığını kontrol eder.
            return None
        if not device.is_low_battery():
            return None
        return self.create_battery_alert(alert_id,device.owner_name,created_at,device.device_id,device.battery_level)
    # Ölçüm ve cihaz bilgilerini kullanarak anormal değer uyarısı oluşturur.
    def create_alert_from_measurement(self,alert_id,measurement,device,created_at):
        if not isinstance(measurement,HeartRateMeasurement):
            raise ValueError("Geçerli bir nabız ölçümü verilmelidir.")
        if not isinstance(device,WearableDeviceBase):
            raise ValueError("Geçerli bir cihaz nesnesi verilmelidir.")
        if measurement.device_id!=device.device_id:
            raise ValueError("Ölçüm belirtilen cihaza ait değil.")
        if measurement.status!="validated":
            return None
        if device.is_retired():
            return None
        return self.create_abnormal_alert(alert_id,device.owner_name,created_at,"Nabız",measurement.value,measurement.is_abnormal())
    # Hedef bilgilerini kullanarak kaçırılan hedef için otomatik uyarı oluşturur.
    def create_alert_from_goal(self,alert_id,goal,created_at):
        if not isinstance(goal,GoalBase):
            raise ValueError("Geçerli bir hedef nesnesi verilmelidir.")
        if goal.status!="missed":
            return None
        return self.create_goal_alert(alert_id,goal.owner_name,created_at,goal.goal_id,goal.status)
    # Farklı uyarı türlerini ortak metot üzerinden sayarak özetler.
    def get_alert_type_summary(self):
        try:
            alerts=self.get_all_alerts()
        except ValueError:
            return {}
        summary={}
        for alert in alerts:
            alert_type=alert.get_alert_type()
            if alert_type in summary:
                summary[alert_type]+=1
            else:
                summary[alert_type]=1
        return summary
    # Farklı uyarı türlerinin kendilerine özgü ayrıntılarını raporlar.
    def get_alert_details_report(self):
        try:
            alerts=self.get_all_alerts()
        except ValueError:
            return []
        report=[]
        for alert in alerts:
            details=alert.get_alert_details()
            report.append({"alert_id":alert.alert_id,"owner_name":alert.owner_name,"alert_type":alert.get_alert_type(),"details":details,"priority":alert.priority,"status":alert.status})
        return report
    # Kullanıcının uyarılarını durumlarına göre sayarak istatistik oluşturur.
    def get_user_alert_statistics(self,name):
        alerts=self.get_user_alerts(name)
        statistics={"Total":len(alerts),"New":0,"Seen":0,"Dismissed":0,"Resolved":0}
        for alert in alerts:
            statistics[alert.status]+=1
        return statistics
    # Kullanıcının tüm yeni uyarılarını görüldü olarak işaretler.
    def mark_all_as_seen(self,name):
        alerts=self.get_user_alerts(name)
        count=0
        for alert in alerts:
            if alert.status=="New":
                self.mark_as_seen(alert.alert_id)
                count+=1
        return count
    # Kullanıcının aktif uyarılarını toplu olarak kapatır.
    def dismiss_all_alerts(self,name):
        alerts=self.get_user_alerts(name)
        count=0
        for alert in alerts:
            if alert.status in ("New","Seen"):
                self.dismiss_alert(alert.alert_id)
                count+=1
        return count

 # Uyarı yönetimi isteklerini servis katmanına iletir.    
class AlertController:
    # Controller ile servis arasındaki bağlantıyı kurar.
    def __init__(self,service):
        self.service=service
    # Uyarı oluşturma isteğini servise iletir.
    def create_alert(self,alert):
        return self.service.create_alert(alert)  
    # Uyarı silme isteğini servise iletir. 
    def delete_alert(self,alert_id):
        self.service.delete_alert(alert_id)
    # Kimliğe göre uyarı getirme isteğini servise iletir.
    def get_alert(self,alert_id):
        return self.service.get_alert(alert_id)
    # Kullanıcıya ait uyarıları servisten getirir.
    def get_user_alerts(self,name):
        return self.service.get_user_alerts(name)
    # Öncelik seviyesine göre filtrelenen uyarıları servisten getirir.
    def get_priority_alerts(self,priority):
        return self.service.get_priority_alerts(priority)
    # Öncelik seviyesine göre sıralanmış uyarıları servisten getirir.
    def get_alerts_sorted_by_priority(self):
        return self.service.get_alerts_sorted_by_priority()
    # Kayıtlı tüm uyarıları servisten getirir.
    def get_all_alerts(self):
        return self.service.get_all_alerts() 
    # Uyarı durumunu güncelleme isteğini servise iletir.
    def update_status(self,alert_id,new_status):
        self.service.update_status(alert_id,new_status)
    # Uyarıyı görüldü olarak işaretleme işlemini servise iletir.
    def mark_as_seen(self,alert_id):
        return self.service.mark_as_seen(alert_id)
    # Uyarıyı kapatma işlemini servise iletir.
    def dismiss_alert(self,alert_id):
        return self.service.dismiss_alert(alert_id)
    # Otomatik pil uyarısı oluşturma işlemini servise iletir.
    def create_battery_alert(self,alert_id,owner_name,created_at,device_id,battery_level):
        return self.service.create_battery_alert(alert_id,owner_name,created_at,device_id,battery_level)
    # Otomatik hedef uyarısı oluşturma işlemini servise iletir.
    def create_goal_alert(self,alert_id,owner_name,created_at,goal_id,goal_status):
        return self.service.create_goal_alert(alert_id,owner_name,created_at,goal_id,goal_status)
    # Otomatik anormal değer uyarısı oluşturma işlemini servise iletir.
    def create_abnormal_alert(self,alert_id,owner_name,created_at,measurement_type,measured_value,is_abnormal):
        return self.service.create_abnormal_alert(alert_id,owner_name,created_at,measurement_type,measured_value,is_abnormal)
    # Cihaz üzerinden batarya uyarısı oluşturma isteğini servise iletir.
    def create_alert_from_device(self,alert_id,device,created_at):
        return self.service.create_alert_from_device(alert_id,device,created_at)
    # Ölçüm üzerinden uyarı oluşturma isteğini servise iletir.
    def create_alert_from_measurement(self,alert_id,measurement,device,created_at):
        return self.service.create_alert_from_measurement(alert_id,measurement,device,created_at)
    # Hedef üzerinden uyarı oluşturma isteğini servise iletir.
    def create_alert_from_goal(self,alert_id,goal,created_at):
        return self.service.create_alert_from_goal(alert_id,goal,created_at)
    # Uyarı türlerinin sayısal özetini servisten getirir.
    def get_alert_type_summary(self):
        return self.service.get_alert_type_summary()
    # Uyarıların ayrıntılı raporunu servisten getirir.
    def get_alert_details_report(self):
        return self.service.get_alert_details_report()
    # Kullanıcıya ait uyarı istatistiklerini servisten getirir.
    def get_user_alert_statistics(self,name):
        return self.service.get_user_alert_statistics(name)
        # Toplu görüldü işlemini servise iletir.
    def mark_all_as_seen(self,name):
        return self.service.mark_all_as_seen(name)
    # Toplu uyarı kapatma işlemini servise iletir.
    def dismiss_all_alerts(self,name):
        return self.service.dismiss_all_alerts(name)
    