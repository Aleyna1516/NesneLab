from datetime import date
from abc import ABC,abstractmethod
# Hedef türlerinin ortak temel sınıfıdır.
class GoalBase(ABC):
    # Hedefin başlangıç bilgilerini oluşturur.
    def __init__(self,goal_id,owner_name,target_value,start_date):
         # Hedef kimlik bilgisini kontrol ederek kaydeder.
        if not isinstance(goal_id,str):
            raise TypeError("Hedef kimlik bilgisi metin olmalı")
        goal_id=goal_id.strip()
        if not goal_id:
            raise ValueError("Hedef kimlik bilgisi boş olamaz.")
        self._goal_id=goal_id
        self.owner_name=owner_name
        self.target_value=target_value
        # Başlangıç tarihinin yalnızca date türünde olmasını sağlar.
        # datetime, date sınıfından türediği için özellikle dışarıda bırakılır.
        if type(start_date) is not date:
            raise TypeError("Başlangıç tarihi date türünde olmalıdır.")
        self._start_date=start_date
        self._current_value=0
        self._status="active"
    # Hedeflenen değeri döndürür.
    @property
    def target_value(self):
        return self._target_value
    # Hedef değerini kontrol ederek kaydeder.
    @target_value.setter
    def target_value(self,value):
        if isinstance(value,bool) or not isinstance(value,(int,float)):
            raise TypeError("Hedef değeri sayı olmalıdır.")
        if value<=0:
            raise ValueError("Hedef değeri pozitif olmalıdır.")
        self._target_value=value
    # Hedef sahibinin adını döndürür.
    @property
    def owner_name(self):
        return self._owner_name
    #kullanıcı adını kontrol ederek kaydeder.
    @owner_name.setter
    def owner_name(self,value):
        if  not isinstance(value,str):
            raise TypeError("kullanıcı adı metin olmalıdır.")
        value=value.strip()
        if not value:
            raise ValueError("kullanıcı adı boş olamaz.")
        self._owner_name=value
    # Hedefin kimlik bilgisini döndürür.
    @property
    def goal_id(self):
        return self._goal_id
    # Hedefin başlangıç tarihini döndürür.
    @property
    def start_date(self):
        return self._start_date
    # Hedefin mevcut ilerlemesini döndürür.
    @property
    def current_value(self):
        return self._current_value
    # Hedefin mevcut durumunu döndürür.
    @property
    def status(self):
        return self._status
    # Alt sınıfların ilerleme güncelleme davranışını tanımlamasını zorunlu kılar.
    @abstractmethod
    def update_progress(self,value):
        pass
    # Hedefe ait özet üretmek 
    @abstractmethod
    def get_summary(self):
        pass
    # Tamamlanma yüzdesini döndürür.
    def completion_percentage(self):
        percentage=self.current_value/self.target_value*100
        return min(percentage,100)
    # Aktif hedefi duraklatır.
    def pause(self):
        if self.status!="active":
            raise ValueError("Yalnızca aktif hedef duraklatılabilir.")
        self._status="paused"
    # Duraklatılmış hedefi sürdürebilir
    def resume(self):
        if self.status !="paused":
            raise ValueError("Yalnızca duraklatılmış hedef sürdürelebilir.")
        self._status="active"
    # Süresi geçen ve tamamlanmamış aktif hedefi kaçırılmış olarak işaretler.
    def mark_missed(self,current_date):
        if type(current_date) is not date:
            raise TypeError("Kontrol tarihi date türünde olmalıdır.")
        if current_date<= self.start_date:
            raise ValueError("Hedef tarihi henüz geçmedi.")
        if self.status != "active":
            raise ValueError("Yalnızca aktif hedef kaçırılmış olarak işaretlenebilir.")
        if self.current_value>= self.target_value:
            raise ValueError("Tamamlanan hedef kaçırılmış olarak işaretlenemez.")
        self._status="missed"