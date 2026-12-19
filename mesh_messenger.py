# mesh_messenger.py - Aktif Cihaz Tespiti, Otomatik Okundu Bilgisi (ACK) & Şifreli Mesh Motoru

import base64
import hashlib
import json
import socket
import threading
import time
import uuid
import config

class MeshMessenger:
    def __init__(self, device_name="Afetzede", on_message_received=None, on_stats_update=None, on_ack_received=None):
        self.device_name = device_name
        self.on_message_received = on_message_received
        self.on_stats_update = on_stats_update
        self.on_ack_received = on_ack_received
        self.seen_packet_ids = set()
        self.active_peers = {}       # {sender_name: last_seen_timestamp}
        self.acked_by = set()        # Mesajımızı gören cihazların listesi
        self.is_running = False
        self.private_mode = False
        self.channel_password = ""
        self.sock = None

    def set_security(self, is_private: bool, password: str):
        self.private_mode = is_private
        self.channel_password = password.strip()

    def _crypt_text(self, raw_bytes: bytes) -> bytes:
        key_seed = self.channel_password.encode("utf-8")
        out = bytearray(len(raw_bytes))
        for i in range(0, len(raw_bytes), 32):
            ks = hashlib.sha256(key_seed + (i // 32).to_bytes(4, "big")).digest()
            for j, b in enumerate(raw_bytes[i : i + 32]):
                out[i + j] = b ^ ks[j]
        return bytes(out)

    def _get_sig(self) -> str:
        return hashlib.sha256(f"MESH:{self.channel_password}".encode("utf-8")).hexdigest()[:12]

    def start(self):
        if self.is_running:
            return
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            self.sock.settimeout(1.0)
            self.sock.bind(("0.0.0.0", config.MESH_PORT))
            self.is_running = True
            threading.Thread(target=self._listen_loop, daemon=True).start()
            threading.Thread(target=self._heartbeat_loop, daemon=True).start()
        except Exception as e:
            print(f"[MESH BAŞLATMA HATASI]: {e}")

    def stop(self):
        self.is_running = False
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None

    def _heartbeat_loop(self):
        """Her 4 saniyede bir ağdaki diğer aktif cihazları tespit etmek için PING yayar."""
        while self.is_running:
            self._broadcast_json({"type": "PING", "sender": self.device_name})
            now = time.time()
            self.active_peers = {k: v for k, v in self.active_peers.items() if now - v < 12}
            if self.on_stats_update:
                self.on_stats_update(len(self.active_peers), len(self.acked_by))
            time.sleep(4)

    def send_emergency_packet(self, status_text: str):
        packet_id = uuid.uuid4().hex[:10]
        self.seen_packet_ids.add(packet_id)
        now_str = time.strftime("%H:%M:%S")
        if self.private_mode and self.channel_password:
            enc = self._crypt_text(status_text.encode("utf-8"))
            payload = {"type": "MSG", "id": packet_id, "sender": self.device_name, "encrypted": True, "sig": self._get_sig(), "cipher": base64.b64encode(enc).decode("ascii"), "time": now_str, "hops": 0}
        else:
            payload = {"type": "MSG", "id": packet_id, "sender": self.device_name, "encrypted": False, "status": status_text, "time": now_str, "hops": 0}
        self._broadcast_json(payload)
        return {"time": now_str, "status": status_text}

    def _broadcast_json(self, payload: dict):
        if self.is_running and self.sock:
            try:
                self.sock.sendto(json.dumps(payload, ensure_ascii=False).encode("utf-8"), (config.BROADCAST_IP, config.MESH_PORT))
            except Exception:
                pass

    def _listen_loop(self):
        while self.is_running and self.sock:
            try:
                data, _ = self.sock.recvfrom(config.MAX_UDP_PACKET)
                payload = json.loads(data.decode("utf-8"))
                sender = payload.get("sender", "")
                if not sender or sender == self.device_name:
                    continue

                self.active_peers[sender] = time.time()
                ptype = payload.get("type", "MSG")

                if ptype == "PING":
                    if self.on_stats_update:
                        self.on_stats_update(len(self.active_peers), len(self.acked_by))
                    continue

                if ptype == "ACK":
                    if payload.get("target") == self.device_name and sender not in self.acked_by:
                        self.acked_by.add(sender)
                        if self.on_ack_received:
                            self.on_ack_received(sender)
                        if self.on_stats_update:
                            self.on_stats_update(len(self.active_peers), len(self.acked_by))
                    continue

                pkt_id = payload.get("id")
                if not pkt_id or pkt_id in self.seen_packet_ids:
                    continue
                self.seen_packet_ids.add(pkt_id)

                if payload.get("hops", 0) < config.MAX_HOP_COUNT:
                    relay = dict(payload)
                    relay["hops"] = payload.get("hops", 0) + 1
                    self._broadcast_json(relay)

                if payload.get("encrypted"):
                    if not self.channel_password or payload.get("sig") != self._get_sig():
                        continue
                    payload["status"] = "[ÖZEL] " + self._crypt_text(base64.b64decode(payload["cipher"])).decode("utf-8")

                self._broadcast_json({"type": "ACK", "sender": self.device_name, "target": sender})
                if self.on_message_received:
                    self.on_message_received(payload)
            except socket.timeout:
                continue
            except Exception:
                break
