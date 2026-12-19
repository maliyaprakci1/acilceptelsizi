# config.py - Acil Cep Telsizi Temel Yapılandırma Ayarları (Çift Frekanslı SOS & 5. Şifreli Kanal)

# --- AĞ VE TELSİZ KANAL AYARLARI ---
BROADCAST_IP = "255.255.255.255"

# Telsiz kanalları ve karşılık gelen UDP port numaraları
CHANNELS = {
    "KANAL 1 (Genel)": 50001,
    "KANAL 2 (Arama Kurtarma)": 50002,
    "KANAL 3 (Tıbbi Destek)": 50003,
    "ACİL DURUM (SOS)": 50009,
    "KANAL 5 (ÖZEL ŞİFRELİ)": 50005,
}

DEFAULT_CHANNEL = "KANAL 1 (Genel)"
PRIVATE_CHANNEL_NAME = "KANAL 5 (ÖZEL ŞİFRELİ)"

# --- ÖZEL ŞİFRELİ KANAL AYARLARI ---
ADMIN_MASTER_PIN = "1453"          # Sadece sizin bildiğiniz Admin şifre değiştirme kodu
DEFAULT_CHANNEL_KEY = "2026"       # Varsayılan başlangıç kanal şifresi (Anahtar butonundan değiştirilebilir)

MESH_PORT = 50010                  # Zincirleme metin ve konum aktarımı portu
APK_SHARE_PORT = 8080              # Çevrimdışı uygulama paylaşım sunucusu portu

# --- SES MOTORU AYARLARI (19.500 Hz Köpek Düdüğü Destekli 44.1 kHz) ---
SAMPLE_RATE = 44100                # Örnekleme hızı (Hz) - Yüksek frekans sinyalleri için 44100 Hz
AUDIO_CHANNELS = 1                 # Mono ses (Tek kanal)
CHUNK_SIZE = 2048                  # Tek seferde işlenecek ses paketi boyutu (byte/frame)
AUDIO_FORMAT = "int16"             # 16-bit PCM ses formatı
MAX_UDP_PACKET = 8192              # Maksimum UDP tampon boyutu

# --- AFET & SOS DÜDÜK AYARLARI (İNSAN + ARAMA KURTARMA KÖPEĞİ) ---
SOS_WHISTLE_FREQ = 3000            # 1. Tur: İnsan kulağının en hassas duyduğu frekans (Hz)
SOS_DOG_WHISTLE_FREQ = 19500       # 2. Tur: Arama kurtarma köpeği eğitim düdüğü frekansı (Hz)
SOS_BEEP_DURATION = 0.4            # Kısa sinyal süresi (saniye)
SOS_DASH_DURATION = 1.2            # Uzun sinyal süresi (saniye)
SOS_PAUSE_DURATION = 0.3           # Sinyaller arası bekleme (saniye)

# --- MESH (ZİNCİRLEME MESAJ) AYARLARI ---
MAX_HOP_COUNT = 5                  # Bir SOS mesajının cihazdan cihaza atlama sınırı
BEACON_INTERVAL = 15               # Otomatik konum/durum sinyali gönderme aralığı (sn)

# --- ARAYÜZ & BATARYA TASARRUFU (OLED TAM SİYAH TEMA) ---
APP_TITLE = "ACİL CEP TELSİZİ"
APP_VERSION = "1.2.0-AFET-SOS"

# Renk Paleti (RGBA formatında)
COLOR_BG_BLACK = (0.0, 0.0, 0.0, 1.0)         # Tam Siyah Arka Plan
COLOR_BTN_IDLE = (0.12, 0.12, 0.12, 1.0)      # Bekleme Durumu Koyu Gri
COLOR_BTN_TALK = (0.85, 0.15, 0.15, 1.0)      # Bas-Konuş Aktif Kırmızı
COLOR_BTN_RECEIVE = (0.10, 0.65, 0.25, 1.0)   # Ses Geliyor Yeşil
COLOR_SOS_WARNING = (1.0, 0.55, 0.0, 1.0)     # SOS Uyarı Turuncusu
COLOR_TEXT_PRIMARY = (0.95, 0.95, 0.95, 1.0)  # Yüksek Kontrast Beyaz Metin
COLOR_TEXT_MUTED = (0.55, 0.55, 0.55, 1.0)    # İkincil Gri Metin

# --- GÜVENLİK VE TELSİZ EFEKTLERİ ---
ROGER_BEEP_ENABLED = True          # Konuşma bitiminde telsiz "anlaşıldı" bip sesi
ROGER_BEEP_FREQ = 1200             # Roger bip frekansı (Hz)
ROGER_BEEP_TIME = 0.12             # Roger bip süresi (saniye)
