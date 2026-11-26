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
    

