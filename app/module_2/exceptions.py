#Ölçüm modulü  için temel hata sinifi
class MeasurementError(Exception):
    pass
#Geçersiz ölçüm değeri girildiğinde fırlatılan hata
class InvalidMeasurementValueError(MeasurementError):
    pass
#Geçersiz durum geçişi yapıldığında fırlatılacak
class InvalidStatusTransitionError(MeasurementError):
    pass
#Aranan ID bulunamadığında fırlatılacak
class MeasurementNotFoundError(MeasurementError):
    pass
#Aynı ID ile tekrar kayıt eklenmeye çalışıldığında fırlatılacak
class DuplicateMeasurementError(MeasurementError):
    pass
#Eşleşmemiş cihazdan ölçüm geldiğinde fırlatılacak
class DeviceNotPairedError(MeasurementError):
    pass