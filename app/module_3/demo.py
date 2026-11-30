from datetime import date,time
from .implementations import DailyStepGoal,SleepDurationGoal,ActiveMinutesGoal
# Günlük adım ve uyku hedeflerinin kullanımını gösterir.
def main():
    hedef=DailyStepGoal("H001","Gizem",8000,date(2026,11,27),0.65)
    print(hedef.get_summary())
    hedef.update_progress(3000)
    print(hedef.get_summary())
    print(hedef.completion_percentage())
    hedef.update_progress(8500)
    print(hedef.get_summary())
    print(hedef.completion_percentage())
    print(hedef.status)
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
    uyku_hedefi=SleepDurationGoal("H003","Gizem",8,date(2026,11,29),time(23,30))
    uyku_hedefi.update_progress(7.5)
    print(uyku_hedefi.get_summary())
    print(uyku_hedefi.completion_percentage())
    aktivite_hedefi=ActiveMinutesGoal("H004","Gizem",30,date(2026,11,30),"yürüyüş")
    aktivite_hedefi.update_progress(20)
    print(aktivite_hedefi.get_summary())
    print(aktivite_hedefi.completion_percentage())
if __name__=="__main__":
    main()
