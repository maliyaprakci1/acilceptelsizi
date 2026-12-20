# apk_sharer.py - Otomatik Karşılama (Captive Portal) & Çevrimdışı APK Paylaşım Sunucusu

import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import config

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ACİL CEP TELSİZİ - KURULUM VE DURUM</title>
<style>
  body { background:#000; color:#fff; font-family:Arial,sans-serif; text-align:center; padding:18px; margin:0; }
  .alert-box { background:#7f0000; border:2px solid #ff5252; border-radius:10px; padding:14px; margin:14px auto; max-width:440px; }
  .alert-title { color:#ffcc00; font-weight:bold; font-size:17px; margin-bottom:6px; }
  .alert-msg { font-size:16px; line-height:1.4; word-wrap:break-word; }
  .btn { display:inline-block; background:#d32f2f; color:#fff; text-decoration:none; font-size:20px; font-weight:bold; padding:18px 26px; border-radius:12px; margin-top:14px; width:88%; max-width:360px; box-shadow:0 4px 12px rgba(211,47,47,0.5); }
  .step { color:#bbb; font-size:14px; margin-top:16px; line-height:1.5; }
</style>
</head>
<body>
  <h2>ACİL CEP TELSİZİ</h2>
  <div class="alert-box">
    <div class="alert-title">CANLI ACİL DURUM BİLDİRİMİ</div>
    <div class="alert-msg">__EMERGENCY_MSG__</div>
  </div>
  <p>İnternetsiz telsiz ve mesaj ağına katılmak için uygulamayı hemen indirin:</p>
  <a class="btn" href="/download">UYGULAMAYI İNDİR (.APK)</a>
  <div class="step">
    1. İndirme bitince dosyaya dokunup <b>Yükle</b> deyin.<br>
    2. Uygulamayı açtığınız an aynı telsiz odasına otomatik bağlanırsınız.
  </div>
</body>
</html>"""

class _ShareHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/download"):
            apk_path = self.server.sharer.apk_file_path
            if apk_path and os.path.exists(apk_path):
                self.send_response(200)
                self.send_header("Content-Type", "application/vnd.android.package-archive")
                self.send_header("Content-Disposition", 'attachment; filename="AcilCepTelsizi.apk"')
                self.send_header("Content-Length", str(os.path.getsize(apk_path)))
                self.end_headers()
                with open(apk_path, "rb") as f:
                    while chunk := f.read(65536):
                        self.wfile.write(chunk)
                self.server.sharer.notify_downloaded(self.client_address[0])
                return

        # Hangi URL yazılırsa yazılsın (Captive Portal / 404 dahil) doğrudan acil durum & indirme sayfasını aç
        safe_msg = self.server.sharer.emergency_message.replace("<", "&lt;").replace(">", "&gt;")
        page = HTML_TEMPLATE.replace("__EMERGENCY_MSG__", safe_msg).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def log_message(self, format, *args):
        pass
class APKSharer:
    def __init__(self, on_downloaded=None):
        self.on_downloaded = on_downloaded
        self.is_running = False
        self.httpd = None
        self.download_count = 0
        self.emergency_message = "Yerel acil durum telsiz ağı aktif. Bağlanmak için aşağıdan uygulamayı indirin."
        self.apk_file_path = self._find_apk_file()

    def set_emergency_message(self, msg: str):
        if msg and msg.strip():
            self.emergency_message = msg.strip()

    def notify_downloaded(self, client_ip: str):
        self.download_count += 1
        if self.on_downloaded:
            self.on_downloaded(client_ip, self.download_count)

    def _find_apk_file(self) -> str:
        """Android cihazda kurulu olan uygulamanın kendi gerçek APK yolunu otomatik bulur."""
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            ctx = PythonActivity.mActivity
            apk_src = ctx.getApplicationInfo().sourceDir
            if apk_src and os.path.exists(apk_src):
                return apk_src
        except Exception:
            pass
        base_dir = os.path.dirname(os.path.abspath(__file__))
        bin_dir = os.path.join(base_dir, "bin")
        if os.path.isdir(bin_dir):
            for fn in os.listdir(bin_dir):
                if fn.endswith(".apk"):
                    return os.path.join(bin_dir, fn)
        return os.path.join(base_dir, "AcilCepTelsizi.apk")

    def start(self, local_ip: str) -> str:
        if self.is_running:
            return f"http://{local_ip}:{config.APK_SHARE_PORT}"
        try:
            self.apk_file_path = self._find_apk_file()
            self.httpd = HTTPServer(("0.0.0.0", config.APK_SHARE_PORT), _ShareHandler)
            self.httpd.sharer = self
            self.is_running = True
            threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
            return f"http://{local_ip}:{config.APK_SHARE_PORT}"
        except Exception as e:
            print(f"[APK PAYLAŞIM SUNUCU HATASI]: {e}")
            return ""

    def stop(self):
        self.is_running = False
        if self.httpd:
            try:
                self.httpd.shutdown()
                self.httpd.server_close()
            except Exception:
                pass
            self.httpd = None

    def toggle(self, local_ip: str) -> str:
        if self.is_running:
            self.stop()
            return ""
        return self.start(local_ip)
