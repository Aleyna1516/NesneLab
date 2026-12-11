import unittest
from datetime import datetime
from app.module_4.base import AlertBase
from app.module_4.implementations import BatteryAlert,GoalReminderAlert,AbnormalValueAlert
from app.module_4.repository import AlertRepository , AlertService,AlertController
from app.module_1.implementations import SmartWatch
from app.module_2.implementations import HeartRateMeasurement
from app.module_3.implementations import DailyStepGoal
from datetime import date

# Uyarı nesnelerinin oluşturulmasını ve özelliklerini test eder.
class TestAlertCreation (unittest.TestCase):
    # Batarya uyarısının doğru özelliklerle oluşturulduğunu test eder.
    def test_battery_alert_creation(self):
        alert=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
        self.assertEqual(alert.alert_id,1)
        self.assertEqual(alert.owner_name,"Ayşe")
        self.assertEqual(alert.priority,"High")
        self.assertEqual(alert.message,"Pil seviyesi düşük")
        self.assertEqual(alert.created_at,datetime(2026,12,1))
        self.assertEqual(alert.status,"New")
        self.assertEqual(alert.device_id,"101")
    # Hedef uyarısının doğru özelliklerle oluşturulduğunu test eder.
    def test_goal_reminder_alert_creation(self):
        alert=GoalReminderAlert(2,"Ecrin","Hedef tamamlandı","Medium",datetime(2026,12,1),"New","H001")
        self.assertEqual(alert.alert_id,2)
        self.assertEqual(alert.owner_name,"Ecrin")
        self.assertEqual(alert.priority,"Medium")
        self.assertEqual(alert.message,"Hedef tamamlandı")
        self.assertEqual(alert.created_at,datetime(2026,12,1))
        self.assertEqual(alert.status,"New")
        self.assertEqual(alert.goal_id,"H001")
    # Anormal değer uyarısının doğru özelliklerle oluşturulduğunu test eder.
    def test_abnormal_value_alert_creation(self):
        alert=AbnormalValueAlert(3,"Yıldız","Olağan dışı ölçüm.","High",datetime(2026,12,1),"New","Nabız",185)
        self.assertEqual(alert.alert_id,3)
        self.assertEqual(alert.owner_name,"Yıldız")
        self.assertEqual(alert.priority,"High")
        self.assertEqual(alert.message,"Olağan dışı ölçüm.")
        self.assertEqual(alert.created_at,datetime(2026,12,1))
        self.assertEqual(alert.status,"New")
        self.assertEqual(alert.measurement_type,"Nabız")
        self.assertEqual(alert.measured_value,185)

    # Geçersiz uyarı kimliğiyle nesne oluşturulmasını engellediğini test eder.
    def test_invaild_alert_id(self):
        with self.assertRaises(ValueError):
            alert=BatteryAlert(-1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
    # Boş kullanıcı adıyla uyarı oluşturulmasını engellediğini test eder.
    def test_invaild_owner_name(self):
        with self.assertRaises(ValueError):
            alert=BatteryAlert(1,"","Pil seviyesi düşük.","High",datetime(2026,12,1),"New","101") 
    # Boş mesajla uyarı oluşturulmasını engellediğini test eder.
    def test_invaild_message(self):
        with self.assertRaises(ValueError):
            alert=BatteryAlert(1,"Ayşe","","High",datetime(2026,12,1),"New","101")
    # Geçersiz öncelik seviyesiyle uyarı oluşturulmasını engellediğini test eder.
    def test_invaild_priority(self):
        with self.assertRaises(ValueError):
            alert=BatteryAlert(1,"Ayşe","Pil seviyesi düşük.","",datetime(2026,12,1),"New","101")
    # Geçersiz durumla uyarı oluşturulmasını engellediğini test eder.
    def test_invaild_status(self):
        with self.assertRaises(ValueError):
            alert=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"","101")
    # Gelecek tarihli uyarı oluşturulmasını engellediğini test eder.
    def test_invaild_created_at(self):
        with self.assertRaises(ValueError):
            alert=BatteryAlert(1,"Ayşe","Pil seviyesi düşük.","High",datetime(2199,12,1),"New","101")
    # Geçersiz cihaz kimliğiyle batarya uyarısı oluşturulmasını engellediğini test eder.
    def test_invaild_device_id(self):
        with self.assertRaises(ValueError):
            alert=BatteryAlert(1,"Ayşe","Pil seviyesi düşük.","High",datetime(2026,12,1),"New","")
    # Boş hedef kimliğiyle hedef uyarısı oluşturulmasını engellediğini test eder.
    def test_invaild_goal_id(self):
        with self.assertRaises(ValueError):
            alert=GoalReminderAlert(2,"Ecrin","Hedef tamamlandı.","Medium",datetime(2026,12,1),"New","")
    # Boş ölçüm türüyle anormal değer uyarısı oluşturulmasını engellediğini test eder.
    def test_invaild_measurement_type(self):
        with self.assertRaises(ValueError):
            alert=AbnormalValueAlert(3,"Yıldız","Olağan dışı ölçüm","High",datetime(2026,12,1),"New","",185)
    # Sayısal olmayan ölçüm değerinin kabul edilmediğini test eder.
    def test_invaild_measure_value(self):
        with self.assertRaises(ValueError):
            alert=AbnormalValueAlert(3,"Yıldız","Olağan dışı ölçüm","High",datetime(2026,12,1),"New","Nabız","185")
# Uyarı deposunun kayıt, silme, arama ve filtreleme işlemlerini test eder.
class TestAlertRepository(unittest.TestCase):
    # Uyarının depoya başarıyla eklendiğini test eder.
    def test_add_alert(self):
        repository=AlertRepository()
        alert=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
        repository.add_alert(alert)
        alerts=repository.get_all_alerts()
        self.assertEqual(len(alerts),1)
        self.assertIn(alert,alerts)
    # Aynı kimliğe sahip iki uyarının depoya eklenmesini engellediğini test eder.
    def test_duplicate_alert_id(self):
        repository=AlertRepository()
        alert1=BatteryAlert(1,"Ayşe","Pil seviyesi düşük.","High",datetime(2026,12,1),"New","101")
        alert2=GoalReminderAlert(1,"Yıldız","Hedef tamamlandı","Medium",datetime(2026,12,1),"New","H001")
        repository.add_alert(alert1)
        with self.assertRaises(ValueError):
            repository.add_alert(alert2)
    # Uyarının kimlik numarasına göre doğru şekilde bulunduğunu test eder.
    def test_get_by_id(self):
        repository=AlertRepository()
        alert1=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
        alert2=GoalReminderAlert(2,"Ecrin","Hedef tamamlandı","Medium",datetime(2026,12,1),"New","H001")
        repository.add_alert(alert1)
        repository.add_alert(alert2)
        found_alert=repository.get_by_id(2)
        self.assertEqual(found_alert,alert2)
    # Depoda bulunmayan kimlik numarasıyla arama yapıldığında hata oluştuğunu test eder.
    def test_get_by_invaild_id(self):
        repository=AlertRepository()
        alert=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
        repository.add_alert(alert)
        with self.assertRaises(ValueError):
            repository.get_by_id(99)
    # Uyarının depodan başarıyla silindiğini test eder.
    def test_delete_alert(self):
        repository=AlertRepository()
        alert1=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
        alert2=GoalReminderAlert(2,"Ecrin","Hedef tamamlandı","Medium",datetime(2026,12,1),"New","H001")
        repository.add_alert(alert1)
        repository.add_alert(alert2)
        repository.delete_alert(alert1.alert_id)
        remaining_alert=repository.get_all_alerts() #kalan uyarılar=remaining_alerts
        self.assertEqual(len(remaining_alert),1)
        self.assertNotIn(alert1,remaining_alert)
    # Depoda bulunmayan bir uyarı silinmek istendiğinde hata oluştuğunu test eder.
    def test_delete_nonexistent_alert(self):
        repository=AlertRepository()
        alert=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
        repository.add_alert(alert)
        with self.assertRaises(ValueError):
            repository.delete_alert(99)
    # Kullanıcı adına göre uyarıların doğru filtrelendiğini test eder.
    def test_get_by_user(self):
        repository=AlertRepository()
        alert1=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
        alert2=GoalReminderAlert(2,"Ecrin","Hedef tamamlandı","Medium",datetime(2026,12,1),"New","H001")
        alert3=AbnormalValueAlert(3,"Ayşe","Olağan dışı ölçümler","Critical",datetime(2026,12,1),"New","Nabız",185)
        repository.add_alert(alert1)
        repository.add_alert(alert2)
        repository.add_alert(alert3)
        user_alerts=repository.get_by_user("Ayşe")
        self.assertEqual(len(user_alerts),2)
        self.assertIn(alert1,user_alerts)
        self.assertIn(alert3,user_alerts)
        self.assertNotIn(alert2,user_alerts)
    # Öncelik seviyesine göre uyarıların doğru filtrelendiğini test eder.
    def test_get_by_priority(self):
        repository=AlertRepository()
        alert1=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
        alert2=GoalReminderAlert(2,"Ecrin","Hedef tamamlandı","Medium",datetime(2026,12,1),"New","H001")
        alert3=AbnormalValueAlert(3,"Yıldız","Olağan dışı ölçümler","High",datetime(2026,12,1),"New","Nabız",185)
        repository.add_alert(alert1)
        repository.add_alert(alert2)
        repository.add_alert(alert3)
        priority_alerts=repository.get_by_priority("High")
        self.assertEqual(len(priority_alerts),2)
        self.assertIn(alert1,priority_alerts)
        self.assertIn(alert3,priority_alerts)
        self.assertNotIn(alert2,priority_alerts)
        self.assertEqual(repository.get_by_priority("high"),priority_alerts)
    # Uyarının durumunun başarıyla güncellendiğini test eder.
    def test_update_status(self):
        repository=AlertRepository()
        alert=GoalReminderAlert(1,"Ecrin","Hedef tamamlandı","High",datetime(2026,12,1),"New","H001")
        repository.add_alert(alert)
        repository.update_status(1,"Seen")
        updated_alert=repository.get_by_id(1)
        self.assertEqual(updated_alert.status,"Seen")
# Uyarı servisinin iş kurallarını ve uyarı yönetimini test eder.
class TestAlertService(unittest.TestCase):
    # Servis üzerinden uyarı oluşturulmasını ve depoya kaydedilmesini test eder.
    def test_create_alert(self):
        repository=AlertRepository()
        service=AlertService(repository)
        alert=BatteryAlert(1,"Yıldız","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
        created_alert=service.create_alert(alert)
        self.assertEqual(alert,created_alert)
        self.assertEqual(repository.get_by_id(1),alert)
    # Yeni uyarının görüldü olarak işaretlenmesini test eder.
    def test_mark_as_seen(self):
        repository=AlertRepository()
        service=AlertService(repository)
        alert=AbnormalValueAlert(1,"Ecrin","Olağandışı ölçümler.","Critical",datetime(2026,12,1),"New","Nabız",40)
        service.create_alert(alert)
        updated_alert=service.mark_as_seen(1)
        self.assertEqual(updated_alert.status,"Seen")
    # Uyarının başarıyla reddedildiğini test eder.
    def test_dismiss_alert(self):
        repository=AlertRepository()
        service=AlertService(repository)
        alert=BatteryAlert(1,"Ecrin","Pil seviyesi düşük","Critical",datetime(2026,12,1),"Seen","101")
        service.create_alert(alert)
        dismissed_alert=service.dismiss_alert(alert.alert_id)
        self.assertEqual(dismissed_alert.status,"Dismissed")
    # Reddedilmiş uyarının tekrar açılmasını engellediğini test eder.
    def test_reopen_dismissed_alert(self):
        repository=AlertRepository()
        service=AlertService(repository)
        alert=GoalReminderAlert(1,"Ayşe","Hedef tamamlandı","Low",datetime(2026,12,1),"Dismissed","V216")
        service.create_alert(alert)
        with self.assertRaises(ValueError):
            service.update_status(alert.alert_id,"New")
    # Uyarıların öncelik seviyesine göre doğru sıralandığını test eder.
    def test_sort_alerts_by_priority(self):
        repository=AlertRepository()
        service=AlertService(repository)
        alert1=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","Low",datetime(2026,12,1),"New","101")
        alert2=GoalReminderAlert(2,"Ecrin","Hedef tamamlandı","Medium",datetime(2026,12,1),"New","H001")
        alert3=GoalReminderAlert(3,"Yıldız","Hedef tamamlandı","High",datetime(2026,12,1),"New","H002")
        alert4=AbnormalValueAlert(4,"Yıldız","Olağan dışı ölçüm","Critical",datetime(2026,12,1),"New","Nabız",185)
        service.create_alert(alert1) 
        service.create_alert(alert2) 
        service.create_alert(alert3) 
        service.create_alert(alert4) 
        sorted_alerts=service.get_alerts_sorted_by_priority()
        self.assertEqual(sorted_alerts[0].priority,"Critical")
        self.assertEqual(sorted_alerts[1].priority,"High")
        self.assertEqual(sorted_alerts[2].priority,"Medium")
        self.assertEqual(sorted_alerts[3].priority,"Low")
    # Aynı içeriğe sahip uyarıların birleştirilmesini test eder.
    def test_merge_duplicate_alerts(self):
        repository=AlertRepository()
        service=AlertService(repository)
        alert1=BatteryAlert(1,"Ecrin","Pil seviyesi düşük","Low",datetime(2026,12,1),"New","101")
        alert2=BatteryAlert(2,"Ecrin","Pil seviyesi düşük","Low",datetime(2026,12,1),"New","101")
        service.create_alert(alert1)
        merged_alert=service.create_alert(alert2)
        self.assertEqual(merged_alert,alert1)
        self.assertEqual(len(service.get_all_alerts()),1)
    # Düşük pil seviyesinde otomatik batarya uyarısı oluşturulmasını test eder.
    def test_create_low_battery_alert(self):
        repository=AlertRepository()
        service=AlertService(repository)
        battery_alert=service.create_battery_alert(1,"Ayşe",datetime(2026,12,1),"101",15)
        self.assertIsInstance(battery_alert,BatteryAlert) #asserIsIntance() bir nesnenin belirtilen sınıfa ait olup olmadığını kontrol eder.
        self.assertEqual(battery_alert.priority,"High")
        self.assertEqual(battery_alert.status,"New")
    # Pil seviyesi yeterli olduğunda otomatik uyarı oluşturulmadığını test eder.
    def test_battery_alert_not_created(self):
        repository=AlertRepository()
        service=AlertService(repository)
        battery_alert=service.create_battery_alert(1,"Ecrin",datetime(2026,12,1),"101",20)
        self.assertIsNone(battery_alert)
    # Kritik ve yüksek öncelikli pil uyarılarının sınır değerlerini test eder.
    def test_battery_level_boundaries(self):
        repository=AlertRepository()
        service=AlertService(repository)
        battery_alert=service.create_battery_alert(1,"Ayşe",datetime(2026,12,1),"101",9)
        battery_alert2=service.create_battery_alert(2,"Ecrin",datetime(2026,12,1),"102",10) 
        self.assertEqual(battery_alert.priority,"Critical")
        self.assertEqual(battery_alert2.priority,"High")     
    # Tamamlanmayan hedef için otomatik uyarı oluşturulmasını test eder.
    def test_create_missed_goal_alert(self):
        repository=AlertRepository()
        service=AlertService(repository)
        goal_alert=service.create_goal_alert(1,"Ecrin",datetime(2026,12,1),"H001","Missed")
        self.assertIsInstance(goal_alert,GoalReminderAlert)
        self.assertEqual(goal_alert.priority,"Medium")
        self.assertEqual(goal_alert.status,"New")    
    # Tamamlanmış hedef için otomatik uyarı oluşturulmadığını test eder.
    def test_goal_alert_not_created(self):
        repository=AlertRepository()
        service=AlertService(repository)
        goal_alert=service.create_goal_alert(1,"Ecrin",datetime(2026,12,1),"H001","Achieved")
        self.assertIsNone(goal_alert)           
    # Olağan dışı ölçümde otomatik uyarı oluşturulmasını test eder.
    def test_create_abnormal_alert(self):
        repository=AlertRepository()
        service=AlertService(repository) 
        abnormal_alert=service.create_abnormal_alert(1,"Yıldız",datetime(2026,12,1),"Nabız",185,True)
        self.assertIsInstance(abnormal_alert,AbnormalValueAlert)
        self.assertEqual(abnormal_alert.priority,"High")
        self.assertEqual(abnormal_alert.status,"New")
    # Normal ölçüm değerinde otomatik uyarı oluşturulmadığını test eder.
    def test_abnormal_alert_not_created(self):
        repository=AlertRepository()
        service=AlertService(repository) 
        abnormal_alert=service.create_abnormal_alert(1,"Yıldız",datetime(2026,12,1),"Nabız",80,False)
        self.assertIsNone(abnormal_alert)
    # Boş depoda özet ve ayrıntı raporunun boş sonuç döndürdüğünü test eder.
    def test_empty_alert_reports(self):
        repository=AlertRepository()
        service=AlertService(repository)
        self.assertEqual(service.get_alert_type_summary(),{})
        self.assertEqual(service.get_alert_details_report(),[])
    # Kullanıcıya özel uyarı istatistiklerinin doğru hesaplandığını test eder.
    def test_user_alert_statistics(self):
        repository=AlertRepository()
        service=AlertService(repository)
        battery_alert=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101") 
        goal_alert=GoalReminderAlert(2,"Ayşe","Hedef tamamlandı","Medium",datetime(2026,12,1),"Seen","H001")
        abnormal_alert=AbnormalValueAlert(3,"Ecrin","Olağan dışı ölçüm","Critical",datetime(2026,12,1),"New","Nabız",185)  
        service.create_alert(battery_alert) 
        service.create_alert(goal_alert)
        service.create_alert(abnormal_alert)
        statistics=service.get_user_alert_statistics("Ayşe")
        self.assertEqual(statistics["Total"],2)
        self.assertEqual(statistics["New"],1)
        self.assertEqual(statistics["Seen"],1)
        self.assertEqual(statistics["Dismissed"],0)
        self.assertEqual(statistics["Resolved"],0)
# Controller katmanının servis ile doğru iletişim kurduğunu test eder.
class TestAlertController(unittest.TestCase):
    # Controller üzerinden uyarı oluşturulmasını test eder.
    def test_controller_create_alert(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service)
        alert=BatteryAlert(1,"Ecrin","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
        controller.create_alert(alert)
        found_alert=controller.get_alert(1)
        self.assertEqual(found_alert,alert)
    # Controller üzerinden uyarı durumunun güncellenmesini test eder.
    def test_controller_update_status(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service) 
        alert=GoalReminderAlert(1,"Ayşe","Hedef tamamlandı.","Low",datetime(2026,12,1),"New","H001")
        controller.create_alert(alert)
        controller.update_status(1,"Resolved")
        update_alert=controller.get_alert(1)
        self.assertEqual(update_alert.status,"Resolved")  
    # Toplu durum güncellemelerinin yalnızca ilgili kullanıcıyı etkilediğini test eder.
    def test_bulk_alert_management(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service)
        alert1=BatteryAlert(1,"Ayşe","Pil seviyesi düşük","High",datetime(2026,12,1),"New","101")
        alert2=GoalReminderAlert(2,"Ayşe","Hedef tamamlanmadı","Medium",datetime(2026,12,1),"Seen","H001")
        alert3=AbnormalValueAlert(3,"Ecrin","Olağan dışı ölçüm","High",datetime(2026,12,1),"New","Nabız",185)
        alert4=BatteryAlert(4,"Ayşe","Pil uyarısı","Low",datetime(2026,12,1),"Resolved","102")
        alert5=GoalReminderAlert(5,"Ayşe","Hedef uyarısı","Medium",datetime(2026,12,1),"Dismissed","H002")
        for alert in (alert1,alert2,alert3,alert4,alert5):
            controller.create_alert(alert)
        seen_count=controller.mark_all_as_seen("Ayşe")
        self.assertEqual(seen_count,1)
        self.assertEqual(alert1.status,"Seen")
        self.assertEqual(alert3.status,"New")
        dismissed_count=controller.dismiss_all_alerts("Ayşe")
        self.assertEqual(dismissed_count,2)
        self.assertEqual(alert1.status,"Dismissed")
        self.assertEqual(alert2.status,"Dismissed")
        self.assertEqual(alert3.status,"New")
        self.assertEqual(alert4.status,"Resolved")
        self.assertEqual(alert5.status,"Dismissed")
        self.assertEqual(controller.dismiss_all_alerts("Ayşe"),0)
        self.assertEqual(controller.mark_all_as_seen("Ayşe"),0)
    
# Uyarı modülünün diğer modüllerle uyumlu çalışmasını test eder.
class TestAlertIntegration(unittest.TestCase):
    # Düşük pil seviyesine sahip cihazdan batarya uyarısı oluşturulmasını test eder.
    def test_create_alert_from_device(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service)
        device=SmartWatch("W-001","Ayşe","Galaxy Watch",15,"paired","AMOLED")
        battery_alert=controller.create_alert_from_device(1,device,datetime(2026,12,1))
        self.assertIsInstance(battery_alert,BatteryAlert)
        self.assertEqual(battery_alert.device_id,"W-001")
        self.assertEqual(battery_alert.owner_name,"Ayşe")
        self.assertEqual(battery_alert.priority,"High")
        self.assertEqual(battery_alert.status,"New")
    # Doğrulanmış anormal ölçümden otomatik uyarı oluşturulmasını test eder.
    def test_create_alert_from_measurement(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service)  
        device=SmartWatch("W-001","Ayşe","Galaxy Watch",15,"paired","AMOLED")
        measurement=HeartRateMeasurement("M-001","W-001",185,datetime(2026,12,1)) 
        measurement.mark_validated() 
        abnormal_alert=controller.create_alert_from_measurement(1,measurement,device,datetime(2026,12,1)) 
        self.assertIsInstance(abnormal_alert,AbnormalValueAlert)
        self.assertEqual(abnormal_alert.owner_name,"Ayşe")
        self.assertEqual(abnormal_alert.measurement_type,"Nabız")
        self.assertEqual(abnormal_alert.measured_value,185)
        self.assertEqual(abnormal_alert.priority,"High")
        self.assertEqual(abnormal_alert.status,"New")
    # Kaçırılmış hedeften otomatik hedef uyarısı oluşturulmasını test eder.
    def test_create_alert_from_goal(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service)
        goal=DailyStepGoal("H001","Ecrin",8000,date(2026,12,1),0.65)
        goal.update_progress(3000)
        goal.mark_missed(date(2026,12,2))
        goal_alert=controller.create_alert_from_goal(1,goal,datetime(2026,12,2))
        self.assertIsInstance(goal_alert,GoalReminderAlert)
        self.assertEqual(goal_alert.goal_id,"H001")
        self.assertEqual(goal_alert.owner_name,"Ecrin")
        self.assertEqual(goal_alert.priority,"Medium")
        self.assertEqual(goal_alert.status,"New")
    # Kullanımdan kaldırılmış cihaz için batarya uyarısı oluşturulmadığını test eder.
    def test_retired_device_alert_not_created(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service)
        device=(SmartWatch("W-002","Ayşe","Galaxy Wach",5,"retired","AMOLED"))
        battery_alert=controller.create_alert_from_device(1,device,datetime(2026,12,1))
        self.assertIsNone(battery_alert)
    # Geçersiz cihaz nesnesinden uyarı oluşturulmasını engellediğini test eder.
    def test_invaild_device_object(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service)
        with self.assertRaises(ValueError):
            controller.create_alert_from_device(1,"W-002",datetime(2026,12,1))
    # Doğrulanmamış ölçümden uyarı oluşturulmadığını test eder.
    def test_unvalidated_measurement_alert_not_created(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service)
        device=SmartWatch("W-001","Ecrin","Galaxy Watch",15,"paired","AMOLED")
        measurement=HeartRateMeasurement("M-001","W-001",185,datetime(2026,12,1))
        measurement_alert=controller.create_alert_from_measurement(1,measurement,device,datetime(2026,12,1))
        self.assertIsNone(measurement_alert)
    # Ölçüm ile cihaz kimliği eşleşmediğinde hata oluştuğunu test eder.
    def test_measurement_device_mismatch(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service)
        device=SmartWatch("W-001","Ecrin","Galaxy Watch",15,"paired","AMOLED")
        measurement=HeartRateMeasurement("M-001","W-002",185,datetime(2026,12,1)) 
        with self.assertRaises(ValueError):
            controller.create_alert_from_measurement(1,measurement,device,datetime(2026,12,1))  
    # Aktif hedef için otomatik uyarı oluşturulmadığını test eder.
    def test_active_goal_alert_not_created(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service)
        goal=DailyStepGoal("H001","Ecrin",8000,date(2026,12,1),0.65)
        goal_alert=controller.create_alert_from_goal(1,goal,datetime(2026,12,1))
        self.assertIsNone(goal_alert)
    # Geçersiz hedef nesnesinden uyarı oluşturulmasını engellediğini test eder.
    def test_invaild_goal_object(self):
        repository=AlertRepository()
        service=AlertService(repository)
        controller=AlertController(service)
        with self.assertRaises(ValueError):
            controller.create_alert_from_goal(1,"H001",datetime(2026,12,1))
    # Farklı uyarı türlerinin doğru sayıldığını test eder.
    def test_alert_type_summary(self):
        repository=AlertRepository()
        service=AlertService(repository)
        battery_alert=BatteryAlert(1,"Ecrin","Pil seviyesi düşük.","High",datetime(2026,12,1),"New","101")
        battery_alert2=BatteryAlert(2,"Ayşe","Pil seviyesi düşük.","Critical",datetime(2026,12,1),"New","102")
        goal_alert=GoalReminderAlert(3,"Yıldız","Hedef tamamlandı","Low",datetime(2026,12,1),"New","H001")
        abnormal_alert=AbnormalValueAlert(4,"Ecrin","Olağan dışı ölçüm","Medium",datetime(2026,12,1),"New","Nabız",185)
        service.create_alert(battery_alert)
        service.create_alert(battery_alert2)
        service.create_alert(goal_alert)
        service.create_alert(abnormal_alert)
        summary=service.get_alert_type_summary()
        self.assertEqual(summary["Batarya Uyarısı"],2)
        self.assertEqual(summary["Hedef Uyarısı"],1)
        self.assertEqual(summary["Anormal Değerler Uyarısı"],1)
    # Farklı uyarı türlerinin kendilerine özgü ayrıntılarının doğru raporlandığını test eder.
    def test_alert_details_report(self):
        repository=AlertRepository()
        service=AlertService(repository)
        battery_alert=BatteryAlert(1,"Ecrin","Pil seviyesi düşük.","High",datetime(2026,12,1),"New","101")
        goal_alert=GoalReminderAlert(3,"Yıldız","Hedef tamamlandı","Low",datetime(2026,12,1),"New","H001")
        abnormal_alert=AbnormalValueAlert(4,"Ecrin","Olağan dışı ölçüm","Medium",datetime(2026,12,1),"New","Nabız",185)
        service.create_alert(battery_alert)
        service.create_alert(goal_alert)
        service.create_alert(abnormal_alert)
        report=service.get_alert_details_report()
        self.assertEqual(len(report),3)
        self.assertEqual(report[0]["details"],battery_alert.get_alert_details())
        self.assertEqual(report[1]["details"],goal_alert.get_alert_details())
        self.assertEqual(report[2]["details"],abnormal_alert.get_alert_details())  
