import unittest
from datetime import date,time,datetime
from app.module_3.implementations import DailyStepGoal,SleepDurationGoal,ActiveMinutesGoal
from app.module_3.repository import GoalRepository
from app.module_3.implementations import GoalService
from app.module_2.implementations import StepMeasurement,SleepMeasurement
from app.module_1.base import WearableDeviceBase
# Günlük adım hedefinin davranışlarını kontrol eder.
class TestDailyStepGoal(unittest.TestCase):
    # Yeni hedefin başlangıç değerlerini kontrol eder.
    def test_initial_values(self):
        hedef=DailyStepGoal("H001","Gizem",8000,date(2026,11,28),0.65)
        self.assertEqual(hedef.current_value,0)
        self.assertEqual(hedef.status,"active")
        self.assertEqual(hedef.target_value,8000)
        self.assertEqual(hedef.goal_id,"H001")
    # Güncel toplam adımın önceki değere eklenmeden kaydedildiğini kontrol eder.
    def test_progress_uses_latest_total(self):
        hedef=DailyStepGoal("H001","Gizem",8000,date(2026,11,28),0.65)
        hedef.update_progress(2000)
        hedef.update_progress(3000)
        self.assertEqual(hedef.current_value,3000)
        self.assertEqual(hedef.status,"active")
    # Hedefe ulaşıldığında durumun tamamlandı olarak değiştiğini kontrol eder.
    def test_reaching_target_marks_achieved(self):
        hedef=DailyStepGoal("H001","Gizem",8000,date(2026,11,28),0.65)
        hedef.update_progress(8000)
        self.assertEqual(hedef.current_value,8000)
        self.assertEqual(hedef.status,"achieved")
    # Hedefin tamamlanma yüzdesinin doğru hesaplandığını kontrol eder.
    def test_completion_percentage(self):
        hedef=DailyStepGoal("H001","Gizem",8000,date(2026,11,28),0.65)
        hedef.update_progress(3000)
        self.assertEqual(hedef.completion_percentage(),37.5)
    # Hedef aşıldığında tamamlanma yüzdesinin 100 ile sınırlandığını kontol eder.
    def test_percentage_is_capped_at_100(self):
        hedef=DailyStepGoal("H001","Gizem",8000,date(2026,11,28),0.65)
        hedef.update_progress(9000)
        self.assertEqual(hedef.completion_percentage(),100)
        self.assertEqual(hedef.current_value,9000)
    # Hedef adım sayısının reddedildiğini ve ilerlemenin korunduğunu kontrol eder.
    def test_negative_steps_are_rejected(self):
        hedef=DailyStepGoal("H001","Gizem",8000,date(2026,11,28),0.65)
        hedef.update_progress(2000)
        with self.assertRaises(ValueError):
            hedef.update_progress(-100)
        self.assertEqual(hedef.current_value,2000)
    # Başlangıç tarihi olarak datetime nesnesinin kabul edilmediğini kontrol eder.
    def test_goal_rejects_datetime_start_date(self):
        # Hatalı tarih türü verildiğinde TypeError beklenir.
        with self.assertRaises(TypeError):
            DailyStepGoal("H100","Gizem",8000,datetime(2026, 12, 10, 14, 30),0.65)
    # Duraklatılmış hedefin güncellemmesini reddeder ve ilerlemenin korunduğunu kontrol eder.
    def test_paused_goal_rejects_update(self):
        hedef=DailyStepGoal("H001","Gizem",8000,date(2026,11,28),0.65)
        hedef.update_progress(2000)
        hedef.pause()
        with self.assertRaises(ValueError):
            hedef.update_progress(3000)
        self.assertEqual(hedef.current_value,2000)
        self.assertEqual(hedef.status,"paused")
    # Sürdürülen hedefin yeniden güncellenebildiğini kontrol eder.
    def test_resumed_goal_accepts_update(self):
        hedef=DailyStepGoal("H001","Gizem",8000,date(2026,11,28),0.65)
        hedef.pause()
        hedef.resume()
        hedef.update_progress(3000)
        self.assertEqual(hedef.current_value,3000)
        self.assertEqual(hedef.status,"active")
    # Sıfır hedef değerinin reddedildiğini kontrol eder.
    def test_zero_target_is_rejected(self):
        with self.assertRaises(ValueError):
            DailyStepGoal("H001","Gizem",0,date(2026,11,28),0.65)
# Uyku süresi hedefinin davranışlarını kontrol eder.
class TestSleepDurationGoal(unittest.TestCase):
    # Ondalıklı uyku süresinin kaydedilmesini ve yüzde hesabını kontrol eder.
    def test_decimal_sleep_progress(self):
        # Ondalıklı uyku süresinin kaydedlmesini ve yüzde hesabını kontrol eder.
        uyku_hedefi=SleepDurationGoal("H003","Gizem",8,date(2026,11,29),time(23,30))
        uyku_hedefi.update_progress(7.5)
        self.assertEqual(uyku_hedefi.current_value,7.5)
        self.assertEqual(uyku_hedefi.completion_percentage(),93.75)
        self.assertEqual(uyku_hedefi.status,"active")
    # 24 saati aşan uyku süresinin reddedildiğini ve ilerlemenin korunduğunu kontrol eder.
    def test_sleep_over_24_hours_is_rejected(self):
        uyku_hedefi=SleepDurationGoal("H003","Gizem",8,date(2026,11,29),time(23,30))
        uyku_hedefi.update_progress(7.5)
        with self.assertRaises(ValueError):
            uyku_hedefi.update_progress(25)
        self.assertEqual(uyku_hedefi.current_value,7.5)
        self.assertEqual(uyku_hedefi.status,"active")
    # Metin olarak verilen yatış saatinin reddedildiğini kontrol eder.   
    def test_string_bedtime_is_rejected(self):
        with self.assertRaises(TypeError):
            SleepDurationGoal("H003","Gizem",8,date(2026,11,29),"23:30")
# Aktif dakika hedefinin davranışlarını kontrol eder.
class TestActiveMinutes(unittest.TestCase):
    #Aktivite ilerlemesinin ve tamamlanma  yüzdesinin doğruluğunu kontrol eder.
    def test_activity_progress(self):
        aktivite_hedefi=ActiveMinutesGoal("H004","Gizem",30,date(2026,11,30),"yürüyüş")
        aktivite_hedefi.update_progress(20)
        self.assertEqual(aktivite_hedefi.current_value,20)
        self.assertEqual(aktivite_hedefi.status,"active")
        self.assertAlmostEqual(aktivite_hedefi.completion_percentage(),200/3)
    # Aktivite türünün başındaki ve sonundaki boşlukların temizlendiğini kontrol eder.
    def test_activity_type_is_trimmed(self):
          aktivite_hedefi=ActiveMinutesGoal("H004","Gizem",30,date(2026,11,30),"yürüyüş")
          self.assertEqual(aktivite_hedefi.activity_type, "yürüyüş" )
    # Yalnızca boşluk içeren aktivite türünün reddedildiğini kontrol eder.
    def test_blank_activity_type_is_rejected(self):
        with self.assertRaises(ValueError):
            ActiveMinutesGoal("H004","Gizem",30,date(2026,11,30)," ")
    # Bir günü aşan aktif sürenin reddedildiğini ve ilerlemenin korunduğunu kontrol eder.
    def test_activity_over_1440_minutes_is_rejected(self):
        aktivite_hedefi=ActiveMinutesGoal("H004","Gizem",30,date(2026,11,30),"yürüyüş")
        aktivite_hedefi.update_progress(20)
        with self.assertRaises(ValueError):
            aktivite_hedefi.update_progress(1441)
        self.assertEqual(aktivite_hedefi.current_value,20)
        self.assertEqual(aktivite_hedefi.status,"active")
# Hedef kayıtlarının yönetimini kontrol eder.
class TestGoalRepository(unittest.TestCase):
    #Eklenen hedefin kimliğiyle aynı nesne olarak bulunabildiğini kontrol eder.
    def test_add_and_get_by_id(self):
        depo=GoalRepository()
        hedef=DailyStepGoal("H001","Gizem",8000,date(2026,12,2),0.65)
        depo.add(hedef)
        self.assertIs(depo.get_by_id("H001"),hedef)
    # Aynı kimlikli ikinci hedefi reddeder ve ilk kaydı korur.
    def test_duplicate_id_is_rejected(self):
        depo=GoalRepository()
        ilk_hedef=DailyStepGoal("H001","Gizem",8000,date(2026,12,2),0.65)
        ikinci_hedef=DailyStepGoal("H001","Aleyna",5000,date(2026,12,2),0.70)
        depo.add(ilk_hedef)
        with self.assertRaises(ValueError):
            depo.add(ikinci_hedef)
        self.assertIs(depo.get_by_id("H001"),ilk_hedef)
        self.assertEqual(len(depo.list_all()),1)
    # Silinen hedefin bulunamadığını ve diğer kaydın korunduğunu kontrol eder.
    def test_remove_preserves_other_goals(self):
        depo=GoalRepository()
        ilk_hedef=DailyStepGoal("H001","Gizem",8000,date(2026,12,2),0.65)
        ikinci_hedef=DailyStepGoal("H002","Aleyna",5000,date(2026,12,2),0.70)
        depo.add(ilk_hedef)
        depo.add(ikinci_hedef)
        silinen=depo.remove("H001")
        self.assertIs(silinen,ilk_hedef)
        with self.assertRaises(KeyError):
            depo.get_by_id("H001")
        self.assertIs(depo.get_by_id("H002"),ikinci_hedef)
        self.assertEqual(len(depo.list_all()),1)
    # Kullanıcı filtresinin yalnızca ilgili kullanıcının hedeflerini döndürdüğünü kontrol eder.
    def test_fiter_by_owner(self):
        depo=GoalRepository()
        ilk_hedef=DailyStepGoal("H001","Gizem",8000,date(2026,12,2),0.65)
        ikinci_hedef=SleepDurationGoal("H002","Gizem",8,date(2026,12,2),time(23,30))
        diger_hedef=DailyStepGoal("H003","Aleyna",5000,date(2026,12,2),0.70)
        depo.add(ilk_hedef)
        depo.add(ikinci_hedef)
        depo.add(diger_hedef)
        sonuc=depo.filter_by_owner("Gizem")
        self.assertCountEqual(sonuc,[ilk_hedef,ikinci_hedef])
    # Durum filtresinin yalnızca durakatılmış hedefleri döndürdüğünü kontrol eder.
    def test_filter_by_status(self):
        depo=GoalRepository()
        aktif_hedef=DailyStepGoal("H001","Gizem",8000,date(2026,12,2,),0.65)
        duraklatilan=DailyStepGoal("H002","Aleyna",5000,date(2026,12,2),0.70)
        duraklatilan.pause()
        depo.add(aktif_hedef)
        depo.add(duraklatilan)
        sonuc=depo.filter_by_status("paused")
        self.assertEqual(sonuc,[duraklatilan])
#Hedef servisinin kayıt ve raporlama davranışlarını kontrol eder.
class TestGoalService(unittest.TestCase):
    #Servisin hedefi kaydetmesini ve tamalandı durumuna geçirmesini kontrol eder.
    def test_create_and_update_goal(self):
        depo=GoalRepository()
        servis=GoalService(depo)
        hedef=servis.create_goal("step","s001","Gizem",8000,date(2026,12,3),step_length=0.65)
        sonuc=servis.update_progress("s001",8000)
        self.assertIs(depo.get_by_id("s001"),hedef)
        self.assertIs(sonuc,hedef)
        self.assertEqual(hedef.status,"achieved")
    # Haftalık rapor oluşturulurken datetime değerinin reddedildiğini kontrol eder.
    def test_weekly_report_rejects_datetime(self):
        # Test için boş bir repository ve servis oluşturulur.
        repository = GoalRepository()
        service = GoalService(repository)
        # Haftanın başlangıcı yalnızca date türünde olmalıdır.
        with self.assertRaises(TypeError):
            service.weekly_report("Gizem",datetime(2026, 12, 10, 14, 30))
    #Haftalık raporun kullanıcı ve dönemleri dışarıda tuttuğunu kontrol eder.
    def test_weekly_report_filters_goals(self):
        servis=GoalService(GoalRepository())
        kayitlar=[("S001", "Gizem", date(2026, 12, 3)),("S002", "Gizem", date(2026, 12, 8)),("S003", "Aleyna", date(2026, 12, 3)),]
        for kimlik, kullanici, tarih in kayitlar:
            servis.create_goal( "step",kimlik,kullanici,8000,tarih,step_length=0.65)
        rapor=servis.weekly_report("Gizem",date(2026,12,1))
        self.assertEqual(rapor["total_goals"], 1)
        self.assertEqual(rapor["goals"][0]["goal_id"], "S001")
        self.assertEqual(rapor["status_counts"]["active"], 1)
    # Hedef bulunmayan haftada boş bir rapor döndürüldüğünü kontrol eder.
    def test_weekly_report_without_goals(self):
        servis=GoalService(GoalRepository())
        rapor=servis.weekly_report("Gizem",date(2026,12,1))
        self.assertEqual(rapor["week_start"],date(2026,12,1))
        self.assertEqual(rapor["week_end"],date(2026,12,7))
        self.assertEqual(rapor["total_goals"],0)
        self.assertEqual(rapor["goals"],[])
        self.assertEqual(rapor["status_counts"],{"active":0,"achieved":0,"paused":0,"missed":0})
    #Bütün hedeflerin durumları ve yüzdeleriyle raporlandığını kontrol eder.
    def test_weekly_report_includes_all_goals(self):
        servis=GoalService(GoalRepository())
        for goal_id in ("R001","R002","R003"):
            servis.create_goal("step",goal_id,"Gizem",8000,date(2026,12,3),step_length=0.65,)
        servis.update_progress("R001",8000)
        servis.pause_goal("R002")
        servis.update_progress("R003",2000)
        rapor=servis.weekly_report("Gizem",date(2026,12,1))
        self.assertEqual(rapor["total_goals"],3)
        self.assertEqual(len(rapor["goals"]),3)
        self.assertEqual(rapor["status_counts"],{"active":1,"achieved":1,"paused":1,"missed":0})
        kayitlar={kayit["goal_id"]: kayit for kayit in rapor ["goals"]}
        self.assertEqual(kayitlar["R001"]["percentage"],100)
        self.assertEqual(kayitlar["R002"]["status"],"paused")
        self.assertEqual(kayitlar["R003"]["percentage"],25)
    #Hafta sınırlarını dahil edip dönem dışındaki hedefleri dışladığını kontrol eder.
    def test_weekly_report_date_boundaries(self):
        servis=GoalService(GoalRepository())
        tarihler=[("R010",date(2026,11,30)),("R011",date(2026,12,1)),("R012",date(2026,12,7)),("R013",date(2026,12,8)),]
        for goal_id,baslangic in tarihler:
            servis.create_goal("step",goal_id,"Gizem",8000,baslangic,step_length=0.65,)
        rapor=servis.weekly_report("Gizem",date(2026,12,1))
        kimlikler=[kayit["goal_id"] for kayit in rapor["goals"]]
        self.assertCountEqual(kimlikler,["R011","R012"])
        self.assertEqual(rapor["total_goals"],2)
        self.assertEqual(rapor["status_counts"]["active"],2)
    #Tarih türünde olmayan hafta başlangıçlarının rededildiğini kontrol eder.
    def test_weekly_report_rejects_invalid_dates(self):
        servis=GoalService(GoalRepository())
        for gecersiz in ("2026-12-01",2026,None,True):
            with self.subTest(week_start=gecersiz):
                with self.assertRaises(TypeError):
                    servis.weekly_report("Gizem",gecersiz)
    # Duraklatılmış hedefin ilerlemesini ve depodaki kaydını koruduğunu kontrol eder.
    def test_service_pause_preserves_progress(self):
        servis=GoalService(GoalRepository())
        hedef=servis.create_goal("step","S010","Gizem",8000,date(2026,12,5),step_length=0.65)
        servis.update_progress("S010",2000)
        sonuc=servis.pause_goal("S010")
        self.assertIs(sonuc,hedef)
        self.assertEqual(hedef.status,"paused")
        with self.assertRaises(ValueError):
            servis.update_progress("S010",3000)
        self.assertEqual(hedef.current_value,2000)
        self.assertIs(servis.get_goal("S010"),hedef)
    #Sürdürülen uyku hedefinin yeniden güncellenebildiğini kontrol eder.
    def test_service_resume_allows_update(self):
        servis=GoalService(GoalRepository())
        hedef=servis.create_goal("sleep","S011","Gizem",8,date(2026,12,5),bedtime=time(23,30),)
        servis.update_progress("S011",6)
        servis.pause_goal("S011")
        sonuc=servis.resume_goal("S011")
        self.assertIs(sonuc,hedef)
        self.assertEqual(hedef.current_value,6)
        self.assertEqual(hedef.status,"active")
        servis.update_progress("S011",8)
        self.assertEqual(hedef.current_value,8)
        self.assertEqual(hedef.status,"achieved")
    #Silinen hedefin kullanıcı listesinden ve haftalık rapordan çıktığını kontrol eder.
    def test_service_remove_updates_lists_and_report(self):
        servis=GoalService(GoalRepository())
        for goal_id in ("S012","S013",):
            servis.create_goal("step",goal_id,"Gizem",8000,date(2026,12,5),step_length=0.65)
        hedef=servis.get_goal("S012")
        silinen=servis.remove_goal("S012")
        self.assertIs(silinen,hedef)
        with self.assertRaises(KeyError):
            servis.get_goal("S012")
        kalan=servis.get_goal("S013")
        self.assertEqual(servis.list_user_goals("Gizem"),[kalan])
        rapor=servis.weekly_report("Gizem",date(2026,12,1))
        self.assertEqual(rapor["total_goals"],1)
        self.assertEqual(rapor["goals"][0]["goal_id"],"S013")
        self.assertEqual(rapor["status_counts"]["active"],1)
    # Tamamlanan hedefin duraklatılmadığını ve sürdürülemediğini konrtol eder.
    def test_service_rejects_chabges_to_achieved_status(self):
        servis=GoalService(GoalRepository())
        hedef=servis.create_goal("activity","S014","Gizem",30,date(2026,12,5),activity_type="yürüyüş")
        servis.update_progress("S014",30)
        with self.assertRaises(ValueError):
            servis.pause_goal("S014")
        with self.assertRaises(ValueError):
            servis.resume_goal("S014")
        self.assertEqual(hedef.status,"achieved")
        self.assertEqual(hedef.current_value,30)
    # Farklı hedef türlerinin ilerleme ve durumlarıyla geri oluşturulduğunu kontrol eder.
    def test_export_and_restore_different_goal_types(self):
        servis=GoalService(GoalRepository())
        adim=servis.create_goal("step","T001","Gizem",8000,date(2026,12,6),step_length=0.65,)
        uyku=servis.create_goal("sleep","T002","Gizem",8,date(2026,12,6),bedtime=time(23,30),)
        aktivite=servis.create_goal("activity","T003","Aleyna",30,date(2026,12,6),activity_type="yürüyüş")
        servis.update_progress("T001",8000)
        servis.update_progress("T002",7.5)
        servis.pause_goal("T002")
        servis.update_progress("T003",20)
        kayitlar=servis.export_records()
        yeni=GoalService.from_records(kayitlar)
        for hedef in (adim,uyku,aktivite):
            with self.subTest(goal_id=hedef.goal_id):
                kopya=yeni.get_goal(hedef.goal_id)
                self.assertIsNot(kopya,hedef)
                self.assertIs(type(kopya),type(hedef))
                self.assertEqual(GoalService.goal_to_dict(kopya),GoalService.goal_to_dict(hedef),)
        self.assertEqual(yeni.get_goal("T002").bedtime,time(23,30))
        yeni.resume_goal("T002")
        yeni.update_progress("T002",8)
        self.assertEqual(uyku.current_value,7.5)
        self.assertEqual(uyku.status,"paused")
    #Dışarı verilen kayıtların değiştirilmesinin asıl hedefi etkilemediğini kontrol eder
    def test_exported_records_are_indepented(self):
        servis=GoalService(GoalRepository())
        hedef=servis.create_goal("activity","T004","Gizem",30,date(2026,12,6),activity_type="yürüyüş")
        kayitlar=servis.export_records()
        kayitlar[0]["owner_name"]="Aleyna"
        kayitlar[0]["details"]["activity_type"]="koşu"
        self.assertEqual(hedef.owner_name,"Gizem")
        self.assertEqual(hedef.activity_type,"yürüyüş")
    # Aynı kimlikli kayıtların içe aktarımda reddedildiğini kontrol eder.
    def test_import_rejects_duplicate_ids(self):
        hedef=DailyStepGoal("T005","Gizem",8000,date(2026,12,6),0.65,)
        kayit=GoalService.goal_to_dict(hedef)
        with self.assertRaises(ValueError):
            GoalService.from_records([kayit,kayit])
    # İlerlemeyle uyuşmayan tamamlama durumunun reddedildiğini kontrol eder.
    def test_import_rejects_inconsistent_status(self):
        hedef=DailyStepGoal("T006","Gizem",8000,date(2026,12,6),0.65,)
        kayit=GoalService.goal_to_dict(hedef)
        kayit["status"]="achieved"
        with self.assertRaises(ValueError):
            GoalService.goal_from_dict(kayit)
     # Süresi geçen aktif hedeflerin missed durumuna geçtiğini kontrol eder.
    def test_mark_expired_goals_only_marks_overdue_incomplete_active_goals(self):
        servis=GoalService(GoalRepository())
        gecmis=servis.create_goal("step","M001","Gizem",8000,date(2026,12,6),step_length=0.65)
        bugun=servis.create_goal("step","M002","Gizem",8000,date(2026,12,8),step_length=0.65)
        tamamlanan=servis.create_goal("step","M003","Gizem",8000,date(2026,12,6),step_length=0.65)
        duraklatilan=servis.create_goal("step","M004","Gizem",8000,date(2026,12,6),step_length=0.65)
        servis.update_progress("M003",8000)
        servis.pause_goal("M004")
        sonuc=servis.mark_expired_goals(date(2026,12,8))
        self.assertEqual([goal.goal_id for goal in sonuc],["M001"])
        self.assertEqual(gecmis.status,"missed")
        self.assertEqual(bugun.status,"active")
        self.assertEqual(tamamlanan.status,"achieved")
        self.assertEqual(duraklatilan.status,"paused")
    # Kontrol tarihinin geçerli bir date nesnesi olmasını zorunlu kılar.
    def test_mark_expired_goals_rejects_invalid_date(self):
        servis=GoalService(GoalRepository())
        with self.assertRaises(TypeError):
            servis.mark_expired_goals("2026-12-08")
    # Kaçırılmış hedefin dışa ve içe aktarma sırasında korunduğunu kontrol eder.
    def test_export_and_restore_missed_goal(self):
        servis=GoalService(GoalRepository())
        hedef=servis.create_goal("step","M005","Gizem",8000,date(2026,12,6),step_length=0.65)
        servis.update_progress("M005",2000)
        servis.mark_expired_goals(date(2026,12,8))
        kayitlar=servis.export_records()
        yeni=GoalService.from_records(kayitlar)
        kopya=yeni.get_goal("M005")
        self.assertEqual(kopya.status,"missed")
        self.assertEqual(kopya.current_value,2000)
        self.assertEqual(kopya.status,hedef.status)
    # Tamamlanmış bir hedefin missed olarak içe aktarılmasını reddeder.
    def test_import_rejects_completed_goal_as_missed(self):
        hedef=DailyStepGoal("M006","Gizem",8000,date(2026,12,6),0.65)
        kayit=GoalService.goal_to_dict(hedef)
        kayit["current_value"]=8000
        kayit["status"]="missed"
        with self.assertRaises(ValueError):
            GoalService.goal_from_dict(kayit)
# Entegrasyon testleri için örnek cihaz sınıfı
class IntegrationTestDevice(WearableDeviceBase):
    def get_info(self):
        return f"{self.model} - {self.device_id}"
    def estimated_usage_hours(self):
        return self.battery_level / 10
# Ölçüm ve hedef arasındaki entegrasyonu kontrol eder.
class TestGoalMeasurementIntegration(unittest.TestCase):
    def setUp(self):
        self.servis = GoalService(GoalRepository())
        self.device = IntegrationTestDevice("D001", "Gizem", "Test cihazı", 80, "paired" )
        self.hedef = self.servis.create_goal("step", "I001", "Gizem", 8000,date(2026, 12, 7),step_length=0.65 )
    def make_step_measurement(self, value=3000):
        measurement = StepMeasurement("M001", "D001", value,datetime(2026, 12, 7, 12))
        measurement.mark_validated()
        return measurement
    # Ayrı yürüyüşlerin günlük toplamının hedefi tamamladığını kontrol eder.
    def test_daily_steps_sum_separate_walks(self):
        ilk = StepMeasurement("Y001", "D001", 3000, datetime(2026, 12, 7, 10))
        ikinci = StepMeasurement("Y002", "D001", 5000, datetime(2026, 12, 7, 18))
        ilk.mark_validated()
        ikinci.mark_validated()
        sonuc = self.servis.update_daily_steps("I001", [ilk, ikinci], self.device )
        self.assertIs(sonuc, self.hedef)
        self.assertEqual(self.hedef.current_value, 8000)
        self.assertEqual(self.hedef.status, "achieved")
    # Yinelenen kayıtların toplamı artırmadığını kontrol eder.
    def test_daily_steps_do_not_count_duplicates(self):
        measurement = self.make_step_measurement(3000)
        self.servis.update_daily_steps("I001", [measurement, measurement], self.device)
        self.assertEqual(self.hedef.current_value, 3000)
        self.servis.update_daily_steps("I001", [measurement], self.device)
        self.assertEqual(self.hedef.current_value, 3000)
        self.assertEqual(self.hedef.status, "active")
        # Tamamlanmış adım hedefine yeni ölçüm geldiğinde durumun korunmasını kontrol eder.
    def test_achieved_step_goal_ignores_new_measurements(self):
        # İlk ölçümle 8000 adımlık hedef tamamlanır.
        ilk = StepMeasurement("Y020", "D001", 8000,datetime(2026, 12, 7, 12))
        ilk.mark_validated()
        self.servis.update_daily_steps("I001", [ilk], self.device)
        # Hedefin tamamlandığı doğrulanır.
        self.assertEqual(self.hedef.status, "achieved")
        self.assertEqual(self.hedef.current_value, 8000)
        # Hedef tamamlandıktan sonra yeni bir ölçüm gönderilir.
        yeni = StepMeasurement("Y021", "D001", 1000,datetime(2026, 12, 7, 18))
        yeni.mark_validated()
        sonuc = self.servis.update_daily_steps("I001", [ilk, yeni], self.device)
        # Tamamlanmış hedefin durumu ve ilerlemesi değişmemelidir.
        self.assertIs(sonuc, self.hedef)
        self.assertEqual(self.hedef.status, "achieved")
        self.assertEqual(self.hedef.current_value, 8000)
    # Başka günün ve ham ölçümlerin toplama katılmadığını kontrol eder.
    def test_daily_steps_ignore_other_dates_and_raw_records(self):
        gecerli = self.make_step_measurement(3000)
        eski = StepMeasurement( "Y003", "D001", 4000, datetime(2026, 12, 6, 18))
        eski.mark_validated()
        ham = StepMeasurement( "Y004", "D001", 2000, datetime(2026, 12, 7, 19))
        self.servis.update_daily_steps( "I001", [gecerli, eski, ham], self.device)
        self.assertEqual(self.hedef.current_value, 3000)
        self.assertEqual(self.hedef.status, "active")
    # Aynı kimliğin farklı verilerle kullanılmasını reddeder.
    def test_daily_steps_reject_conflicting_measurement_ids(self):
        self.servis.update_progress("I001", 1000)
        ilk = StepMeasurement("Y005", "D001", 3000, datetime(2026, 12, 7, 10))
        ikinci = StepMeasurement("Y005", "D001", 5000, datetime(2026, 12, 7, 18) )
        ilk.mark_validated()
        ikinci.mark_validated()
        with self.assertRaises(ValueError):
            self.servis.update_daily_steps("I001", [ilk, ikinci], self.device)
        self.assertEqual(self.hedef.current_value, 1000)
        self.assertEqual(self.hedef.status, "active")
# Uyku ölçümleri ile uyku hedefi arasındaki entegrasyonu kontrol eder.
class TestSleepMeasurementIntegration(unittest.TestCase):
    def setUp(self):
        self.servis=GoalService(GoalRepository())
        self.device=IntegrationTestDevice("D001","Gizem","Test cihazı",80,"paired")
        self.hedef=self.servis.create_goal("sleep","I002","Gizem",8,date(2026,12,7),bedtime=time(23,30))
    def make_sleep_measurement(self,measurement_id,value,stage,day=7):
        measurement=SleepMeasurement(measurement_id,"D001",value,datetime(2026,12,day,22),sleep_stage=stage)
        measurement.mark_validated()
        return measurement
    #Farklı uyku evrelerinin toplandıını ve uyanık sürenin çıkarıldığını kontrol eder.
    def test_sleep_stages_are_summed(self):
        measurements=[
            self.make_sleep_measurement("U001",2,"deep"),
            self.make_sleep_measurement("U002",3,"light"),
            self.make_sleep_measurement("U003",2,"rem"),
            self.make_sleep_measurement("U004",0.5,"awake")]
        self.servis.update_sleep_duration("I002",measurements,self.device)
        self.assertEqual(self.hedef.current_value,7)
        self.assertEqual(self.hedef.status,"active")
    #Aynı uyku ölçümünün iki kez sayılmadığını kontrol eder.
    def test_sleep_measurements_do_not_count_duplicates(self):
        measurement=self.make_sleep_measurement("U005",2,"deep")
        self.servis.update_sleep_duration("I002",[measurement,measurement],self.device)
        self.assertEqual(self.hedef.current_value,2)
        # Tamamlanmış uyku hedefine yeni ölçüm geldiğinde durumun korunmasını kontrol eder.
    def test_achieved_sleep_goal_ignores_new_measurements(self):
        # İlk ölçümlerle 8 saatlik uyku hedefi tamamlanır.
        ilk_olcumler = [self.make_sleep_measurement("U020", 3, "deep"),self.make_sleep_measurement("U021", 3, "light"),self.make_sleep_measurement("U022", 2, "rem")]
        self.servis.update_sleep_duration("I002", ilk_olcumler, self.device)
        self.assertEqual(self.hedef.status, "achieved")
        self.assertEqual(self.hedef.current_value, 8)
        # Hedef tamamlandıktan sonra yeni bir uyku ölçümü gelir.
        yeni = self.make_sleep_measurement("U023", 1, "deep" )
        sonuc = self.servis.update_sleep_duration("I002", ilk_olcumler + [yeni], self.device)
        # Hedef tamamlanmış olarak kalmalıdır.
        self.assertIs(sonuc, self.hedef)
        self.assertEqual(self.hedef.status, "achieved")
        self.assertEqual(self.hedef.current_value, 8)
    #Başka tarihteki ve doğrulanmamış kayıtların hesaba katılmadığını kontrol eder.
    def test_sleep_ignores_other_dates_and_raw_records(self):
        valid=self.make_sleep_measurement("U006",2,"deep")
        old=self.make_sleep_measurement("U007",3,"light",day=6)
        raw=SleepMeasurement("U008","D001",4,datetime(2026,12,7,22),sleep_stage="rem")
        self.servis.update_sleep_duration("I002",[valid,old,raw],self.device)
        self.assertEqual(self.hedef.current_value,2)
    #Aynı ölçüm kimliğinin farklı verilerle kullanılmasını reddeder.
    def test_sleep_rejects_conflicting_measurement_ids(self):
        self.servis.update_progress("I002",1)
        first=self.make_sleep_measurement("U009",2,"deep")
        second=self.make_sleep_measurement("U009",3,"light")
        with self.assertRaises(ValueError):
            self.servis.update_sleep_duration("I002",[first,second],self.device)
        self.assertEqual(self.hedef.current_value, 1)
    #Toplam uyku süresi hedefe ulaştığında hedefin tamamlandığını kontrol eder.
    def test_sleep_target_is_achieved(self):
        measurements=[
            self.make_sleep_measurement("U010",2,"deep"),
            self.make_sleep_measurement("U0011",3,"light"),
            self.make_sleep_measurement("U012",3,"rem")]
        self.servis.update_sleep_duration("I002",measurements,self.device)
        self.assertEqual(self.hedef.current_value,8)
        self.assertEqual(self.hedef.status,"achieved")
    #Başka bir cihaza ait uyku kaydının rededildiğini kontrol eder.
    def test_sleep_rejects_wrong_device_measurement(self):
        measurement=SleepMeasurement("U013","D002",2,datetime(2026,12,7,22),sleep_stage="deep")
        measurement.mark_validated()
        with self.assertRaises(ValueError):
            self.servis.update_sleep_duration("I002",[measurement],self.device)
        self.assertEqual(self.hedef.current_value,0)
    #Duraklatılmış uyku hedefinin güncellenmediğini kontrol eder.
    def test_sleep_paused_goal_rejects_update(self):
        self.servis.pause_goal("I002")
        measurement=self.make_sleep_measurement("U014",2,"deep")
        with self.assertRaises(ValueError):
            self.servis.update_sleep_duration("I002",[measurement],self.device)
        self.assertEqual(self.hedef.current_value,0)
        self.assertEqual(self.hedef.status,"paused")
    # Toplam uyku süresinin 24 saati aşmasının reddedildiğini kontrol eder.
    def test_sleep_total_over_24_hours_is_rejected(self):
        measurements=[
            self.make_sleep_measurement("U015",13,"deep"),
            self.make_sleep_measurement("U016",12,"light")]
        with self.assertRaises(ValueError):
            self.servis.update_sleep_duration("I002",measurements,self.device)
        self.assertEqual(self.hedef.current_value,0)
    #Adım hedefinin uyku entegrasyonunda kullanılmasını reddeder.
    def test_sleep_rejects_wrong_goal_type(self):
        self.servis.create_goal("step","I003","Gizem",8000,date(2026,12,7),step_length=0.65)
        with self.assertRaises(TypeError):
            self.servis.update_sleep_duration("I003",[],self.device)
# Ek hedef servisi metotlarının davranışlarını kontrol eder.
class TestAdditionalGoalServiceMethods(unittest.TestCase):
    # Test kullanıcısı için hedef servisini hazırlar.
    def setUp(self):
        self.repository = GoalRepository()
        self.service = GoalService(self.repository)
        self.goal1 = DailyStepGoal("G101", "Ali", 10000, date.today(), 0.65)
        self.goal2 = DailyStepGoal("G102", "Ali", 5000, date.today(), 0.65)
        self.goal1.update_progress(9000)
        self.goal2.update_progress(2000)
        self.repository.add(self.goal1)
        self.repository.add(self.goal2)
    # Tamamlanma yüzdesi sınırının üzerindeki hedefleri listeler.
    def test_get_goals_above_percentage(self):
        result = self.service.get_goals_above_percentage("Ali", 80)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].goal_id, "G101")
    # Geçersiz yüzde değerini reddeder.
    def test_get_goals_above_percentage_invalid(self):
        with self.assertRaises(ValueError):
            self.service.get_goals_above_percentage("Ali", 101)
    # Hedef listesinden servis oluşturur.
    def test_from_goals(self):
        service = GoalService.from_goals([self.goal1, self.goal2])
        self.assertEqual(len(service._repository.list_all()), 2)
    # Liste veya tuple dışındaki girdileri reddeder.
    def test_from_goals_invalid_input(self):
        with self.assertRaises(TypeError):
            GoalService.from_goals("invalid")
# Hedef istatistiklerinin hesaplanmasını kontrol eder.
class TestGoalStatistics(unittest.TestCase):
    # İstatistik testleri için hedef servisini hazırlar.
    def setUp(self):
        self.repository = GoalRepository()
        self.service = GoalService(self.repository)
        self.step_goal = DailyStepGoal(
            "ST001", "Gizem", 10000, date(2026, 12, 8), 0.65)
        self.sleep_goal = SleepDurationGoal(
            "ST002", "Gizem", 8, date(2026, 12, 8), time(23, 30))
        self.activity_goal = ActiveMinutesGoal(
            "ST003", "Gizem", 30, date(2026, 12, 8), "yürüyüş")
        self.other_goal = DailyStepGoal(
            "ST004", "Aleyna", 8000, date(2026, 12, 8), 0.65)
        self.step_goal.update_progress(5000)
        self.sleep_goal.update_progress(8)
        self.activity_goal.update_progress(15)
        self.repository.add(self.step_goal)
        self.repository.add(self.sleep_goal)
        self.repository.add(self.activity_goal)
        self.repository.add(self.other_goal)
    # Kullanıcının toplam hedef sayısını doğru hesaplar.
    def test_statistics_total_goals(self):
        result = self.service.get_goal_statistics("Gizem")
        self.assertEqual(result["total_goals"], 3)
    # Hedeflerin durum sayılarını doğru hesaplar.
    def test_statistics_status_counts(self):
        paused_goal = DailyStepGoal("ST005", "Gizem", 10000, date(2026, 12, 8), 0.65)
        paused_goal.update_progress(3000)
        paused_goal.pause()
        self.repository.add(paused_goal)
        result = self.service.get_goal_statistics("Gizem")
        self.assertEqual(result["status_counts"]["active"], 2)
        self.assertEqual(result["status_counts"]["achieved"], 1)
        self.assertEqual(result["status_counts"]["paused"], 1)
        self.assertEqual(result["status_counts"]["missed"], 0)
    # Ortalama tamamlanma yüzdesini doğru hesaplar.
    def test_statistics_average_percentage(self):
        result = self.service.get_goal_statistics("Gizem")
        expected = (50 + 100 + 50) / 3
        self.assertEqual(
            result["average_percentage"],
            round(expected, 2))
    # Başka kullanıcıların hedeflerinin hesaba katılmadığını kontrol eder.
    def test_statistics_excludes_other_users(self):
        result = self.service.get_goal_statistics("Gizem")
        self.assertEqual(result["total_goals"], 3)
        self.assertNotEqual(result["owner_name"], "Aleyna")
    # Hedefi olmayan kullanıcı için boş istatistik döndürür.
    def test_statistics_without_goals(self):
        result = self.service.get_goal_statistics("Mehmet")
        self.assertEqual(result["total_goals"], 0)
        self.assertEqual(result["average_percentage"], 0)
        self.assertEqual(
            result["status_counts"],
            {"active": 0,"achieved": 0,"paused": 0,"missed": 0})
    # Metin olmayan kullanıcı adını reddeder.
    def test_statistics_rejects_non_string_owner(self):
        with self.assertRaises(TypeError):
            self.service.get_goal_statistics(123)
    # Boş kullanıcı adını reddeder.
    def test_statistics_rejects_empty_owner(self):
        with self.assertRaises(ValueError):
            self.service.get_goal_statistics("   ")
    # Başındaki ve sonundaki boşlukları temizleyerek arama yapar.
    def test_statistics_strips_owner_name(self):
        result = self.service.get_goal_statistics(" Gizem ")
        self.assertEqual(result["owner_name"], "Gizem")
        self.assertEqual(result["total_goals"], 3)
    