# Cihaz modülündeki hataların ortak taban sınıfı
class DeviceError(Exception):
    # Hata mesajını alıp üst sınıfa iletir
    def __init__(self, message="Cihaz işlemi başarısız"):
        super().__init__(message)
# Aranan cihaz depoda bulunamadığında verilir
class DeviceNotFoundError(DeviceError, LookupError):
    # Cihaz bulunamadı mesajıyla hata oluşturur
    def __init__(self, message="Cihaz bulunamadı"):
        super().__init__(message)
# Aynı ID ile ikinci cihaz eklenmek istendiğinde verilir
class DuplicateDeviceError(DeviceError, ValueError):
    # ID zaten kayıtlı mesajıyla hata oluşturur
    def __init__(self, message="Bu ID ile kayıtlı cihaz zaten var"):
        super().__init__(message)
# Kullanımdan kaldırılmış cihaza işlem yapılmak istendiğinde verilir
class RetiredDeviceError(DeviceError, ValueError):
    # Kullanımdan kaldırılmış cihaz mesajıyla hata oluşturur
    def __init__(self, message="Kullanımdan kaldırılmış cihaz üzerinde işlem yapılamaz"):
        super().__init__(message)