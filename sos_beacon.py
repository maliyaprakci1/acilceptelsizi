# sos_beacon.py - Bluetooth (ACIL_ENKAZ_ALTINDAYIM), Açık Şifreli Yerel Wi-Fi & Çift Frekanslı SOS Motoru

import threading
import time
from kivy.utils import platform
import config

try:
    from plyer import flash
except Exception:
    flash = None

class SOSBeacon:
    def __init__(self, audio_engine, on_beacon_info=None):
        self.audio = audio_engine
        self.on_beacon_info = on_beacon_info
        self.is_active = False
        self._thread = None
        self._orig_bt_name = ""
        self._hotspot_res = None
        self.wifi_ssid = ""
        self.wifi_pass = ""

    def toggle(self) -> bool:
        if self.is_active:
            self.stop()
        else:
            self.start()
        return self.is_active

    def start(self):
        if self.is_active:
            return
        self.is_active = True
        self.activate_emergency_radios()
        self._thread = threading.Thread(target=self._sos_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self.is_active = False
        self._set_flash(False)
        self._restore_bluetooth()
        self._stop_local_hotspot()

    def activate_emergency_radios(self):
        """Bluetooth adını şifresiz 'ACIL_ENKAZ_ALTINDAYIM' yapar ve yerel Wi-Fi istasyonunu tetikler."""
        if platform != "android":
            if self.on_beacon_info:
                self.on_beacon_info("[İŞARETÇİ] PC Modu: Bluetooth/Hotspot yayını Android cihazda aktifleşir.")
            return
        threading.Thread(target=self._start_android_bt_and_wifi, daemon=True).start()

    def _start_android_bt_and_wifi(self):
        # 1. Şifresiz Bluetooth İsim Yayını
        try:
            from jnius import autoclass
            BluetoothAdapter = autoclass("android.bluetooth.BluetoothAdapter")
            adapter = BluetoothAdapter.getDefaultAdapter()
            if adapter:
                if not adapter.isEnabled():
                    adapter.enable()
                    time.sleep(1.5)
                if not self._orig_bt_name:
                    self._orig_bt_name = adapter.getName() or ""
                adapter.setName("ACIL_ENKAZ_ALTINDAYIM")
                if self.on_beacon_info:
                    self.on_beacon_info('[BLUETOOTH AKTİF] Çevreye şifresiz "ACIL_ENKAZ_ALTINDAYIM" adıyla yayın yapılıyor.')
        except Exception as e:
            if self.on_beacon_info:
                self.on_beacon_info(f"[BLUETOOTH BİLGİ]: {e}")

        # 2. Android Yerel Wi-Fi İstasyonu (LocalOnlyHotspot) ve Açık Şifre Okuma
        try:
            from jnius import autoclass, PythonJavaClass, java_method
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Context = autoclass("android.content.Context")
            Handler = autoclass("android.os.Handler")
            Looper = autoclass("android.os.Looper")
            wifi_mgr = PythonActivity.mActivity.getSystemService(Context.WIFI_SERVICE)

            class HotspotCallback(PythonJavaClass):
                __javainterfaces__ = ["android/net/wifi/WifiManager$LocalOnlyHotspotCallback"]
                __javacontext__ = "app"

                def __init__(self, outer):
                    super().__init__()
                    self.outer = outer

                @java_method("(Landroid/net/wifi/WifiManager$LocalOnlyHotspotReservation;)V")
                def onStarted(self, reservation):
                    self.outer._hotspot_res = reservation
                    cfg = reservation.getWifiConfiguration()
                    if cfg:
                        self.outer.wifi_ssid = str(cfg.SSID or "")
                        self.outer.wifi_pass = str(cfg.preSharedKey or "")
                        if self.outer.on_beacon_info:
                            self.outer.on_beacon_info(
                                f"[AĞ HAZIR] Wi-Fi Adı: {self.outer.wifi_ssid} | Açık Şifre: {self.outer.wifi_pass}"
                            )
