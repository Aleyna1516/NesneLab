from datetime import time
from .base import GoalBase
# Günlük adım hedefini temsil eder.
class DailyStepGoal(GoalBase):
    # Ortak hedef bilgilerini ve adım uzunluğunu başlatır
    def __init__(self,goal_id,owner_name,target_value,start_date,step_length):
        super().__init__(goal_id,owner_name,target_value,start_date)
        self.step_length=step_length
    # Adım uzunluğunu döndürür
    @property
    def step_length(self):
        return self._step_length
    # Adım uzunluğunun değerini kontrol eder
    @step_length.setter
    def step_length(self,value):
        if  isinstance(value,bool) or not isinstance(value,(int,float)):
            raise TypeError(" Adım uzunluğu sayı olmalıdır.")
        if value<=0:
            raise ValueError("Adım uzunluğu pozitif olmalıdır.")
        self._step_length=value
    # Güncel toplam adım sayısıyla hedefin ilerlemesini günceller
    def update_progress(self,value):
        if self.status !="active":
            raise  ValueError("Yalnızca aktif hedef güncellenebilir.")
        if isinstance(value,bool) or not isinstance(value,int):
            raise TypeError("Adım sayısı tam sayı olmalıdır.")
        if value<0:
            raise ValueError("Adım sayısı negatif olamaz.")
        self._current_value=value
        if self.current_value>=self.target_value:
            self._status="achieved"
    # Adım hedefinin özetini döndürür
    def get_summary(self):
        return f"{self.owner_name}: {self.current_value} / {self.target_value} adım"
# Kullanıcının uyku süresi hedefini temsil eder.
class SleepDurationGoal(GoalBase):
    # Ortak hedef bilgilerini ve yatış saatini başlatır.
    def __init__(self,goal_id,owner_name,target_value,start_date,bedtime):
        super().__init__(goal_id,owner_name,target_value,start_date)
        self.bedtime=bedtime
    # Yatış saatini döndürür.
    @ property
    def bedtime(self):
        return self._bedtime
    # Yatış saatinin türünü kontrol ederek kaydeder.
    @bedtime.setter
    def bedtime(self,value):
        if not  isinstance(value,time):
            raise TypeError("Yatış saati time türünde olmalıdır.")
        self._bedtime=value
    # Güncel toplam uyku süresiyle hedefin ilerlemesini günceller.
    def update_progress(self, value):
        if self.status !="active":
            raise ValueError("Yalnızca aktif hedef güncellenebilir.")
        if isinstance(value,bool) or not isinstance(value,(int,float)):
            raise TypeError("Uyku süresi sayı olmalıdır.")
        if value < 0 or value > 24:
            raise ValueError(" Uyku süresi 0 ile 24 arasında olmalıdır.")
        self._current_value=value
        if self._current_value>= self.target_value:
            self._status="achieved"
    # Uyku hedefinin özetini döndürür.
    def get_summary(self):
        return f"{self.owner_name}: {self.current_value} / {self.target_value} saat"
#Kullanıcının aktif dakika hedefini temsil eder.
class ActiveMinutesGoal(GoalBase):
    # Ortak hedef bilgilerini ve aktivite türünü başlatır.
    def __init__(self,goal_id,owner_name,target_value,start_date,activity_type):
        super().__init__(goal_id,owner_name,target_value,start_date)
        # Aktivite türünü temsil eder.
        self.activity_type=activity_type
    # Aktivite türünü döndürür.
    @property
    def activity_type(self):
        return self._activity_type
    # Aktivite türünü kontrol ederek kaydeder.
    @activity_type.setter
    def activity_type(self,value):
        if  not isinstance(value,str):
            raise TypeError("Aktivite türü metin olmalıdır.")
        value=value.strip()
        if not value:
            raise ValueError("Aktivite türü boş olamaz.")
        self._activity_type=value
    #Güncel toplam aktif dakika ile hedefin ilerlemesini günceller.
    def update_progress(self, value):
        if self.status!= "active":
            raise ValueError("Yalnızca aktif hedef güncellenebilir.")
        if not isinstance(value,(int,float)) or isinstance(value,bool):
            raise TypeError("Aktif süre sayı olmalıdır.")
        if value<0 or value>1440:
            raise ValueError("Aktif süre 0 ile 1440 dakika arasında olmalıdır. ")
        self._current_value=value
        if self.current_value>=self.target_value:
            self._status="achieved"
    # Aktif dakika hedefinin özetini döndürür.
    def get_summary(self):
        return f"{self.owner_name}: {self.activity_type} - {self.current_value} / {self.target_value}"
    

    




