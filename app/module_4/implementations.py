# app/modules/module_4/implementations.py
from app.module_4.base import AlertBase
from datetime import datetime
class BatteryAlert(AlertBase):
    def __init__(self,alert_id,owner_name,message,priority,created_at,status,device_id):
        super().__init__(alert_id,owner_name,message,priority,created_at,status)
        self.device_id=device_id
    @property
    def device_id(self):
        return self._device_id
    @device_id.setter
    def device_id(self,value):
        if not isinstance(value,str) or not value.strip():
            raise ValueError("Cihaz numarası metin olmalıdır")
        self._device_id=value.strip()
    @classmethod
    def create_low_battery_alert(cls,alert_id,owner_name,created_at,device_id,batery_level):
        if not isinstance(batery_level,int) or isinstance(batery_level,bool) or not 0<=batery_level<=100:
            raise ValueError("Pil seviyesi 0-100 arasında tam sayı olmalıdır olmalıdır.")
        if batery_level>=20:
            return None
        elif 10<batery_level<20:
            priority="High"
            message="Pil seviyesi %20'nin altında"
        else :
            priority="Critical"
            message="Pil seviyesi %10'nun altında"
        return cls(alert_id,owner_name,message,priority,created_at,"New",device_id)
    def get_alert_type(self):
        return "Batarya Uyarısı"
    def get_alert_details(self):
        return f"Cihaz Numarası: {self._device_id}"
class GoalReminderAlert(AlertBase):
    def __init__(self,alert_id,owner_name,message,priority,created_at,status,goal_id):
        super().__init__(alert_id,owner_name,message,priority,created_at,status)
        self.goal_id=goal_id
    @property
    def goal_id(self):
        return self._goal_id
    @goal_id.setter
    def goal_id(self,value):
        if not isinstance(value,str) or not value.strip():
            raise ValueError("Hedef numarası boş olamaz.")
        self._goal_id=value.strip()
    @classmethod
    def create_missed_goal_alert(cls,alert_id,owner_name,created_at,goal_id,goal_status):
        if not isinstance(goal_status,str):
            raise ValueError("Hedef durum metin olmalı.")
        goal_status=goal_status.strip().title()
        if goal_status!="Missed" and goal_status!="Active" and goal_status!="Achieved" and goal_status!="Paused":
            raise ValueError("Hedef durum aktif,tamamlandı,tamamlanamdı veya duraklatıldı olmalıdır.")
        if goal_status!="Missed":
            return None
        priority="Medium"
        message="Hedef tamamlanmadı."
        return cls(alert_id,owner_name,message,priority,created_at,"New",goal_id)
    def get_alert_type(self):
        return "Hedef Uyarısı"
    def get_alert_details(self):
        return f"Hedef Numarası: {self._goal_id}"
class AbnormalValueAlert(AlertBase):
    def __init__(self,alert_id,owner_name,message,priority,created_at,status,measurement_type,measured_value):
        super().__init__(alert_id,owner_name,message,priority,created_at,status)
        self.measurement_type=measurement_type
        self.measured_value=measured_value
    @property
    def measurement_type(self):
        return self._measurement_type
    @measurement_type.setter
    def measurement_type(self,value):
        if not isinstance(value,str) or not value.strip() :
            raise ValueError("Ölçüm türü metin olmalı ve boşluklardan oluşmamalıdır.")
        self._measurement_type=value.strip()
    @property
    def measured_value(self):
        return self._measured_value
    @measured_value.setter
    def measured_value(self,value):
        if not isinstance(value,(int,float)) or isinstance(value,bool):
            raise ValueError("Ölçülen değer sayı olmalıdır")    
        self._measured_value=value
    def get_alert_type(self):
        return "Anormal Değerler Uyarısı"
    def get_alert_details(self):
        return f"Ölçüm Türü : {self._measurement_type} | Ölçülen Değer : {self._measured_value}"
    