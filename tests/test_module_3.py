import unittest
from datetime import date,time
from app.module_3.implementations import DailyStepGoal,SleepDurationGoal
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
            


