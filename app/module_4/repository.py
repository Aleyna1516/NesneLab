class AlertRepository:
    def __init__(self):
        self.alerts = []
    def add_alert(self,alert):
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
        return self.alerts
    def update_status(self,alert_id,new_status):
        alert=self.get_by_id(alert_id)
        alert.status=new_status

class AlertService:
    def __init__(self,repository):
        self.repository=repository
    def create_alert(self,alert):
        self.repository.add_alert(alert)
    def delete_alert(self,alert_id):
        self.repository.delete_alert(alert_id)
    def get_alert(self,alert_id):
        return self.repository.get_by_id(alert_id)
    def get_user_alerts(self,name):
        return self.repository.get_by_user(name)
    def get_priority_alerts(self,priority):
        return self.repository.get_by_priority(priority)
    def get_all_alerts(self):
        return self.repository.get_all_alerts()
    def update_status(self,alert_id,new_status):
        self.repository.update_status(alert_id,new_status)
    
class AlertController:
    def __init__(self,service):
        self.service=service
    def create_alert(self,alert):
        self.service.create_alert(alert)   
    def delete_alert(self,alert_id):
        self.service.delete_alert(alert_id)
    def get_alert(self,alert_id):
        return self.service.get_alert(alert_id)
    def get_user_alert(self,name):
        return self.service.get_user_alerts(name)
    def get_priority_alert(self,priority):
        return self.service.get_priority_alerts(priority)
    def get_all_alerts(self):
        return self.service.get_all_alerts() 
    def update_status(self,alert_id,new_status):
        self.service.update_status(alert_id,new_status)