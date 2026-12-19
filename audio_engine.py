# audio_engine.py - Saf Python (Zero-NumPy) Android & PC Telsiz ve Çift Frekanslı SOS Motoru

import array
import math
import threading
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
        """NumPy olmadan saf Python math & array ile temiz 16-bit PCM sinüs dalgası üretir."""
        sr = config.SAMPLE_RATE
        num_samples = int(sr * duration)
        fade_len = min(int(sr * 0.01), max(1, num_samples // 4))
        amp = 32767.0 * min(1.0, max(0.0, volume))
        two_pi_f = 2.0 * math.pi * freq_hz / sr
        samples = array.array("h")
        for i in range(num_samples):
            env = 1.0
            if i < fade_len:
                env = i / fade_len
            elif i >= num_samples - fade_len:
                env = (num_samples - i) / fade_len
            val = int(math.sin(two_pi_f * i) * amp * env)
            samples.append(max(-32768, min(32767, val)))
        return samples.tobytes()

    def play_audio_chunk(self, pcm_bytes: bytes):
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
        target = self._record_android if platform == "android" else self._record_pc
        self._rec_thread = threading.Thread(target=target, daemon=True)
        self._rec_thread.start()

    def stop_recording(self):
        self.is_recording = False
        if config.ROGER_BEEP_ENABLED:
            beep = self.generate_tone(config.ROGER_BEEP_FREQ, config.ROGER_BEEP_TIME, 0.5)
            threading.Thread(target=self.play_audio_chunk, args=(beep,), daemon=True).start()

    def _record_pc(self):
        if not sd:
            return
        try:
            with sd.RawInputStream(samplerate=config.SAMPLE_RATE, channels=config.AUDIO_CHANNELS, dtype=config.AUDIO_FORMAT, blocksize=config.CHUNK_SIZE) as stream:
                while self.is_recording:
                    data, _ = stream.read(config.CHUNK_SIZE)
                    if self.on_audio_captured and data:
                        self.on_audio_captured(bytes(data))
        except Exception as e:
            print(f"[PC MİKROFON UYARISI]: {e}")

    def _record_android(self):
        try:
            from jnius import autoclass
            AudioRecord = autoclass("android.media.AudioRecord")
            MediaRecorder = autoclass("android.media.MediaRecorder$AudioSource")
            AudioFormat = autoclass("android.media.AudioFormat")
            buf_size = max(config.CHUNK_SIZE * 2, AudioRecord.getMinBufferSize(config.SAMPLE_RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT))
            recorder = AudioRecord(MediaRecorder.MIC, config.SAMPLE_RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, buf_size)
            recorder.startRecording()
            buf = bytearray(config.CHUNK_SIZE * 2)
            while self.is_recording:
                read_bytes = recorder.read(buf, 0, len(buf))
                if read_bytes > 0 and self.on_audio_captured:
                    self.on_audio_captured(bytes(buf[:read_bytes]))
            recorder.stop()
            recorder.release()
        except Exception as e:
            print(f"[ANDROID MİKROFON HATASI]: {e}")
