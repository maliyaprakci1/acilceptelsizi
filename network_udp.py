# network_udp.py - 5. Kanal Şifreli & İnternetsiz Yerel Ağ UDP Broadcast Katmanı

import hashlib
import socket
import threading
import uuid
import config

class UDPNetworkEngine:
    def __init__(self, on_audio_received=None, on_status_change=None):
        self.on_audio_received = on_audio_received
        self.on_status_change = on_status_change
        self.device_id = uuid.uuid4().hex[:8].encode("utf-8")
        self.current_channel = config.DEFAULT_CHANNEL
        self.current_port = config.CHANNELS[self.current_channel]
        self.channel_password = ""
        self.is_running = False
        self.sock = None
        self._listen_thread = None

    def set_channel_password(self, password: str):
        """5. Özel Kanal için aktif şifreyi belirler."""
        self.channel_password = password.strip()

    def _is_private_channel(self) -> bool:
        return self.current_channel == config.PRIVATE_CHANNEL_NAME

    def _get_key_signature(self) -> bytes:
        """Aktif şifreden 8 byte'lık kriptografik doğrulama imzası üretir."""
        return hashlib.sha256(f"SIG:{self.channel_password}".encode("utf-8")).digest()[:8]

    def _xor_cipher(self, data: bytes) -> bytes:
        """SHA-256 tabanlı yüksek hızlı Stream Cipher ile ses verisini şifreler/çözer."""
        if not self.channel_password:
            return data
        key_seed = self.channel_password.encode("utf-8")
        out = bytearray(len(data))
        block_idx = 0
        for i in range(0, len(data), 32):
            keystream = hashlib.sha256(key_seed + block_idx.to_bytes(4, "big")).digest()
            chunk = data[i : i + 32]
            for j, b in enumerate(chunk):
                out[i + j] = b ^ keystream[j]
            block_idx += 1
        return bytes(out)

    def start(self, channel_name=None):
        if channel_name and channel_name in config.CHANNELS:
            self.current_channel = channel_name
            self.current_port = config.CHANNELS[channel_name]

        self.stop()
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            self.sock.settimeout(0.5)
            self.sock.bind(("0.0.0.0", self.current_port))

            self.is_running = True
            self._listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
            self._listen_thread.start()
            lock_tag = " [ŞİFRELİ]" if self._is_private_channel() else ""
            self._notify(f"BAĞLI: {self.current_channel}{lock_tag}")
        except Exception as e:
            self._notify(f"AĞ HATASI: {e}")

    def stop(self):
        self.is_running = False
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None

    def switch_channel(self, channel_name: str):
        if channel_name in config.CHANNELS and channel_name != self.current_channel:
            self.start(channel_name)

    def send_audio_packet(self, pcm_bytes: bytes):
        if not self.is_running or not self.sock or not pcm_bytes:
            return
        try:
            if self._is_private_channel():
                if not self.channel_password:
                    return
                sig = self._get_key_signature()
                encrypted = self._xor_cipher(pcm_bytes)
                packet = self.device_id + sig + encrypted
            else:
                packet = self.device_id + pcm_bytes
            self.sock.sendto(packet, (config.BROADCAST_IP, self.current_port))
        except Exception as e:
            self._notify(f"GÖNDERİM HATASI: {e}")

    def _listen_loop(self):
        while self.is_running and self.sock:
            try:
                data, addr = self.sock.recvfrom(config.MAX_UDP_PACKET)
                if len(data) <= 8 or data[:8] == self.device_id:
                    continue

                if self._is_private_channel():
                    if not self.channel_password or len(data) <= 16:
                        continue
                    if data[8:16] != self._get_key_signature():
                        continue
                    audio_payload = self._xor_cipher(data[16:])
                else:
                    audio_payload = data[8:]

                if self.on_audio_received:
                    self.on_audio_received(audio_payload, addr[0])
            except socket.timeout:
                continue
            except OSError:
                break
            except Exception as e:
                print(f"[UDP DİNLEME HATASI]: {e}")

    def get_local_ip(self) -> str:
        try:
            temp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            temp_sock.connect(("10.255.255.255", 1))
            ip = temp_sock.getsockname()[0]
            temp_sock.close()
            return ip
        except Exception:
            return "127.0.0.1 (Ağ Yok)"

    def _notify(self, msg: str):
        if self.on_status_change:
            self.on_status_change(msg)
