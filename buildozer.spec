[app]

# Uygulama Başlığı ve Paket Bilgileri
title = Acil Cep Telsizi
package.name = acilceptelsizi
package.domain = org.afet.telsiz

# Kaynak Kod Klasörü ve Dahil Edilecek Dosyalar
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,dat,txt

# Uygulama Sürümü
version = 1.2.0

# Gerekli Kütüphaneler (Zero-NumPy: Hızlı Derleme & Küçük Boyut)
requirements = python3,kivy==2.3.0,plyer,pyjnius,android

# Tam Ekran ve Dikey (Portre) Modu
fullscreen = 1
orientation = portrait

# Android İzinleri (Mikrofon, Kamera Flaşı, Wi-Fi/Hotspot ve Ağ Erişimi)
android.permissions = INTERNET, ACCESS_NETWORK_STATE, ACCESS_WIFI_STATE, CHANGE_WIFI_STATE, CHANGE_WIFI_MULTICAST_STATE, RECORD_AUDIO, MODIFY_AUDIO_SETTINGS, CAMERA, FLASHLIGHT, WAKE_LOCK, ACCESS_FINE_LOCATION, ACCESS_COARSE_LOCATION

# Android SDK & API Ayarları
android.api = 33
android.minapi = 24
android.build_tools = 34.0.0
android.accept_sdk_license = True

# Çift İşlemci Mimarisi Desteği (Tüm Modern ve Eski Android Telefonlar)
android.archs = arm64-v8a, armeabi-v7a

# Android Yedekleme ve Log Ayarları
android.allow_backup = True
log_level = 2

[buildozer]

# Derleme Klasörü Ayarları
log_level = 2
warn_on_root = 0
