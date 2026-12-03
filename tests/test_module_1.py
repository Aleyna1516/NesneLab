import pytest
from app.module_1.base import WearableDeviceBase
from app.module_1.implementation import SmartWatch, FitnessBand, SmartRing
from app.module_1.repository import DeviceRepository
# Akıllı saat nesnesinin doğru oluşumunu test eder
def test_smart_watch_creation():
    watch = SmartWatch("W-001", "Aleyna", "Galaxy Watch", 80, "offline", "AMOLED")

    assert watch.device_id == "W-001"
    assert watch.owner_name == "Aleyna"
    assert watch.screen_type == "AMOLED"