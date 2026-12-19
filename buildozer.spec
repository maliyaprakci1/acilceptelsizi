[app]

# Uygulama temel bilgileri
title = Acil Cep Telsizi
package.name = acilceptelsizi
package.domain = org.afet.telsiz

# Kaynak kod dizini ve dahil edilecek dosya uzantıları
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,apk

# Versiyon bilgisi
version = 1.0.0

# Android derlemesinde dahil edilecek Python kütüphaneleri
requirements = python3,kivy==2.3.0,numpy,plyer,pyjnius,android

# Ekran yönü ve tam ekran ayarları
orientation = portrait
fullscreen = 0

# --- ANDROID İZİNLERİ (Mikrofon, Kamera/Flaş, Konum, Wi-Fi Broadcast) ---
android.permissions = RECORD_AUDIO,CAMERA,FLASHLIGHT,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,INTERNET,ACCESS_NETWORK_STATE,ACCESS_WIFI_STATE,CHANGE_WIFI_STATE,CHANGE_WIFI_MULTICAST_STATE,WAKE_LOCK

# Android SDK ve NDK sürüm ayarları
android.api = 33
android.minapi = 24
android.ndk = 25b
android.accept_sdk_license = True

# Hedef işlemci mimarileri (Modern ve eski tüm Android telefonlar)
android.archs = arm64-v8a,armeabi-v7a

# Uygulama açıkken ekranın kapanmasını önleme ve arka plan kararlılığı
android.wakelock = True

# Log seviyesi
log_level = 2

[buildozer]

# Derleme çıktı dizini
bin_dir = ./bin
warn_on_root = 1
