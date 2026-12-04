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
    def get_alerts_by_status(self,status):
        status_alerts=[]
        for alert in self.alerts:
            if alert.status==status:
                status_alerts.append(alert)
        if not status_alerts:
            raise ValueError("Belirli bir duruma sahip uyarı yok")
        return status_alerts
    def get_alerts_by_date(self,date):
        date_alerts=[]
        for alert in self.alerts:
            if alert.created_at==date:
                date_alerts.append(alert)
        if not date_alerts:
            raise ValueError("Belirtilen tarihte kayıt bulunamadı")
        return date_alerts
    def get_alerts_by_date_range(self,start_date,end_date):
        date_alerts=[]
        if end_date<start_date:
            raise ValueError("Başlangıç tarihi bitiş tarihinden büyük olamaz.")
        for alert in self.alerts:
            if start_date<=alert.created_at<=end_date:
                date_alerts.append(alert)
        if not date_alerts:
            raise ValueError("Belirtilen tarih aralığında kayıt bulunumadıı")
        return date_alerts
    def get_alerts_by_owner_and_status(self,name,status):
        owner_and_status_alert=[]
        for alert in self.alerts:
            if alert.owner_name==name and alert.status==status:
                owner_and_status_alert.append(alert)
        if not owner_and_status_alert:
            raise ValueError("Belirtilen kullanıcıya ve duruma ait uyarı bulunamadı.")
        return owner_and_status_alert
    def get_alerts_by_priority_and_status(self,priority,status):
        priority_and_status_alerts=[]
        for alert in self.alerts:
            if alert.priority==priority and alert.status==status:
                priority_and_status_alerts.append(alert)
        if not priority_and_status_alerts:
            raise ValueError("Belirtilen öncelik ve duruma uygun uyarı bulunamadı.")
        return priority_and_status_alerts
    def get_alerts_by_owner_and_priority(self,name,priority):
        owner_and_priority_alert=[]
        for alert in self.alerts:
            if alert.owner_name==name and alert.priority==priority:
                owner_and_priority_alert.append(alert)
        if not owner_and_priority_alert:
            raise ValueError("Belirtilen kullanıcıya ve önceliğe uygun uyarı bulunamadı.")
        return owner_and_priority_alert
    def get_alerts_by_owner_and_date(self,name,date):
        owner_and_date_alerts=[]
        for alert in self.alerts:
            if alert.owner_name==name and alert.created_at==date:
                owner_and_date_alerts.append(alert)
        if not owner_and_date_alerts:
            raise ValueError("Belirtilen kullanıcı ve tarihe uygun uyarı bulunamadı")
        return owner_and_date_alerts
    def get_alerts_by_owner_and_date_range(self,name,start_date,end_date):
        owner_and_date_range_alerts=[]
        if end_date<start_date:
            raise ValueError("Başlangıç tarihi bitiş tarihinden büyük olamaz.")
        for alert in self.alerts:
            if alert.owner_name==name and start_date<=alert.created_at<=end_date:
                owner_and_date_range_alerts.append(alert)
        if not owner_and_date_range_alerts:
            raise ValueError("Belirtilen kullanıcı ve tarih aralığına göre uygun uyarı bulunamadı")
        return owner_and_date_range_alerts
    def get_alerts_by_owner_and_priority_and_status(self,name,priority,status):
        owner_priority_status_alerts=[]
        for alert in self.alerts:
            if alert.owner_name==name and alert.priority==priority and alert.status==status:
                owner_priority_status_alerts.append(alert)
        if not owner_priority_status_alerts:
            raise ValueError("Belirtilen kullanıcı, öncelik ve duruma uygun uyarı bulunamadı.")
        return owner_priority_status_alerts
    def get_alerts_by_priority_and_date_range(self,priority,start_date,end_date):
        priority_date_range_alerts=[]
        if end_date<start_date:
            raise ValueError("Başlangıç tarihi bitiş tarihinden büyük olamaz.")
        for alert in self.alerts:
            if alert.priority==priority and start_date<=alert.created_at<=end_date:
                priority_date_range_alerts.append(alert)
        if not priority_date_range_alerts:
            raise ValueError("Belirtilen öncelik ve tarih aralığına uygun uyarı bulunamadı.")
        return priority_date_range_alerts
    def get_alerts_by_status_and_date_range(self,status,start_date,end_date):
        status_date_range_alerts=[]
        if end_date<start_date:
            raise ValueError("Başlangıç tarihi bitiş tarihinden büyük olamaz.")
        for alert in self.alerts:
            if alert.status==status and start_date<=alert.created_at<=end_date:
                status_date_range_alerts.append(alert)
        if not status_date_range_alerts:
            raise ValueError("Belirtilen durum ve tarih aralığına uygun uyarı bulunamadı")
        return status_date_range_alerts
    def get_alerts_by_owner_and_status_and_date_range(self,name,status,start_date,end_date):
        owner_status_date_range_alerts=[]
        if end_date<start_date:
            raise ValueError("Başlangıç tarihi bitiş tarihinden büyük olamaz.")
        for alert in self.alerts:
            if alert.owner_name==name and alert.status==status and start_date<=alert.created_at<=end_date:
                owner_status_date_range_alerts.append(alert)
        if not owner_status_date_range_alerts:
            raise ValueError("Belirtilen kullanıcı, durum ve tarih aralığına uygun uyarı bulunamadı.")
        return owner_status_date_range_alerts
    
        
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
    def get_alerts_by_status(self,status):
        return self.repository.get_alerts_by_status(status)
    def get_alerts_by_date(self,date):
        return self.repository.get_alerts_by_date(date)
    def get_alerts_by_date_range(self,start_date,end_date):
        return self.repository.get_alerts_by_date_range(start_date,end_date)
    def get_alerts_by_owner_and_status(self,name,status):
        return self.repository.get_alerts_by_owner_and_status(name,status)
    def get_alerts_by_priority_and_status(self,priority,status):
        return self.repository.get_alerts_by_priority_and_status(priority,status)
    def get_alerts_by_owner_and_priority(self,name,priority):
        return self.repository.get_alerts_by_owner_and_priority(name,priority)
    def get_alerts_by_owner_and_date(self,name,date):
        return self.repository.get_alerts_by_owner_and_date(name,date)
    def get_alerts_by_owner_and_date_range(self,name,start_date,end_date):
        return self.repository.get_alerts_by_owner_and_date_range(name,start_date,end_date)
    def get_alerts_by_owner_and_priority_and_status(self,name,priority,status):
        return self.repository.get_alerts_by_owner_and_priority_and_status(name,priority,status)
    def get_alerts_by_priority_and_date_range(self,priority,start_date,end_date):
        return self.repository.get_alerts_by_priority_and_date_range(priority,start_date,end_date)
    def get_alerts_by_status_and_date_range(self,status,start_date,end_date):
        return self.repository.get_alerts_by_status_and_date_range(status,start_date,end_date)
    def get_alerts_by_owner_and_status_and_date_range(self,name,status,start_date,end_date):
        return self.repository.get_alerts_by_owner_and_status_and_date_range(name,status,start_date,end_date)
    
class AlertController:
    def __init__(self,service):
        self.service=service
    def create_alert(self,alert):
        self.service.create_alert(alert)   
    def delete_alert(self,alert_id):
        self.service.delete_alert(alert_id)
    def get_alert(self,alert_id):
        return self.service.get_alert(alert_id)
    def get_user_alerts(self,name):
        return self.service.get_user_alerts(name)
    def get_priority_alerts(self,priority):
        return self.service.get_priority_alerts(priority)
    def get_all_alerts(self):
        return self.service.get_all_alerts() 
    def update_status(self,alert_id,new_status):
        self.service.update_status(alert_id,new_status)
    def get_alerts_by_status(self,status):
        return self.service.get_alerts_by_status(status)
    def get_alerts_by_date(self,date):
        return self.service.get_alerts_by_date(date)
    def get_alerts_by_date_range(self,start_date,end_date):
        return self.service.get_alerts_by_date_range(start_date,end_date)
    def get_alerts_by_owner_and_status(self,name,status):
        return self.service.get_alerts_by_owner_and_status(name,status)
    def get_alerts_by_priority_and_status(self,priority,status):
        return self.service.get_alerts_by_priority_and_status(priority,status)
    def get_alerts_by_owner_and_priority(self,name,priority):
        return self.service.get_alerts_by_owner_and_priority(name,priority)
    def get_alerts_by_owner_and_date(self,name,date):
        return self.service.get_alerts_by_owner_and_date(name,date)
    def get_alerts_by_owner_and_date_range(self,name,start_date,end_date):
        return self.service.get_alerts_by_owner_and_date_range(name,start_date,end_date)
    def get_alerts_by_owner_and_priority_and_status(self,name,priority,status):
        return self.service.get_alerts_by_owner_and_priority_and_status(name,priority,status)
    def get_alerts_by_priority_and_date_range(self,priority,start_date,end_date):
        return self.service.get_alerts_by_priority_and_date_range(priority,start_date,end_date)
    def get_alerts_by_status_and_date_range(self,status,start_date,end_date):
        return self.service.get_alerts_by_status_and_date_range(status,start_date,end_date)
    def get_alerts_by_owner_and_status_and_date_range(self,name,status,start_date,end_date):
        return self.service.get_alerts_by_owner_and_status_and_date_range(name,status,start_date,end_date)
