# app/modules/module_1/implementations.py
from app.modules.module_1.base import WearableDeviceBase
# Akıllı Saat
class SmartWatch(WearableDeviceBase):
    # Saatte kullanılabilecek ekran türleri
    VALID_SCREENS = ("AMOLED", "LCD", "e-ink")
    # WearableDeviceBase sınıfından türetilmiş bir akıllı saat nesnesi oluşturur
    def __init__(self, device_id, owner_name, model, battery_level, status, screen_type):
        super().__init__(device_id, owner_name, model, battery_level, status)
        self.screen_type = screen_type
    # Ekran türünü döndürür
    @property
    def screen_type(self):
        return self._screen_type
    # Ekran türünü geçerli değerlerle sınırlayarak atar
    @screen_type.setter
    def screen_type(self, new_screen):
        if new_screen not in self.VALID_SCREENS:
            raise ValueError("Ekran türü AMOLED, LCD veya e-ink olmalı")
        self._screen_type = new_screen
    # Saatin ekran türünü içeren özet
    def get_info(self):
        return f"{type(self).__name__} {self.model} ({self.owner_name} - Pil: {self.battery_level}% - Ekran: {self.screen_type})"
    # Saat için pil x 0.5 saat hesaplar
    def estimated_usage_hours(self):
        return self.battery_level * 0.5