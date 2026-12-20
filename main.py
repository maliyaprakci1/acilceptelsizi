# main.py - Acil Cep Telsizi Ana Uygulama (Tam Otomatik Kurtarma & Çaresizlik Çözümleri)

import os
import sys
import threading
import time

if sys.platform.startswith("win"):
    os.environ["KIVY_GL_BACKEND"] = "angle_sdl2"

from kivy.app import App
from kivy.clock import Clock
from kivy.utils import platform
import config
from audio_engine import AudioEngine
from network_udp import UDPNetworkEngine
from sos_beacon import SOSBeacon
from mesh_messenger import MeshMessenger
from ui_screen import WalkieTalkieScreen
from apk_sharer import APKSharer

class AcilTelsizApp(App):
    def build(self):
        self.title = config.APP_TITLE
        self._request_android_permissions()
        self._rx_reset_event = None
        app_dir = os.path.dirname(os.path.abspath(__file__))
        self.history_file = os.path.join(app_dir, "mesaj_gecmisi.txt")
        self.key_file = os.path.join(app_dir, "kanal5_sifre.dat")
        self.active_private_key = self._load_saved_key()
        self.is_private_unlocked = False

        self.audio = AudioEngine(on_audio_captured=self._on_mic_data)
        self.network = UDPNetworkEngine(on_audio_received=self._on_net_audio, on_status_change=self._on_net_status)
        self.sos = SOSBeacon(audio_engine=self.audio, on_radio_update=self._on_beacon_radio_info)
        self.mesh = MeshMessenger(
            device_name="Cihaz-" + self.network.device_id.decode("utf-8")[:4],
            on_message_received=self._on_mesh_msg,
            on_stats_update=self._on_stats_update,
            on_ack_received=self._on_ack_received,
        )
        self.sharer = APKSharer(on_downloaded=self._on_apk_downloaded)

        callbacks = {
            "ptt_press": self.audio.start_recording, "ptt_release": self.audio.stop_recording,
            "switch_channel": self._on_switch_channel, "toggle_sos": self.sos.toggle,
            "send_mesh": self._send_mesh_alert, "send_trapped": self._send_trapped_alert,
            "share_apk": self._toggle_apk_share, "clear_logs": self._clear_chat_history,
            "unlock_private": self._unlock_private_channel, "change_private_key": self._admin_change_key,
        }
        self.screen = WalkieTalkieScreen(callbacks=callbacks)
        return self.screen

    def _on_beacon_radio_info(self, info_msg: str):
        self._save_and_log(info_msg)
        if self.sos.hotspot_ssid and self.sos.hotspot_pass:
            ip = self._get_best_share_ip()
            full_msg = (
                f"ACİL: ENKAZ ALTINDAYIM!{self._get_battery_percent()} | "
                f"Bluetooth/Wi-Fi Direct listesinden \"ACIL_ENKAZ_ALTINDAYIM\" ağına tıkla ve benimle iletişim kur! "
                f"(Wi-Fi Ağ Adı: {self.sos.hotspot_ssid} | Açık Şifre: {self.sos.hotspot_pass} | İndirme: http://{ip}:{config.APK_SHARE_PORT})"
            )
            self.sharer.set_emergency_message(full_msg)
            self.mesh.send_emergency_packet(full_msg)

    def _on_apk_downloaded(self, client_ip: str, total_count: int):
        self._play_notify_tone("recv")
        self._save_and_log(f"[KURULUM İNDİRİLDİ] {client_ip} uygulamayı indirdi! (Toplam İndiren: {total_count})")

    def _get_best_share_ip(self) -> str:
        ip = self.network.get_local_ip()
        if ip.startswith("127.") or "Ağ Yok" in ip:
            return "192.168.43.1"
        return ip

    def _play_notify_tone(self, kind: str):
        def _tone():
            try:
                if kind == "sent":
                    self.audio.play_audio_chunk(self.audio.generate_tone(950, 0.07, 0.4))
                elif kind == "recv":
                    self.audio.play_audio_chunk(self.audio.generate_tone(880, 0.08, 0.55))
                    time.sleep(0.08)
                    self.audio.play_audio_chunk(self.audio.generate_tone(1320, 0.11, 0.55))
            except Exception:
                pass
        threading.Thread(target=_tone, daemon=True).start()

    def _get_battery_percent(self) -> str:
        try:
            from plyer import battery
            pct = battery.status.get("percentage")
            if pct is not None:
                return f" [Pil: %{int(pct)}]"
        except Exception:
            pass
        return ""
    def _load_saved_key(self) -> str:
        if os.path.exists(self.key_file):
            try:
                with open(self.key_file, "r", encoding="utf-8") as f:
                    return f.read().strip() or config.DEFAULT_CHANNEL_KEY
            except Exception:
                pass
        return config.DEFAULT_CHANNEL_KEY

    def _unlock_private_channel(self, entered_key: str) -> bool:
        if entered_key.strip() == self.active_private_key:
            self.is_private_unlocked = True
            self.network.set_channel_password(self.active_private_key)
            self.mesh.set_security(True, self.active_private_key)
            self.screen.append_log("[GÜVENLİK] Şifre DOĞRU. 5. Özel Şifreli Kanal açıldı.")
            return True
        self.is_private_unlocked = False
        self.network.set_channel_password("")
        self.mesh.set_security(False, "")
        self.screen.append_log("[UYARI] YANLIŞ ŞİFRE! 5. Özel Kanala giriş reddedildi.")
        return False

    def _admin_change_key(self, admin_pin: str, new_key: str) -> str:
        if admin_pin.strip() != config.ADMIN_MASTER_PIN:
            return "HATA: Admin Master Kodu Yanlış!"
        if len(new_key.strip()) < 3:
            return "HATA: Yeni şifre en az 3 karakter olmalı!"
        self.active_private_key = new_key.strip()
        try:
            with open(self.key_file, "w", encoding="utf-8") as f:
                f.write(self.active_private_key)
        except Exception:
            pass
        self._unlock_private_channel(self.active_private_key)
        return "BAŞARILI: Yeni kanal şifresi kaydedildi!"

    def _on_switch_channel(self, channel_name: str):
        if channel_name == config.PRIVATE_CHANNEL_NAME and not self.is_private_unlocked:
            self.screen.append_log("[KİLİTLİ] 5. Kanala girmek için önce sağ üstteki Anahtar ikonundan doğru şifreyi girin!")
            Clock.schedule_once(lambda dt: setattr(self.screen.channel_spinner, "text", config.DEFAULT_CHANNEL), 0.05)
            return
        self.network.switch_channel(channel_name)
        is_priv = channel_name == config.PRIVATE_CHANNEL_NAME
        self.mesh.set_security(is_priv, self.active_private_key if is_priv else "")

    def on_start(self):
        self._load_chat_history()
        self.network.start()
        self.mesh.start()
        self.screen.append_log(f"[SİSTEM] Yerel IP: {self._get_best_share_ip()}")

    def on_stop(self):
        self.sos.stop()
        self.audio.stop_recording()
        self.network.stop()
        self.mesh.stop()
        self.sharer.stop()

    def _save_and_log(self, line: str):
        self.screen.append_log(line)
        try:
            with open(self.history_file, "a", encoding="utf-8") as f:
                f.write(f"({time.strftime('%d.%m.%Y')}) {line}\n")
        except Exception:
            pass

    def _load_chat_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    lines = f.readlines()[-50:]
                if lines:
                    self.screen.append_log("--- ÖNCEKİ KAYITLI MESAJLAR ---")
                    for line in lines:
                        self.screen.append_log(line.strip())
                    self.screen.append_log("-------------------------------")
            except Exception:
                pass

    def _clear_chat_history(self):
        if os.path.exists(self.history_file):
            os.remove(self.history_file)
        self.screen.append_log("[SİSTEM] Mesaj geçmişi temizlendi.")

    def _request_android_permissions(self):
        if platform == "android":
            from android.permissions import request_permissions, Permission
            request_permissions([
                Permission.RECORD_AUDIO, Permission.CAMERA, Permission.ACCESS_FINE_LOCATION,
                Permission.ACCESS_WIFI_STATE, Permission.CHANGE_WIFI_STATE,
                "android.permission.BLUETOOTH", "android.permission.BLUETOOTH_ADMIN",
                "android.permission.BLUETOOTH_CONNECT", "android.permission.BLUETOOTH_ADVERTISE",
                "android.permission.BLUETOOTH_SCAN", "android.permission.NEARBY_WIFI_DEVICES",
            ])

    def _on_mic_data(self, pcm_bytes: bytes):
        self.network.send_audio_packet(pcm_bytes)

    def _on_net_audio(self, pcm_bytes: bytes, sender_ip: str):
        self.audio.play_audio_chunk(pcm_bytes)
        self.screen.set_receiving_state(True, sender_ip)
        if self._rx_reset_event:
            self._rx_reset_event.cancel()
        self._rx_reset_event = Clock.schedule_once(lambda dt: self.screen.set_receiving_state(False), 0.4)

    def _on_net_status(self, msg: str):
        if hasattr(self, "screen"):
            self.screen.update_status(f"{msg} | IP: {self._get_best_share_ip()}")

    def _on_stats_update(self, active_count: int, seen_count: int):
        if hasattr(self, "screen"):
            self.screen.update_stats(active_count, seen_count)

    def _on_ack_received(self, reader_device: str):
        self._play_notify_tone("recv")
        self._save_and_log(f"[OKUNDU BİLGİSİ] {reader_device} acil durum mesajını gördü")

    def _on_mesh_msg(self, payload: dict):
        self._play_notify_tone("recv")
        self._save_and_log(f"[{payload.get('time', '')}] {payload.get('sender', '?')} (Atlama:{payload.get('hops', 0)}): {payload.get('status', '')}")

    def _send_trapped_alert(self):
        self.sos.activate_emergency_radios()
        ip = self._get_best_share_ip()
        self.sharer.start(ip)
        ssid_txt = f"Wi-Fi Ağ Adı: {self.sos.hotspot_ssid} | Açık Şifre: {self.sos.hotspot_pass} | " if self.sos.hotspot_ssid else ""
        msg = (
            f"ACİL: ENKAZ ALTINDAYIM!{self._get_battery_percent()} | "
            f"Bluetooth/Wi-Fi Direct listesinden \"ACIL_ENKAZ_ALTINDAYIM\" ağına tıkla ve benimle iletişim kur! "
            f"({ssid_txt}İndirme: http://{ip}:{config.APK_SHARE_PORT})"
        )
        self.sharer.set_emergency_message(msg)
        self._send_mesh_alert(msg)

    def _send_mesh_alert(self, status_text: str):
        pkt = self.mesh.send_emergency_packet(status_text)
        self._play_notify_tone("sent")
        self._save_and_log(f"[{pkt['time']}] BEN: {status_text}")

    def _toggle_apk_share(self) -> bool:
        if not self.sharer.is_running:
            self.sos.activate_emergency_radios()
            url = self.sharer.start(self._get_best_share_ip())
            self.screen.append_log(f"[PAYLAŞIM AKTİF] Tarayıcıdan girin: {url}")
            return bool(url)
        self.sharer.stop()
        self.sos.stop_hotspot()
        self.screen.append_log("[PAYLAŞIM DURDURULDU]")
        return False

if __name__ == "__main__":
    AcilTelsizApp().run()
