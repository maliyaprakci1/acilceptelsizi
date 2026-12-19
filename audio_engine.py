# audio_engine.py - 44.1 kHz & 16 kHz Uyumlu, Kesintisiz SOS ve Telsiz Ses Motoru

import threading
import numpy as np
from kivy.utils import platform
import config

try:
    import sounddevice as sd
except Exception:
    sd = None

class AudioEngine:
    def __init__(self, on_audio_captured=None):
        self.on_audio_captured = on_audio_captured
        self.is_recording = False
        self._rec_thread = None
        self._play_lock = threading.Lock()
        self.out_stream = None
        self._init_output_stream()

    def _init_output_stream(self):
        """Ses çıkış akışını cihazın desteklediği örnekleme hızıyla güvenli açar."""
        if platform == "android" or not sd:
            return
        try:
            self.out_stream = sd.RawOutputStream(
                samplerate=config.SAMPLE_RATE,
                channels=config.AUDIO_CHANNELS,
                dtype=config.AUDIO_FORMAT,
            )
            self.out_stream.start()
        except Exception as e:
            print(f"[SES ÇIKIŞ BAŞLATMA UYARISI]: {e}")
            self.out_stream = None

    def generate_tone(self, freq_hz: int, duration: float, volume: float = 0.9) -> bytes:
        """Belirtilen frekans (Hz) ve sürede temiz 16-bit PCM sinüs dalgası üretir."""
        num_samples = int(config.SAMPLE_RATE * duration)
        t = np.linspace(0, duration, num_samples, endpoint=False)
        wave = np.sin(2.0 * np.pi * freq_hz * t)
        # Tıklama/çıtırtı sesini önlemek için yumuşak giriş-çıkış (fade) uygula
        fade_len = min(int(config.SAMPLE_RATE * 0.01), num_samples // 4)
        if fade_len > 0:
            wave[:fade_len] *= np.linspace(0.0, 1.0, fade_len)
            wave[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)
        pcm = (wave * (32767.0 * min(1.0, max(0.0, volume)))).astype(np.int16)
        return pcm.tobytes()

    def play_audio_chunk(self, pcm_bytes: bytes):
        """Gelen ses paketini veya SOS düdük tonunu hoparlörden kesintisiz oynatır."""
        if not pcm_bytes:
            return
        with self._play_lock:
            if platform == "android":
                self._play_android(pcm_bytes)
                return
            if not sd:
                return
            try:
                if self.out_stream is None or not self.out_stream.active:
                    self._init_output_stream()
                if self.out_stream:
                    self.out_stream.write(pcm_bytes)
                else:
                    arr = np.frombuffer(pcm_bytes, dtype=np.int16)
                    sd.play(arr, samplerate=config.SAMPLE_RATE, blocking=True)
            except Exception as e:
                print(f"[SES OYNATMA HATASI]: {e}")

    def _play_android(self, pcm_bytes: bytes):
        try:
            from jnius import autoclass
            AudioTrack = autoclass("android.media.AudioTrack")
            AudioManager = autoclass("android.media.AudioManager")
            AudioFormat = autoclass("android.media.AudioFormat")
            track = AudioTrack(
                AudioManager.STREAM_ALARM,
                config.SAMPLE_RATE,
                AudioFormat.CHANNEL_OUT_MONO,
                AudioFormat.ENCODING_PCM_16BIT,
                len(pcm_bytes),
                AudioTrack.MODE_STATIC,
            )
            track.write(pcm_bytes, 0, len(pcm_bytes))
            track.play()
        except Exception as e:
            print(f"[ANDROID SES HATASI]: {e}")

    def start_recording(self):
        if self.is_recording:
            return
        self.is_recording = True
        self._rec_thread = threading.Thread(target=self._record_loop, daemon=True)
        self._rec_thread.start()

    def stop_recording(self):
        self.is_recording = False
        if config.ROGER_BEEP_ENABLED:
            beep = self.generate_tone(config.ROGER_BEEP_FREQ, config.ROGER_BEEP_TIME, 0.5)
            threading.Thread(target=self.play_audio_chunk, args=(beep,), daemon=True).start()

    def _record_loop(self):
        if platform == "android" or not sd:
            return
        try:
            with sd.RawInputStream(
                samplerate=config.SAMPLE_RATE,
                channels=config.AUDIO_CHANNELS,
                dtype=config.AUDIO_FORMAT,
                blocksize=config.CHUNK_SIZE,
            ) as stream:
                while self.is_recording:
                    data, _ = stream.read(config.CHUNK_SIZE)
                    if self.on_audio_captured and data:
                        self.on_audio_captured(bytes(data))
        except Exception as e:
            print(f"[MİKROFON UYARISI]: {e}")