[app]

title = Acil Cep Telsizi
package.name = acilceptelsizi
package.domain = org.afet.telsiz

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,dat,txt

version = 1.3.0

requirements = python3==3.11.5,hostpython3==3.11.5,kivy==2.3.1,plyer,pyjnius,android

fullscreen = 1
orientation = portrait

android.permissions = INTERNET, ACCESS_NETWORK_STATE, ACCESS_WIFI_STATE, CHANGE_WIFI_STATE, CHANGE_WIFI_MULTICAST_STATE, RECORD_AUDIO, MODIFY_AUDIO_SETTINGS, CAMERA, FLASHLIGHT, WAKE_LOCK, ACCESS_FINE_LOCATION, ACCESS_COARSE_LOCATION, BLUETOOTH, BLUETOOTH_ADMIN, BLUETOOTH_CONNECT, BLUETOOTH_ADVERTISE, BLUETOOTH_SCAN, NEARBY_WIFI_DEVICES

android.api = 33
android.minapi = 24
android.ndk = 25b
android.build_tools = 34.0.0
android.accept_sdk_license = True

android.archs = arm64-v8a

android.allow_backup = True
log_level = 2

[buildozer]

log_level = 2
warn_on_root = 0
