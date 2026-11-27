from datetime import date
from .implementations import DailyStepGoal
# Günlük adım hedefinin kullanımını gösterir.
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
if __name__=="__main__":
    main()