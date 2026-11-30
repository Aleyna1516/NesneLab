# app/modules/module_4/implementations.py
from app.modules.module_4.base import AlertBase

class BatteryAlert(AlertBase):
    def __init__(self,alert_id,owner_name,message,priority,created_at,status,device_number):
        super().__init(alert_id,owner_name,message,priority,created_at,status)
        self.device_number=device_number
    @property
    def device_number(self):
        return self._device_number
    @device_number.setter
    def device_number(self,value):
        if not isinstance(value,int) or value<=0 or isinstance(value,bool):
            raise ValueError("Cihaz numarası pozitif tam sayı olmalıdır")
        self._device_number=value
    def get_alert_type(self):
        return "Batarya Uyarısı"
    def get_alert_details(self):
        return f"Cihaz Numarası: {self._device_number}"
class GoalReminderAlert(AlertBase):
    def __init__(self,alert_id,owner_name,message,priority,created_at,status,goal_number):
        super().__init(alert_id,owner_name,message,priority,created_at,status)
        self.goal_number=goal_number
    @property
    def goal_number(self):
        return self._goal_number
    @goal_number.setter
    def goal_number(self,value):
        if not isinstance(value,int) or isinstance(value,bool) or value<=0:
            raise ValueError("Hedef numarası pozitif tam sayı olmalıdır")
        self._goal_number=value
    def get_alert_type(self):
        return "Hedef Uyarısı"
    def get_alert_details(self):
        return f"Hedef Numarası: {self._goal_number}"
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
        if not isinstance(value,(int,float)) or isinstance(value,bool) or value<=0:
            raise ValueError("Ölçülen değer pozitif sayı olmalıdır")    
        self._measured_value=value
    def get_alert_type(self):
        return "Anormal Değerler Uyarısı"
    def get_alert_details(self):
        return f"Ölçüm Türü : {self._measurement_type} | Ölçülen Değer : {self._measured_value}"
    