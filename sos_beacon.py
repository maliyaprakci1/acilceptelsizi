# sos_beacon.py - İnsan (3000 Hz) + Köpek Eğitim Düdüğü (19500 Hz) Sıralı SOS İşaretçisi

import threading
import time
import config

try:
    from plyer import flash
except Exception:
    flash = None

class SOSBeacon:
    def __init__(self, audio_engine):
        self.audio = audio_engine
        self.is_active = False
        self._thread = None

    def toggle(self) -> bool:
        """SOS işaretçisini açar veya kapatır."""
        if self.is_active:
            self.stop()
        else:
            self.start()
        return self.is_active

    def start(self):
        """Arka planda sıralı İnsan + Köpek SOS düdüğü ve flaş döngüsünü başlatır."""
        if self.is_active:
            return
        self.is_active = True
        self._thread = threading.Thread(target=self._sos_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """SOS işaretçisini durdurur ve flaşı güvenli şekilde kapatır."""
        self.is_active = False
        self._set_flash(False)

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
        """Belirtilen frekansta uluslararası Mors SOS (... --- ...) ve kamera flaşı üretir."""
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
        """1. Tur: İnsanlar için 3000 Hz, 2. Tur: Kurtarma köpekleri için 19500 Hz SOS çalar."""
        while self.is_active:
            # 1. Tur: Kurtarma ekipleri ve çevredeki insanlar için 3000 Hz akustik düdük
            self._emit_morse_sos(freq_hz=config.SOS_WHISTLE_FREQ, volume=0.95)
            if not self.is_active:
                break
            time.sleep(1.0)

            # 2. Tur: Arama kurtarma köpeklerini yönlendiren 19.500 Hz eğitim düdüğü
            self._emit_morse_sos(freq_hz=config.SOS_DOG_WHISTLE_FREQ, volume=1.0)
            if not self.is_active:
                break

            # Batarya koruması ve dışarıdaki sesleri dinleme molası (4 saniye sessizlik)
            for _ in range(40):
                if not self.is_active:
                    break
                time.sleep(0.1)
