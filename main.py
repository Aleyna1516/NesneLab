from datetime import date, time, timedelta
from app.module_3.implementations import GoalService
from app.module_3.repository import GoalRepository
def main():
    print("=" * 60)
    print("MODUL 3 - HEDEF YONETIMI")
    print("=" * 60)
    # Hedef deposu ve servisi oluşturulur.
    hedef_deposu = GoalRepository()
    hedef_servisi = GoalService(hedef_deposu)
    # 1. Günlük adım hedefi oluşturulur.
    adim_hedefi = hedef_servisi.create_goal("step","H001","Gizem",10000,date.today(),step_length=0.75)
    # 2. Uyku süresi hedefi oluşturulur.
    uyku_hedefi = hedef_servisi.create_goal("sleep","H002","Gizem",8,date.today(),bedtime=time(23, 0) )
    # 3. Aktif dakika hedefi oluşturulur.
    aktivite_hedefi = hedef_servisi.create_goal("activity","H003","Gizem",60,date.today(), activity_type="walking")
    print("\nOLUSTURULAN HEDEFLER")
    for hedef in hedef_servisi.list_user_goals("Gizem"):
        print(hedef.get_summary())
    # Hedef ilerlemeleri güncellenir.
    hedef_servisi.update_progress("H001", 8500)
    hedef_servisi.update_progress("H002", 8)
    hedef_servisi.update_progress("H003", 30)
    print("\nGUNCEL HEDEF DURUMLARI")
    for hedef in hedef_servisi.list_user_goals("Gizem"):
        print(hedef.get_summary(),"- Durum:", hedef.status, "- Tamamlanma:", hedef.completion_percentage(), "%")
    # Hedef duraklatma ve devam ettirme işlemleri.
    hedef_servisi.pause_goal("H003")
    print("\nAktivite hedefi duraklatildi:", aktivite_hedefi.status)
    hedef_servisi.resume_goal("H003")
    print("Aktivite hedefi devam ettirildi:", aktivite_hedefi.status)
    # Hedef istatistikleri oluşturulur.
    istatistikler = hedef_servisi.get_goal_statistics("Gizem")
    print("\nHEDEF ISTATISTIKLERI")
    print(istatistikler)
    # Haftalık rapor oluşturulur.
    haftalik_rapor = hedef_servisi.weekly_report("Gizem",date.today())
    print("\nHAFTALIK RAPOR")
    print(haftalik_rapor)
    # Hedefler dışa aktarılır ve tekrar yüklenir.
    kayitlar = hedef_servisi.export_records()
    yeni_servis = GoalService.from_records(kayitlar)
    print("\nVERI AKTARIMI")
    print("Aktarilan hedef sayisi:", len(yeni_servis.list_user_goals("Gizem")))
    print("\n" + "=" * 60)
    print("MODUL 3 BASARIYLA TAMAMLANDI")
    print("=" * 60)
if __name__ == "__main__":
    main()
