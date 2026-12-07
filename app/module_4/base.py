from abc import ABC , abstractmethod
from datetime import datetime
class AlertBase(ABC):
    def __init__(self,alert_id,owner_name,message,priority,created_at,status):
        self.alert_id=alert_id
        self.owner_name=owner_name
        self.message=message
        self.priority=priority
        self.created_at=created_at
        self.status=status
    @property
    def message(self):
        return self._message
    @message.setter
    def message(self,value):
        if not isinstance(value,str) or not value.strip():
            raise ValueError("Mesaj boş olamaz.")
        self._message=value.strip()
    @staticmethod
    def is_vaild_priority(value):
        if not isinstance(value,str):
            raise ValueError("geçersiz öncelik")
        value=value.strip().title()
        if not (value=="Low" or value=="Medium" or value=="High" or value=="Critical"):
            raise ValueError(" Öncelik düşük,orta,yüksek veya kritik olmalıdır")
        return value 
    @property
    def priority(self):
        return self._priority
    @priority.setter
    def priority(self,value):
        self._priority=self.is_vaild_priority(value)
    @staticmethod
    def is_vaild_status(value):
        if not isinstance(value,str):
            raise ValueError("Geçersiz durum")
        value=value.strip().title()
        if value!="New" and value!="Seen" and value!="Dismissed" and value!="Resolved":
            raise ValueError("Durum yeni,görüldü,kapatıldı veya çzöüldü olmalıdır.")
        return value
    @property
    def status(self):
        return self._status
    @status.setter
    def status(self, value):
        self._status=self.is_vaild_status(value)
    @property
    def alert_id(self):
        return self._alert_id
    @alert_id.setter
    def alert_id(self,value):
        if not isinstance(value,int) or isinstance(value,bool) or value<=0 :
            raise ValueError("Id pozitif tam sayı olmalıdır")
        self._alert_id =value
    @property
    def owner_name(self):
        return self._owner_name
    @owner_name.setter
    def owner_name(self,value):
        if not isinstance(value,str) or not value.strip():
            raise ValueError("Kullanıcı adı boş olamaz veya boşluklardan oluşamaz.")
        self._owner_name=value.strip()
    @property
    def created_at(self):
        return self._created_at
    @created_at.setter
    def created_at(self,value):
        if  not isinstance(value,datetime) or value>datetime.now():
            raise ValueError("Oluşturulma tarihi geçerli bir datetime değeri olmalı ve gelecekten olamaz.")
        self._created_at=value
    @abstractmethod
    def get_alert_type(self):
        pass
    @abstractmethod
    def get_alert_details(self):
        pass
    def __str__(self):
        return f"Uyarı Id: {self.alert_id}\nKullanıcı Adı: {self.owner_name}\nMesaj: {self.message}\nÖncelik: {self.priority}\nDurum: {self.status}\nTarih: {self.created_at}\nUyarı Türü: {self.get_alert_type()}\n{self.get_alert_details()}"
    def __repr__(self):
        return self.__str__()