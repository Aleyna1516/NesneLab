from abc import ABC , abstractmethod
from datetime import datetime
# Tüm uyarı türlerinin ortak soyut temel sınıfıdır.
class AlertBase(ABC):
    # Uyarının temel özelliklerini başlatır.
    def __init__(self,alert_id,owner_name,message,priority,created_at,status):
        self.alert_id=alert_id
        self.owner_name=owner_name
        self.message=message
        self.priority=priority
        self.created_at=created_at
        self.status=status
    # Uyarının mesajını döndürür.
    @property
    def message(self):
        return self._message
    # Uyarı mesajını doğrulayarak kaydeder.
    @message.setter
    def message(self,value):
        if not isinstance(value,str) or not value.strip():
            raise ValueError("Mesaj boş olamaz.")
        self._message=value.strip()
    # Öncelik seviyesini doğrular ve düzenler.
    @staticmethod
    def is_valid_priority(value):
        if not isinstance(value,str):
            raise ValueError("geçersiz öncelik")
        value=value.strip().title()
        if not (value=="Low" or value=="Medium" or value=="High" or value=="Critical"):
            raise ValueError(" Öncelik düşük,orta,yüksek veya kritik olmalıdır")
        return value 
    # Uyarının öncelik seviyesini döndürür.
    @property
    def priority(self):
        return self._priority
    # Öncelik seviyesini doğrulayarak kaydeder.
    @priority.setter
    def priority(self,value):
        self._priority=self.is_valid_priority(value)
    # Uyarı durumunu doğrular ve düzenler.
    @staticmethod
    def is_valid_status(value):
        if not isinstance(value,str):
            raise ValueError("Geçersiz durum")
        value=value.strip().title()
        if value!="New" and value!="Seen" and value!="Dismissed" and value!="Resolved":
            raise ValueError("Durum yeni,görüldü,kapatıldı veya çzöüldü olmalıdır.")
        return value
    # Uyarının mevcut durumunu döndürür.
    @property
    def status(self):
        return self._status
    # Uyarı durumunu doğrulayarak kaydeder.
    @status.setter
    def status(self, value):
        self._status=self.is_valid_status(value)
    # Uyarının kimlik numarasını döndürür.
    @property
    def alert_id(self):
        return self._alert_id
    # Uyarı kimliğini pozitif tam sayı olarak doğrular ve kaydeder.
    @alert_id.setter
    def alert_id(self,value):
        if not isinstance(value,int) or isinstance(value,bool) or value<=0 :
            raise ValueError("Id pozitif tam sayı olmalıdır")
        self._alert_id =value
    # Uyarının ait olduğu kullanıcının adını döndürür.
    @property
    def owner_name(self):
        return self._owner_name
    # Kullanıcı adını doğrulayarak kaydeder.
    @owner_name.setter
    def owner_name(self,value):
        if not isinstance(value,str) or not value.strip():
            raise ValueError("Kullanıcı adı boş olamaz veya boşluklardan oluşamaz.")
        self._owner_name=value.strip()
    # Uyarının oluşturulma tarihini döndürür.
    @property
    def created_at(self):
        return self._created_at
    # Uyarının oluşturulma tarihini doğrulayarak kaydeder.
    @created_at.setter
    def created_at(self,value):
        if  not isinstance(value,datetime) or value>datetime.now(value.tzinfo):
            raise ValueError("Oluşturulma tarihi geçerli bir datetime değeri olmalı ve gelecekten olamaz.")
        self._created_at=value
    # Alt sınıfların uyarı türünü belirlemesini zorunlu kılar.
    @abstractmethod
    def get_alert_type(self):
        pass
    # Alt sınıfların kendilerine özgü uyarı ayrıntılarını tanımlamasını zorunlu kılar.
    @abstractmethod
    def get_alert_details(self):
        pass
    # Uyarı bilgilerini okunabilir metin biçiminde döndürür.
    def __str__(self):
        return f"Uyarı Id: {self.alert_id}\nKullanıcı Adı: {self.owner_name}\nMesaj: {self.message}\nÖncelik: {self.priority}\nDurum: {self.status}\nTarih: {self.created_at}\nUyarı Türü: {self.get_alert_type()}\n{self.get_alert_details()}"
    # Uyarı nesnesinin metinsel temsilini döndürür.
    def __repr__(self):
        return self.__str__()