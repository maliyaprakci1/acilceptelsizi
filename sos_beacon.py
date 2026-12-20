# sos_beacon.py - Bluetooth İsim Yayını, Açık Şifreli Yerel Wi-Fi & Çift Frekanslı SOS İşaretçisi

import threading
import time
from kivy.utils import platform
import config

try:
    from plyer import flash
except Exception:
    flash = None

class SOSBeacon:
    def __init__(self, audio_engine, on_radio_update=None):
        self.audio = audio_engine
        self.on_radio_update = on_radio_update
        self.is_active = False
        self._thread = None
        self.hotspot_ssid = ""
        self.hotspot_pass = ""
        self._hotspot_res = None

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

    def activate_emergency_radios(self):
        """Bluetooth adını ACIL_ENKAZ_ALTINDAYIM yapar ve yerel Wi-Fi istasyonunu başlatır."""
        if platform != "android":
            if self.on_radio_update:
                self.on_radio_update("[RADYO] PC Test Modu: Bluetooth & Wi-Fi yayını simüle edildi.")
            return
        threading.Thread(target=self._start_bluetooth_beacon, daemon=True).start()
        threading.Thread(target=self._start_local_hotspot, daemon=True).start()

    def _start_bluetooth_beacon(self):
        try:
            from jnius import autoclass
            BluetoothAdapter = autoclass("android.bluetooth.BluetoothAdapter")
            adapter = BluetoothAdapter.getDefaultAdapter()
            if adapter:
                if not adapter.isEnabled():
                    adapter.enable()
                    time.sleep(1.5)
                adapter.setName("ACIL_ENKAZ_ALTINDAYIM")
                if self.on_radio_update:
                    self.on_radio_update("[BLUETOOTH] Şifresiz yayın aktif: ACIL_ENKAZ_ALTINDAYIM")
        except Exception as e:
            if self.on_radio_update:
                self.on_radio_update(f"[BLUETOOTH UYARI] Otomatik açılamadı: {e}")

    def _start_local_hotspot(self):
        if self._hotspot_res is not None:
            return
        try:
            from jnius import autoclass, PythonJavaClass, java_method
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Context = autoclass("android.content.Context")
            Handler = autoclass("android.os.Handler")
            Looper = autoclass("android.os.Looper")
            wifi_mgr = PythonActivity.mActivity.getSystemService(Context.WIFI_SERVICE)
            beacon = self

            class HotspotCallback(PythonJavaClass):
                __javainterfaces__ = ["android/net/wifi/WifiManager$LocalOnlyHotspotCallback"]
                __javacontext__ = "app"

                @java_method("(Landroid/net/wifi/WifiManager$LocalOnlyHotspotReservation;)V")
                def onStarted(self, reservation):
                    beacon._hotspot_res = reservation
                    cfg = reservation.getWifiConfiguration()
                    if cfg:
                        beacon.hotspot_ssid = str(cfg.SSID)
                        beacon.hotspot_pass = str(cfg.preSharedKey)
                        if beacon.on_radio_update:
                            beacon.on_radio_update(f"[AĞ AÇILDI] Wi-Fi Adı: {beacon.hotspot_ssid} | Açık Şifre: {beacon.hotspot_pass}")

                @java_method("(I)V")
                def onFailed(self, reason):
                    if beacon.on_radio_update:
                        beacon.on_radio_update(f"[WI-FI UYARI] Yerel ağ başlatılamadı (Kod: {reason}). Uçak modunu kapatın.")

            self._hs_cb = HotspotCallback()
            wifi_mgr.startLocalOnlyHotspot(self._hs_cb, Handler(Looper.getMainLooper()))
        except Exception as e:
            if self.on_radio_update:
                self.on_radio_update(f"[WI-FI BİLGİ] Manuel Hotspot kullanın ({e})")
    def stop_hotspot(self):
        if self._hotspot_res:
            try:
                self._hotspot_res.close()
            except Exception:
                pass
            self._hotspot_res = None
            self.hotspot_ssid = ""
            self.hotspot_pass = ""

    def _set_flash(self, state: bool):
        if not flash:
            return
        try:
            if state:
                flash.on()
            else:
                flash.off()
        except Exception:
            pass

    def _emit_morse_sos(self, freq_hz: int, volume: float):
        morse_pattern = [
            config.SOS_BEEP_DURATION, config.SOS_BEEP_DURATION, config.SOS_BEEP_DURATION,
            config.SOS_DASH_DURATION, config.SOS_DASH_DURATION, config.SOS_DASH_DURATION,
            config.SOS_BEEP_DURATION, config.SOS_BEEP_DURATION, config.SOS_BEEP_DURATION,
        ]
        for duration in morse_pattern:
            if not self.is_active:
                return
            self._set_flash(True)
            tone = self.audio.generate_tone(freq_hz=freq_hz, duration=duration, volume=volume)
            self.audio.play_audio_chunk(tone)
            self._set_flash(False)
            time.sleep(config.SOS_PAUSE_DURATION)

    def _sos_loop(self):
        while self.is_active:
            self._emit_morse_sos(freq_hz=config.SOS_WHISTLE_FREQ, volume=0.95)
            if not self.is_active:
                break
            time.sleep(1.0)
            self._emit_morse_sos(freq_hz=config.SOS_DOG_WHISTLE_FREQ, volume=1.0)
            if not self.is_active:
                break
            for _ in range(40):
                if not self.is_active:
                    break
                time.sleep(0.1)
