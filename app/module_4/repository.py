class AlertRepository:
    def __init__(self):
        self.alerts = []
    def add_alert(self,alert):
        for i in self.alerts:
            if i.alert_id==alert.alert_id:
                raise ValueError("Bu ıd ile kayıtlı bir uyarız zaten mevcut")
        self.alerts.append(alert)
    def delete_alert(self,alert_id):
        for alert in self.alerts:
            if alert.alert_id==alert_id:
                self.alerts.remove(alert)
                break
        else:
            raise ValueError("Silinecek veri bulunamadı.")
    def get_by_id(self,alert_id):
        for alert in self.alerts:
            if alert.alert_id==alert_id:
                return alert
        else:
            raise ValueError("Id ile eşleşen uyarı bulunmadı.")
    def get_by_user(self,name):
        user_alerts=[]
        for alert in self.alerts:
            if alert.owner_name==name:
                user_alerts.append(alert)
        if not user_alerts:
            raise ValueError("Verilen isimle eşleşen uyarı bulunamadı.")
        return user_alerts
    def get_by_priority(self,priority):
        priority_alerts=[]
        for alert in self.alerts:
            if alert.priority==priority:
                priority_alerts.append(alert)
        if not priority_alerts:
            raise ValueError("Belirli öncelik seviyesine sahip uyarı yok")
        return priority_alerts
    def get_all_alerts(self):
        if not self.alerts:
            raise ValueError("Sistemde kayıtlı uyarı bulunamadı")
        return self.alerts.copy()
    def update_status(self,alert_id,new_status):
        alert=self.get_by_id(alert_id)
        alert.status=new_status
    
class AlertService:
    def __init__(self,repository):
        self.repository=repository
    def create_alert(self,alert):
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
    def delete_alert(self,alert_id):
        self.repository.delete_alert(alert_id)
    def get_alert(self,alert_id):
        return self.repository.get_by_id(alert_id)
    def get_user_alerts(self,name):
        return self.repository.get_by_user(name)
    def get_priority_alerts(self,priority):
        return self.repository.get_by_priority(priority)
    def get_alerts_sorted_by_priority(self):
        alerts=self.repository.get_all_alerts()
        priority_order={
            "Critical":4,
            "High":3, 
            "Medium":2, 
            "Low":1}
        sorted_alerts=sorted(alerts,key=lambda alert: priority_order[alert.priority], reverse=True)
        return sorted_alerts
    def get_all_alerts(self):
        return self.repository.get_all_alerts()
    def update_status(self,alert_id,new_status):
        alert=self.get_alert(alert_id)
        if alert.status=="Dismissed" and new_status.strip().title()!="Dismissed":
            raise ValueError("Kapatılmış uyarı tekrar açılmaz.")
        self.repository.update_status(alert_id,new_status)
    
class AlertController:
    def __init__(self,service):
        self.service=service
    def create_alert(self,alert):
        return self.service.create_alert(alert)   
    def delete_alert(self,alert_id):
        self.service.delete_alert(alert_id)
    def get_alert(self,alert_id):
        return self.service.get_alert(alert_id)
    def get_user_alerts(self,name):
        return self.service.get_user_alerts(name)
    def get_priority_alerts(self,priority):
        return self.service.get_priority_alerts(priority)
    def get_alerts_sorted_by_priority(self):
        return self.service.get_alerts_sorted_by_priority()
    def get_all_alerts(self):
        return self.service.get_all_alerts() 
    def update_status(self,alert_id,new_status):
        self.service.update_status(alert_id,new_status)