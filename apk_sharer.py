# apk_sharer.py - 9 Maddelik Kılavuzlu Çevrimdışı APK Paylaşım Sunucusu

import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from kivy.utils import platform
import config

HTML_PAGE = """<!DOCTYPE html>
<html lang="tr">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Acil Cep Telsizi İndir & Kılavuz</title>
<style>
  body { background:#000; color:#fff; font-family:sans-serif; padding:24px 16px; max-width:600px; margin:auto; }
  .top { text-align:center; margin-bottom:24px; }
  .btn { display:block; background:#d92626; color:#fff; padding:20px; font-size:20px;
         font-weight:bold; text-decoration:none; border-radius:10px; margin:18px 0; text-align:center; }
  .card { background:#141414; border-left:4px solid #ff8c00; padding:14px; margin-bottom:12px; border-radius:6px; }
  .card h3 { margin:0 0 6px 0; color:#ff9800; font-size:16px; }
  .card p { margin:0; color:#e0e0e0; font-size:14px; line-height:1.45; }
</style></head>
<body>
  <div class="top">
    <h1>ACİL CEP TELSİZİ</h1>
    <p style="color:#aaa;">İnternetsiz afet haberleşme uygulamasını kurmak için butona dokunun:</p>
    <a class="btn" href="/download">UYGULAMAYI İNDİR (.APK)</a>
  </div>
  <div class="card"><h3>1. Adım: Yerel Ağı (Hotspot) Aktif Et</h3>
    <p>Telefonunun üst bildirim panelini indir ve Bağlantı Noktası veya Kişisel Erişim Noktası (Hotspot) özelliğini aç. (İnternet olmasına gerek yok; bu işlem telefonunu çevredeki diğer cihazların görebileceği bir radyo istasyonuna dönüştürür).</p></div>
  <div class="card"><h3>2. Adım: "UYGULAMAYI PAYLAŞ" ile Çevrene Aktar (İnternetsiz)</h3>
    <p>• Yakınındaki birinin telefonunda bu uygulama yoksa, önce 1. Adımdaki gibi Bağlantı Noktası (Hotspot) ağını aç ve onun telefonunu bu ağa bağla.<br>
       • "UYGULAMAYI PAYLAŞ" butonuna dokun; mesaj tahtasında beliren yerel adresi (örneğin http://192.168.x.x:8080) karşıdaki kişi kendi telefonunun tarayıcısına (Chrome vb.) yazsın.<br>
       • Açılan sayfadan internet ve uygulama mağazası gerekmeden kurulum dosyasını saniyeler içinde indirip telsiz ağına katılabilir.</p></div>
  <div class="card"><h3>3. Adım: "SOS DÜDÜK & FLAŞ" Butonuna Bas</h3>
    <p>Dışarıdaki sesler yaklaştığında veya seslerini duyduğunda turuncu renkli "SOS DÜDÜK & FLAŞ" butonuna dokun.</p></div>
  <div class="card"><h3>4. Adım: "ENKAZ ALTINDAYIM" ve Konum/Durum SMS'i Gönder</h3>
    <p>• Kırmızı renkli "ENKAZ ALTINDAYIM" butonuna bir kez bas. Bu sinyal yerel ağa sürekli yayınlanır.<br>
       • Beyaz mesaj kutusuna durumunu özetleyen tek ve net bir mesaj yazıp GÖNDER'e bas.</p></div>
  <div class="card"><h3>5. Adım: Sesli Bağlantı Kurulduğunda "BAS - KONUŞ (MANDAL)" Kullan</h3>
    <p>• Karşıdan ses geldiğinde ortadaki daire YEŞİL olur ve hoparlörden ses duyarsın.<br>
       • Cevap vermek için ortadaki kırmızı halkalı daireye parmağını basılı tut, daire KIRMIZI olduğunda sakin ve net konuş, konuşman bitince parmağını çek.</p></div>
  <div class="card"><h3>6. Anında Çok Kanallı Telsiz Filosu (Kanal Ayırma)</h3>
    <p>Tıpkı gerçek arama-kurtarma ekiplerinin yaptığı gibi iletişimi karışmadan bölebilirsiniz:<br>
       • Kanal 1 (Genel): Mahalle/apartman sakinlerinin genel durum yoklaması için.<br>
       • Kanal 2 (Arama Kurtarma): Enkaz başında çalışan gönüllülerin koordinasyonu için.<br>
       • Kanal 3 (Tıbbi Destek): Yaralı durumu, ilaç ve ilk yardım talepleri için.<br>
       • Acil Durum (SOS): Sadece enkaz altındakilerin ve kritik çağrıların dinlendiği öncelikli hat.</p></div>
  <div class="card"><h3>7. "Uygulamayı Paylaş" Adımını Atlayıp Doğrudan Haberleşme</h3>
    <p>• Kimsenin tarayıcı açmasına veya dosya indirmesine gerek kalmaz.<br>
       • Telefonlardan sadece 1 tanesi Bağlantı Noktası (Hotspot) açar; diğer tüm telefonlar o ağa bağlandığı saniye herkes otomatik olarak aynı telsiz ve mesaj odasına girmiş olur.</p></div>
  <div class="card"><h3>8. Otomatik Zincirleme (Mesh) Bilgi Köprüsü</h3>
    <p>• Aynı ağa bağlı telefonlardan biri, enkaz altındaki birinin gönderdiği "3. kat B bloktayız" mesajını aldığı an, o mesaj otomatik olarak diğer tüm kurulu telefonların ekranına da düşer ve kaydedilir.<br>
       • Bir telefonun şarjı bitse bile mesaj ve zaman kaydı diğer kurulu telefonların hafızasında güvende kalır.</p></div>
  <div class="card"><h3>9. Kayıp Kişi ve Ses Üçgenleme (SOS Radar Mantığı)</h3>
    <p>Enkaz altında kalan kişinin telefonu "SOS DÜDÜK & FLAŞ" modundayken, dışarıdaki kurulu telefonlara sahip kişiler kendi ekranlarından o kişinin Enkaz Altındayım mesajını görür, sessizlik çağrısı yapar ve 3000 Hz düdük sesinin geldiği yönü nokta atışı tespit eder.</p></div>
</body></html>"""

class _ShareRequestHandler(BaseHTTPRequestHandler):
    apk_path = ""

    def do_GET(self):
        if self.path == "/download":
            if self.apk_path and os.path.exists(self.apk_path):
                self.send_response(200)
                self.send_header("Content-Type", "application/vnd.android.package-archive")
                self.send_header("Content-Disposition", 'attachment; filename="AcilCepTelsizi.apk"')
                self.send_header("Content-Length", str(os.path.getsize(self.apk_path)))
                self.end_headers()
                with open(self.apk_path, "rb") as f:
                    while chunk := f.read(65536):
                        self.wfile.write(chunk)
            else:
                self.send_error(404, "APK kurulum dosyasi bulunamadi.")
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))

    def log_message(self, format, *args):
        pass

class APKSharer:
    def __init__(self):
        self.server = None
        self._thread = None
        self.is_running = False

    def _find_apk_path(self) -> str:
        if platform == "android":
            try:
                from jnius import autoclass
                activity = autoclass("org.kivy.android.PythonActivity").mActivity
                return activity.getApplicationInfo().sourceDir
            except Exception:
                pass
        for fname in os.listdir("."):
            if fname.endswith(".apk"):
                return os.path.abspath(fname)
        return ""

    def toggle(self, local_ip: str) -> str:
        if self.is_running:
            self.stop()
            return ""
        return self.start(local_ip)

    def start(self, local_ip: str) -> str:
        if self.is_running:
            return f"http://{local_ip}:{config.APK_SHARE_PORT}"
        try:
            _ShareRequestHandler.apk_path = self._find_apk_path()
            self.server = HTTPServer(("0.0.0.0", config.APK_SHARE_PORT), _ShareRequestHandler)
            self.is_running = True
            self._thread = threading.Thread(target=self.server.serve_forever, daemon=True)
            self._thread.start()
            return f"http://{local_ip}:{config.APK_SHARE_PORT}"
        except Exception as e:
            print(f"[APK PAYLAŞIM HATASI]: {e}")
            return ""

    def stop(self):
        self.is_running = False
        if self.server:
            try:
                self.server.shutdown()
                self.server.server_close()
            except Exception:
                pass
            self.server = None
