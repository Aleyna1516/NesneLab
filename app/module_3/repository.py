from .base import GoalBase
# Hedef kayıtlarını saklar ve yönetir.
class GoalRepository:
    # Hedefler için boş bir kayıt alanı oluşturur.
    def __init__(self):
        self._goals={}
    # Geçerli ve benzersiz kimlikli hedefi kaydeder.
    def add(self,goal):
        if not isinstance(goal,GoalBase):
            raise TypeError("Yalnızca hedef nesneleri eklenebilir.")
        if goal.goal_id in self._goals:
            raise ValueError("Bu kimlikle bir hedef zaten kayıtlı.")
        self._goals[goal.goal_id]=goal
    # Verilen kimliğe ait hedefi döndürür.
    def get_by_id(self,goal_id):
        if not isinstance(goal_id,str):
            raise TypeError("Hedef kimliği metin olmalıdır.")   
        goal_id=goal_id.strip()
        if not goal_id:
            raise ValueError("Hedef kimliği boş olamaz.") 
        if goal_id not in self._goals:
            raise KeyError("Bu kimlikle kayıtlı hedef bulunamadı.")
        return self._goals[goal_id]
    # Verilen kimliğe ait hedefi siler ve silinen hedefi döndürür.
    def remove(self,goal_id):
        goal=self.get_by_id(goal_id)
        del self._goals[goal.goal_id]
        return goal
    # Belirtilen kullanıcıya ait hedefleri döndürür.
    def filter_by_owner(self,owner_name):
        if not isinstance(owner_name,str):
            raise TypeError("Kullanıcı adı metin olmalıdır.")
        owner_name=owner_name.strip()
        if not owner_name:
            raise ValueError("Kullanıcı adı boş olamaz.")
        return [
            goal
            for goal in self._goals.values()
            if goal.owner_name==owner_name
        ]
    # Kayıtlı bütün hedefleri liste olarak döndürür.
    def list_all(self):
        return list(self._goals.values())
    # Belirtilen durumdaki hedefleri döndürür.
    def filter_by_status(self,status):
        if not isinstance(status,str):
            raise TypeError("Durum metin olmalıdır.")
        status=status.strip()
        if status not in ("active","achieved","missed","paused"):
            raise ValueError("Geçersiz hedef durumu.")
        return[
            goal
            for goal in self._goals.values()
            if goal.status==status
        ]
    
