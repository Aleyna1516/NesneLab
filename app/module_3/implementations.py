from datetime import date,time,timedelta
from .base import GoalBase
from .repository import GoalRepository
from app.module_1.base import WearableDeviceBase
from app.module_2.base import MeasurementBase
from app.module_2.implementations import StepMeasurement,SleepMeasurement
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
# Hedef oluşturma ,ilerleme ve raporlama işlemlerini yönetir.
class GoalService:
    # Servisin kullanacağı hedef deposunu belirler.
    def __init__(self,repository):
        if not isinstance(repository,GoalRepository):
            raise TypeError("Geçerli bir hedef verilmelidir.")
        self._repository=repository
    # Belirtilen türde hedef oluşturur ve depoya ekler.
    def create_goal(self,goal_type,goal_id,owner_name,target_value,start_date,**details):
        classes={
            "step":DailyStepGoal,
            "sleep":SleepDurationGoal,
            "activity":ActiveMinutesGoal,}
        if not isinstance(goal_type,str):
            raise TypeError("Hedef türü metin olmalıdır.")
        goal_type=goal_type.strip().lower()
        if goal_type not in classes:
            raise ValueError("Hedef türü step, sleep veya activity olmalıdır.")
        goal_class=classes[goal_type]
        goal=goal_class(goal_id,owner_name,target_value,start_date,**details)
        self._repository.add(goal)
        return goal
    # Kimliği verilen hedefi bulur.
    def get_goal(self,goal_id):
        return self._repository.get_by_id(goal_id)
    # Hedefin ilerlemesini kendi türüne uygun metotla günceller.
    def update_progress(self,goal_id,value):
        goal=self.get_goal(goal_id)
        goal.update_progress(value)
        return goal
    #Aktif hedefi duraklatır.
    def pause_goal(self,goal_id):
        goal=self.get_goal(goal_id)
        goal.pause()
        return goal
    #Duraklatılmış hedefi yeniden aktif yapar.
    def resume_goal(self,goal_id):
        goal=self.get_goal(goal_id)
        goal.resume()
        return goal
    #Süresi geçen ve tamamlanmamış aktif hedefleri kaçırılmış olarak işaretler.
    def mark_expired_goals(self,current_date=None):
        if current_date is None:
            current_date=date.today()
        if type(current_date) is not date:
            raise TypeError("Kontrol tarihi date türünde olmalıdır.")
        missed_goals=[]
        for goal in self._repository.list_all():
            if(goal.status == "active" and goal.start_date < current_date and goal.current_value < goal.target_value):
                goal.mark_missed(current_date)
                missed_goals.append(goal)
        return missed_goals
    # Hedefi depodan kaldırır.
    def remove_goal(self,goal_id):
        return self._repository.remove(goal_id)
    #Kullanıcının bütün hedeflerini döndürür.
    def list_user_goals(self,owner_name):
        return self._repository.filter_by_owner(owner_name)
    #Farklı hedef türlerinin özetlerini ortak metotla üretir.
    def get_user_summaries(self,owner_name):
        goals=self.list_user_goals(owner_name)
        return [goal.get_summary() for goal in goals]
        # Tamamlanma yüzdesi belirli bir değerin üzerinde olan hedefleri listeler.
    def get_goals_above_percentage(self, owner_name, percentage=80):
        if isinstance(percentage, bool) or not isinstance(percentage, (int, float)):
            raise TypeError("Yüzde değeri sayı olmalıdır.")
        if percentage < 0 or percentage > 100:
            raise ValueError("Yüzde 0 ile 100 arasında olmalıdır.")
        goals = self.list_user_goals(owner_name)
        return [
            goal for goal in goals
            if goal.completion_percentage() > percentage]
    # Belirtilen yedi günlük dönmde başlayan hedeflerin mevcut durumlarını raporlar.
    def weekly_report(self,owner_name,week_start):
        if type(week_start) is not date:
            raise TypeError("Hafta başlangıcı date türünde olmalıdır.")
        week_end=week_start + timedelta(days=6)
        goals=[
            goal for goal in self.list_user_goals(owner_name)
            if week_start <= goal.start_date <= week_end]
        counts={
            "active":0,
            "achieved":0,
            "paused":0,
            "missed":0,}
        entries=[]
        for goal in goals:
            counts[goal.status] += 1
            entries.append({
                "goal_id":goal.goal_id,
                "summary":goal.get_summary(),
                "percentage":goal.completion_percentage(),
                "status":goal.status,})
        return{
                "week_start":week_start,
                "week_end":week_end,
                "total_goals":len(goals),
                "status_counts":counts,
                "goals":entries,}
    # Hedefin türünü ve mevcut bilgilerini taşınabilir bir sözlüğe dönüştürür.
    @staticmethod
    def goal_to_dict(goal):
        if not isinstance(goal,GoalBase):
            raise TypeError("Geçerli bir hedef nesnesi verilmelidir.")
        if isinstance(goal,DailyStepGoal):
            goal_type="step"
            details={"step_length":goal.step_length}
        elif isinstance(goal,SleepDurationGoal):
            goal_type="sleep"
            details={"bedtime":goal.bedtime.isoformat()}
        elif isinstance(goal,ActiveMinutesGoal):
            goal_type="activity"
            details={"activity_type": goal.activity_type}
        else:
            raise TypeError("Desteklenmeyen hedef sınıfı.")
        return{
            "goal_type":goal_type,
            "goal_id":goal.goal_id,
            "owner_name":goal.owner_name,
            "target_value":goal.target_value,
            "start_date":goal.start_date.isoformat(),
            "current_value":goal.current_value,
            "status":goal.status,
            "details":details,}
    # Sözlükteki bilgileri doğrulayarak bağımsız bir hedef nesnesi oluşturur.
    @staticmethod
    def goal_from_dict(record):
        if not isinstance(record,dict):
            raise TypeError("Hedef kaydı sözlük olmalıdır.")
        required={
            "goal_type","goal_id","owner_name","target_value","start_date","current_value","status","details",}
        if set(record) != required:
            raise ValueError("Hedef kaydının alanları eksik veya fazla.")
        if not isinstance(record["details"],dict):
            raise TypeError("Hedef ayrıntıları sözlük olmalıdır.")
        if not isinstance(record["start_date"],str):
            raise TypeError("Başlangıç tarihi metin olmalıdır.")
        if record["status"] not in ("active","achieved","paused","missed"):
            raise ValueError("Aktarım için desteklenmeyen hedef durumu.")
        details=dict(record["details"])
        if record["goal_type"] == "sleep":
            if not isinstance(details.get("bedtime"),str):
                raise TypeError("Aktarılan yatış saati metin olmalıdır.")
            details["bedtime"] = time.fromisoformat(details["bedtime"])
        servis=GoalService(GoalRepository())
        goal=servis.create_goal(
            record["goal_type"],
            record["goal_id"],
            record["owner_name"],
            record["target_value"],
            date.fromisoformat(record["start_date"]),
            **details,)
        goal.update_progress(record["current_value"])
        if record["status"] == "paused":
           goal.pause()
        elif record["status"] == "missed":
           goal.mark_missed(goal.start_date + timedelta(days=1))
        if goal.status != record["status"]:
           raise ValueError("Hedef durumu ile ilerleme değeri uyuşmuyor.")
        return goal
    # Depodaki bütün hedeflerin bağımsız sözlük kayıtlarını döndürür.
    def export_records(self):
        return[
            self.goal_to_dict(goal)
            for goal in self._repository.list_all()]
        # Var olan hedef nesnelerinden yeni bir hedef servisi oluşturur.
    @classmethod
    def from_goals(cls, goals):
        if not isinstance(goals, (list, tuple)):
            raise TypeError("Hedefler liste veya tuple olmalıdır.")
        repository = GoalRepository()
        for goal in goals:
            repository.add(goal)
        return cls(repository)
    # Aktarılan kayıtlardan yeni deposuyla birlikte bir servis oluşturur.
    @classmethod
    def from_records(cls,records):
        if not isinstance(records,list):
            raise TypeError("Hedef kayıtları liste olmalıdır.")
        repository=GoalRepository()
        for record in records:
            repository.add(cls.goal_from_dict(record))
        return cls(repository)
        # Var olan hedef nesnelerinden yeni bir hedef servisi oluşturur.
    @classmethod
    def from_goals(cls, goals):
        if not isinstance(goals, (list, tuple)):
            raise TypeError("Hedefler liste veya tuple olmalıdır.")
        repository = GoalRepository()
        for goal in goals:
            repository.add(goal)
        return cls(repository)
    # Bir cihazın günlük doğrulanmış adım kayıtlarından hedef toplamını hesaplar.
    def update_daily_steps(self,goal_id,measurements,device):
        if not isinstance(device,WearableDeviceBase):
            raise TypeError("Geçerli bir cihaz nesnesi verilmelidir.")
        if not isinstance(measurements,list):
            raise TypeError("Ölçümler liste olarak verilmelidir.")
        goal=self.get_goal(goal_id)
        if not isinstance(goal,DailyStepGoal):
            raise TypeError("Günlük adım hedefi gereklidir.")
        if device.owner_name != goal.owner_name:
            raise ValueError("Cihaz sahibi ile hedef sahibi uyuşmuyor.")
        if device.status != "paired":
            raise ValueError("Cihaz eşleşmiş olmalıdır.")
        records={}
        for measurement in measurements:
            if not isinstance(measurement,MeasurementBase):
                raise TypeError("Listedeki bütün öğeler ölçüm olmalıdır.")
            if measurement.device_id != device.device_id:
                raise ValueError("Ölçüm belirtilen cihaza ait değil.")
            if not isinstance(measurement,StepMeasurement):
                continue
            if measurement.recorded_at.date() != goal.start_date:
                continue
            if measurement.status != "validated":
                continue
            if not measurement.validate_value():
                raise ValueError("Adım ölçümü geçerli aralıkta değil.")
            if not measurement.value.is_integer():
                raise ValueError("Adım ölçümü tam sayıya eşit olmalıdır.")
            signature=(measurement.recorded_at,measurement.value)
            previous=records.get(measurement.measurement_id)
            if previous is not None and previous != signature:
                raise ValueError("Aynı ölçüm kimliğiyle farklı kayıtlar gönderildi.")
            records[measurement.measurement_id]=signature
        total=sum(int(record[1]) for record in records.values())
        if goal.status == "achieved" and total == goal.current_value:
            return goal
        return self.update_progress(goal_id,total)
    # Bir cihazın günlük doğrulanmış uyku kayıtlarından toplam uyku süresini hesaplar.
    def update_sleep_duration(self, goal_id, measurements, device):
        if not isinstance(device, WearableDeviceBase):
            raise TypeError("Geçerli bir cihaz nesnesi verilmelidir.")
        if not isinstance(measurements, list):
            raise TypeError("Ölçümler liste olarak verilmelidir.")
        goal = self.get_goal(goal_id)
        if not isinstance(goal, SleepDurationGoal):
            raise TypeError("Uyku süresi hedefi gereklidir.")
        if device.owner_name != goal.owner_name:
            raise ValueError("Cihaz sahibi ile hedef sahibi uyuşmuyor.")
        if device.status != "paired":
            raise ValueError("Cihaz eşleşmiş olmalıdır.")
        records = {}
        for measurement in measurements:
            if not isinstance(measurement, MeasurementBase):
                raise TypeError("Listedeki bütün öğeler ölçüm olmalıdır.")
            if measurement.device_id != device.device_id:
                raise ValueError("Ölçüm belirtilen cihaza ait değil.")
            if not isinstance(measurement, SleepMeasurement):
                continue
            if measurement.recorded_at.date() != goal.start_date:
                continue
            if measurement.status != "validated":
                continue
            if not measurement.validate_value():
                raise ValueError("Uyku ölçümü geçerli aralıkta değil.")
            signature = (measurement.recorded_at, measurement.value, measurement.sleep_stage)
            previous = records.get(measurement.measurement_id)
            if previous is not None and previous != signature:
                raise ValueError("Aynı ölçüm kimliğiyle farklı uyku kayıtları gönderildi.")
            records[measurement.measurement_id] = signature
        total = sum(record[1]
            for record in records.values()
            if record[2] != "awake")
        if total > 24:
            raise ValueError("Toplam uyku süresi 24 saati aşamaz.")
        if goal.status == "achieved" and total == goal.current_value:
            return goal
        return self.update_progress(goal_id, total)
    # Tamamlanma yüzdesi belirli bir değerin üzerinde olan kullanıcı hedeflerini listeler.
    def get_goals_above_percentage(self, owner_name, percentage=80):
        if isinstance(percentage, bool) or not isinstance(percentage, (int, float)):
            raise TypeError("Yüzde değeri sayı olmalıdır.")
        if percentage < 0 or percentage > 100:
            raise ValueError("Yüzde 0 ile 100 arasında olmalıdır.")
        goals = self.list_user_goals(owner_name)
        return [
            goal for goal in goals
            if goal.completion_percentage() > percentage ]
    # Kullanıcının hedefleri için durum ve tamamlanma istatistiklerini hesaplar.
    def get_goal_statistics(self, owner_name):
        if not isinstance(owner_name, str):
            raise TypeError("Kullanıcı adı metin olmalıdır.")
        owner_name = owner_name.strip()
        if not owner_name:
            raise ValueError("Kullanıcı adı boş bırakılamaz.")
        goals = self.list_user_goals(owner_name)
        status_counts = {
            "active": 0,
            "achieved": 0,
            "paused": 0,
            "missed": 0}
        total_percentage = 0
        for goal in goals:
            if goal.status not in status_counts:
                raise ValueError("Hedefin durumu geçersiz.")
            status_counts[goal.status] += 1
            total_percentage += goal.completion_percentage()
        total_goals = len(goals)
        if total_goals == 0:
            average_percentage = 0
        else:
            average_percentage = round(total_percentage / total_goals, 2)
        return {
            "owner_name": owner_name,
            "total_goals": total_goals,
            "status_counts": status_counts,
            "average_percentage": average_percentage}