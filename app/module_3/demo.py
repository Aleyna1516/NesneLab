from datetime import date,time,datetime
from .implementations import DailyStepGoal,SleepDurationGoal,ActiveMinutesGoal,GoalService
from .repository import GoalRepository
from app.module_1.implementations import FitnessBand
from app.module_2.implementations import StepMeasurement,SleepMeasurement
# Günlük hedeflerin ve hedef servisinin kullanımını gösterir.
def main():
    # Günlük adım hedefinin oluşturulması ve ilerlemesinin güncellenmesi
    hedef=DailyStepGoal("H001","Gizem",8000,date(2026,11,27),0.65)
    print(hedef.get_summary())
    hedef.update_progress(3000)
    print(hedef.get_summary())
    print(hedef.completion_percentage())
    hedef.update_progress(8500)
    print(hedef.get_summary())
    print(hedef.completion_percentage())
    print(hedef.status)
    # Hedefin duraklatılması ve yeniden sürdürülmesi
    ikinci_hedef=DailyStepGoal("H002","Gizem",5000,date(2026,11,27),0.65)
    ikinci_hedef.pause()
    print(ikinci_hedef.status)
    try:
        ikinci_hedef.update_progress(1000)
    except ValueError as hata:
        print(hata)
    ikinci_hedef.resume()
    ikinci_hedef.update_progress(1000)
    print(ikinci_hedef.get_summary())
    # Uyku süresi hedefinin oluşturulması
    uyku_hedefi=SleepDurationGoal("H003","Gizem",8,date(2026,11,29),time(23,30))
    uyku_hedefi.update_progress(7.5)
    print(uyku_hedefi.get_summary())
    print(uyku_hedefi.completion_percentage())
    # Aktif dakika hedefinin oluşturulması
    aktivite_hedefi=ActiveMinutesGoal("H004","Gizem",30,date(2026,11,30),"yürüyüş")
    aktivite_hedefi.update_progress(20)
    print(aktivite_hedefi.get_summary())
    print(aktivite_hedefi.completion_percentage())
    # Hedef deposu ve servisinin oluşturulması
    repository=GoalRepository()
    servis=GoalService(repository)
    # Servis üzerinden farklı hedef türlerinin oluşturulması
    servis.create_goal("step","H005","Gizem",8000,date(2026,12,10),step_length=0.65)
    servis.create_goal("sleep","H006","Gizem",8,date(2026,12,10),bedtime=time(23,30))
    servis.create_goal("activity","H007","Gizem",30,date(2026,12,10),activity_type="yürüyüş")
    print("Kayıtlı hedefler:",servis.get_user_summaries("Gizem"))
    # Hedefin duraklatılması ve sürdürülmesi
    servis.pause_goal("H007")
    print("Duraklatılan hedef:",servis.get_goal("H007").status)
    servis.resume_goal("H007")
    print("Sürdürülen hedef:",servis.get_goal("H007").status)
    # Modül 1 üzerinden giyilebilir cihaz oluşturulması
    cihaz=FitnessBand("D001","Gizem","Fitness Band Pro",90,"paired",True)
    print("Cihaz bilgisi:",cihaz.get_info())
    # Modül 2 üzerinden adım ölçümlerinin oluşturulması
    adim_olcumleri=[StepMeasurement("A001","D001",5000,datetime(2026,12,10,10,0)),StepMeasurement("A002","D001",3000,datetime(2026,12,10,18,0))]
    for olcum in adim_olcumleri:
        olcum.mark_validated()
    servis.update_daily_steps("H005",adim_olcumleri,cihaz)
    print("Adım hedefi:",servis.get_goal("H005").get_summary())
    print("Adım hedefinin durumu:",servis.get_goal("H005").status)
    # Modül 2 üzerinden uyku ölçümlerinin oluşturulması
    uyku_olcumleri=[SleepMeasurement("U001","D001",4,datetime(2026,12,10,2,0),"deep"),SleepMeasurement("U002","D001",4,datetime(2026,12,10,6,0),"light")]
    for olcum in uyku_olcumleri:
        olcum.mark_validated()
    servis.update_sleep_duration("H006",uyku_olcumleri,cihaz)
    print("Uyku hedefi:",servis.get_goal("H006").get_summary())
    print("Uyku hedefinin durumu:",servis.get_goal("H006").status)
    # Süresi geçen hedeflerin kontrol edilmesi
    servis.create_goal("step","H008","Gizem",10000,date(2026,12,8),step_length=0.65)
    kacirilan_hedefler=servis.mark_expired_goals(date(2026,12,10))
    print("Kaçırılan hedef sayısı:",len(kacirilan_hedefler))
    # Kullanıcı hedeflerinin istatistiklerinin hesaplanması
    istatistikler=servis.get_goal_statistics("Gizem")
    print("Toplam hedef:",istatistikler["total_goals"])
    print("Hedef durumları:",istatistikler["status_counts"])
    print("Ortalama tamamlanma:",istatistikler["average_percentage"])
    # Haftalık hedef raporunun oluşturulması
    rapor=servis.weekly_report("Gizem",date(2026,12,7))
    print("Haftalık rapor:",rapor)
    # Hedef kayıtlarının dışa aktarılması
    kayitlar=servis.export_records()
    print("Dışa aktarılan hedef sayısı:",len(kayitlar))
    # Kayıtların yeni bir servis üzerinden geri yüklenmesi
    yeni_servis=GoalService.from_records(kayitlar)
    print("Geri yüklenen hedef sayısı:",len(yeni_servis.list_user_goals("Gizem")))
    # Repository içerisindeki hedeflerin listelenmesi
    print("Repository kayıt sayısı:",len(repository.list_all()))
if __name__=="__main__":
    main()
