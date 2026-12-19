# ui_screen.py - 3 Aşamalı Paylaşım Butonlu, Sayaçlı & Şifreli OLED Telsiz Arayüzü

from datetime import datetime
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.modalview import ModalView
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Line, Ellipse
import config

GUIDE_TEXT = (
    "[b][color=#ff9800]1. Adım: Yerel Ağı (Hotspot) Aktif Et[/color][/b]\n"
    "Telefonunun üst bildirim panelini indir ve Bağlantı Noktası veya Kişisel Erişim Noktası (Hotspot) özelliğini aç. "
    "(İnternet olmasına gerek yok; bu işlem telefonunu çevredeki diğer cihazların görebileceği bir radyo istasyonuna dönüştürür).\n\n"
    "[b][color=#ff9800]2. Adım: \"UYGULAMAYI PAYLAŞ\" ile Çevrene Aktar (İnternetsiz)[/color][/b]\n"
    "• Yakınındaki birinin telefonunda bu uygulama yoksa, önce 1. Adımdaki gibi Bağlantı Noktası (Hotspot) ağını aç ve onun telefonunu bu ağa bağla.\n"
    "• \"UYGULAMAYI PAYLAŞ\" butonuna dokun; mesaj tahtasında beliren yerel adresi (örneğin http://192.168.x.x:8080) karşıdaki kişi kendi telefonunun tarayıcısına (Chrome vb.) yazsın.\n"
    "• Açılan sayfadan internet ve uygulama mağazası gerekmeden kurulum dosyasını saniyeler içinde indirip telsiz ağına katılabilir.\n\n"
    "[b][color=#ff9800]3. Adım: \"SOS DÜDÜK & FLAŞ\" Butonuna Bas[/color][/b]\n"
    "Dışarıdaki sesler yaklaştığında veya seslerini duyduğunda turuncu renkli \"SOS DÜDÜK & FLAŞ\" butonuna dokun.\n\n"
    "[b][color=#ff9800]4. Adım: \"ENKAZ ALTINDAYIM\" ve Konum/Durum SMS'i Gönder[/color][/b]\n"
    "• Kırmızı renkli \"ENKAZ ALTINDAYIM\" butonuna bir kez bas. Bu sinyal yerel ağa sürekli yayınlanır.\n"
    "• Beyaz mesaj kutusuna durumunu özetleyen tek ve net bir mesaj yazıp GÖNDER'e bas.\n\n"
    "[b][color=#ff9800]5. Adım: Sesli Bağlantı Kurulduğunda \"BAS - KONUŞ (MANDAL)\" Kullan[/color][/b]\n"
    "• Karşıdan ses geldiğinde ortadaki daire YEŞİL olur ve hoparlörden ses duyarsın.\n"
    "• Cevap vermek için ortadaki kırmızı halkalı daireye parmağını basılı tut, daire KIRMIZI olduğunda sakin ve net konuş, konuşman bitince parmağını çek.\n\n"
    "[b][color=#ff9800]6. Anında Çok Kanallı Telsiz Filosu (Kanal Ayırma)[/color][/b]\n"
    "Tıpkı gerçek arama-kurtarma ekiplerinin yaptığı gibi iletişimi karışmadan bölebilirsiniz:\n"
    "• Kanal 1 (Genel): Mahalle/apartman sakinlerinin genel durum yoklaması için.\n"
    "• Kanal 2 (Arama Kurtarma): Enkaz başında çalışan gönüllülerin koordinasyonu için.\n"
    "• Kanal 3 (Tıbbi Destek): Yaralı durumu, ilaç ve ilk yardım talepleri için.\n"
    "• Acil Durum (SOS): Sadece enkaz altındakilerin ve kritik çağrıların dinlendiği öncelikli hat.\n"
    "• Kanal 5 (Özel Şifreli): Sağ üstteki Anahtar ikonundan şifre girilerek girilen gizli kanal.\n\n"
    "[b][color=#ff9800]7. \"Uygulamayı Paylaş\" Adımını Atlayıp Doğrudan Haberleşme[/color][/b]\n"
    "• Kimsenin tarayıcı açmasına veya dosya indirmesine gerek kalmaz.\n"
    "• Telefonlardan sadece 1 tanesi Bağlantı Noktası (Hotspot) açar; diğer tüm telefonlar o ağa bağlandığı saniye herkes otomatik olarak aynı telsiz ve mesaj odasına girmiş olur.\n\n"
    "[b][color=#ff9800]8. Otomatik Zincirleme (Mesh) Bilgi Köprüsü[/color][/b]\n"
    "• Aynı ağa bağlı telefonlardan biri, enkaz altındaki birinin gönderdiği \"3. kat B bloktayız\" mesajını aldığı an, o mesaj otomatik olarak diğer tüm kurulu telefonların ekranına da düşer ve kaydedilir.\n"
    "• Bir telefonun şarjı bitse bile mesaj ve zaman kaydı diğer kurulu telefonların hafızasında güvende kalır.\n\n"
    "[b][color=#ff9800]9. Kayıp Kişi ve Ses Üçgenleme (SOS Radar Mantığı)[/color][/b]\n"
    "Enkaz altında kalan kişinin telefonu \"SOS DÜDÜK & FLAŞ\" modundayken, dışarıdaki kurulu telefonlara sahip kişiler kendi ekranlarından o kişinin Enkaz Altındayım mesajını görür, sessizlik çağrısı yapar ve 3000 Hz düdük sesinin geldiği yönü nokta atışı tespit eder."
)

def draw_widget_icon(w, kind):
    w.canvas.after.clear()
    r = max(5, min(w.height * 0.23, w.width * 0.11, 15))
    cx = w.center_x if kind == "key" else w.x + max(r * 1.4, w.width * 0.13)
    cy = w.center_y
    with w.canvas.after:
        Color(1, 1, 1, 0.95)
        if kind == "radio":
            Line(points=[cx, cy - r * 0.8, cx, cy + r * 0.8], width=1.5)
            Line(circle=(cx, cy + r * 0.3, r * 0.45, -60, 60), width=1.2)
            Line(circle=(cx, cy + r * 0.3, r * 0.8, -60, 60), width=1.2)
            Line(circle=(cx, cy + r * 0.3, r * 0.45, 120, 240), width=1.2)
        elif kind == "help":
            Line(circle=(cx, cy, r * 0.85), width=1.3)
            Line(circle=(cx, cy + r * 0.25, r * 0.28, -90, 180), width=1.3)
            Line(points=[cx, cy - r * 0.05, cx, cy - r * 0.25], width=1.3)
            Ellipse(pos=(cx - 1.3, cy - r * 0.55), size=(2.6, 2.6))
        elif kind == "key":
            Color(1, 0.85, 0.1, 1)
            Line(circle=(cx - r * 0.45, cy, r * 0.42), width=1.5)
            Line(points=[cx - r * 0.03, cy, cx + r * 0.85, cy], width=1.5)
            Line(points=[cx + r * 0.5, cy, cx + r * 0.5, cy - r * 0.35], width=1.4)
            Line(points=[cx + r * 0.8, cy, cx + r * 0.8, cy - r * 0.42], width=1.4)
        elif kind == "send":
            Line(points=[cx - r * 0.8, cy - r * 0.5, cx + r * 0.8, cy, cx - r * 0.8, cy + r * 0.5, cx - r * 0.4, cy, cx - r * 0.8, cy - r * 0.5], width=1.3)
        elif kind == "trapped":
            Line(points=[cx, cy + r * 0.85, cx - r * 0.9, cy - r * 0.7, cx + r * 0.9, cy - r * 0.7, cx, cy + r * 0.85], width=1.4)
            Line(points=[cx, cy + r * 0.35, cx, cy - r * 0.2], width=1.8)
            Ellipse(pos=(cx - 1.6, cy - r * 0.52), size=(3.2, 3.2))
        elif kind == "happy":
            Line(circle=(cx, cy, r * 0.85), width=1.4)
            Ellipse(pos=(cx - r * 0.38, cy + r * 0.15), size=(r * 0.22, r * 0.22))
            Ellipse(pos=(cx + r * 0.16, cy + r * 0.15), size=(r * 0.22, r * 0.22))
            Line(circle=(cx, cy - r * 0.05, r * 0.45, 110, 250), width=1.4)
        elif kind == "sos":
            Line(points=[cx - r * 0.7, cy - r * 0.25, cx - r * 0.2, cy - r * 0.25, cx + r * 0.4, cy - r * 0.65, cx + r * 0.4, cy + r * 0.65, cx - r * 0.2, cy + r * 0.25, cx - r * 0.7, cy + r * 0.25, cx - r * 0.7, cy - r * 0.25], width=1.3)
            Line(circle=(cx + r * 0.5, cy, r * 0.35, 30, 150), width=1.2)
        elif kind == "share":
            Ellipse(pos=(cx - 2.0, cy - r * 0.65), size=(4.0, 4.0))
            Line(circle=(cx, cy - r * 0.55, r * 0.55, -45, 45), width=1.4)
            Line(circle=(cx, cy - r * 0.55, r * 0.95, -45, 45), width=1.4)
            Line(circle=(cx, cy - r * 0.55, r * 1.35, -45, 45), width=1.4)
class WalkieTalkieScreen(BoxLayout):
    def __init__(self, callbacks: dict, **kwargs):
        super().__init__(orientation="vertical", padding=10, spacing=8, **kwargs)
        self.callbacks, self.responsive_items, self.icon_widgets, self._ptt_fill = callbacks, [], [], config.COLOR_BTN_IDLE
        self._share_wait_ev = None
        self._bind_background()
        self._build_header()
        self._build_ptt_button()
        self._build_mesh_log()
        self._build_custom_sms_bar()
        self._build_emergency_bar()
        self.bind(size=self._on_screen_resize)
        Clock.schedule_interval(self._update_clock, 0.5)

    def _reg(self, widget, ratio, align="center", icon=None):
        widget.halign, widget.valign = align, "middle"
        pad_l = 0.26 if (icon and icon != "key") else 0.02
        widget.padding = (widget.width * pad_l, 0, 4, 0)
        widget.bind(size=lambda w, s: (setattr(w, "text_size", (s[0] * (1 - pad_l - 0.03), s[1] * 0.94)), setattr(w, "padding", (s[0] * pad_l, 0, 4, 0))))
        self.responsive_items.append((widget, ratio))
        if icon:
            self.icon_widgets.append((widget, icon))
            widget.bind(pos=lambda *a: Clock.schedule_once(lambda dt: draw_widget_icon(widget, icon), 0), size=lambda *a: Clock.schedule_once(lambda dt: draw_widget_icon(widget, icon), 0))
        return widget

    def _on_screen_resize(self, *args):
        base = min(self.width, self.height * 0.65)
        self.padding, self.spacing = max(6, base * 0.025), max(5, base * 0.02)
        for widget, ratio in self.responsive_items:
            widget.font_size = max(8.5, base * ratio)
        btn_s = max(24, base * 0.09)
        self.btn_clear.size = (btn_s, btn_s)
        Clock.schedule_once(lambda dt: (self._draw_trash_icon(), self._draw_ptt_circle(), [draw_widget_icon(w, k) for w, k in self.icon_widgets]), 0)

    def _update_clock(self, *args):
        now = datetime.now()
        self.clock_label.text = f"{now.strftime('%d.%m.%Y')}\n{now.strftime('%H:%M:%S')}"

    def _bind_background(self):
        with self.canvas.before:
            Color(*config.COLOR_BG_BLACK)
            self.bg_rect = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=lambda *a: (setattr(self.bg_rect, "size", self.size), setattr(self.bg_rect, "pos", self.pos)))

    def _build_header(self):
        header = BoxLayout(orientation="vertical", size_hint_y=0.17, spacing=4)
        top_row = BoxLayout(orientation="horizontal", size_hint_y=0.50, spacing=4)
        now = datetime.now()
        self.clock_label = self._reg(Label(text=f"{now.strftime('%d.%m.%Y')}\n{now.strftime('%H:%M:%S')}", bold=True, color=config.COLOR_TEXT_PRIMARY, size_hint_x=0.27), 0.031, align="left")
        self.status_label = self._reg(Label(text="AĞ DURUMU: HAZIRLANIYOR...", bold=True, color=config.COLOR_TEXT_PRIMARY, size_hint_x=0.41), 0.029, align="center")
        btn_help = self._reg(Button(text="YARDIM", bold=True, size_hint_x=0.21, background_normal="", background_color=(0.15, 0.45, 0.85, 1), color=config.COLOR_TEXT_PRIMARY), 0.027, icon="help")
        btn_key = self._reg(Button(text="", size_hint_x=0.11, background_normal="", background_color=(0.18, 0.18, 0.18, 1)), 0.028, icon="key")
        btn_help.bind(on_press=self._open_help_modal)
        btn_key.bind(on_press=self._open_key_modal)
        top_row.add_widget(self.clock_label)
        top_row.add_widget(self.status_label)
        top_row.add_widget(btn_help)
        top_row.add_widget(btn_key)
        self.channel_spinner = self._reg(Spinner(text="KANALLAR (Buradan 5 Kanaldan Birini Seçiniz)", values=list(config.CHANNELS.keys()), size_hint_y=0.50, background_normal="", background_color=config.COLOR_BTN_IDLE, color=config.COLOR_TEXT_PRIMARY, bold=True), 0.036, icon="radio")
        self.channel_spinner.bind(text=lambda s, t: self.callbacks["switch_channel"](t))
        header.add_widget(top_row)
        header.add_widget(self.channel_spinner)
        self.add_widget(header)

    def _open_help_modal(self, *args):
        modal = ModalView(size_hint=(0.94, 0.88), background_color=(0, 0, 0, 0.92))
        box = BoxLayout(orientation="vertical", padding=14, spacing=10)
        title = Label(text="ACİL DURUM KULLANIM KILAVUZU", font_size="18sp", bold=True, color=config.COLOR_SOS_WARNING, size_hint_y=0.10)
        scroll = ScrollView(size_hint_y=0.78)
        lbl = Label(text=GUIDE_TEXT, markup=True, font_size="15sp", color=config.COLOR_TEXT_PRIMARY, size_hint_y=None, halign="left", valign="top")
        lbl.bind(texture_size=lbl.setter("size"), width=lambda w, s: setattr(lbl, "text_size", (s, None)))
        scroll.add_widget(lbl)
        btn_close = Button(text="KAPAT (TELSİZE DÖN)", font_size="16sp", bold=True, size_hint_y=0.12, background_normal="", background_color=(0.75, 0.1, 0.1, 1))
        btn_close.bind(on_press=modal.dismiss)
        box.add_widget(title)
        box.add_widget(scroll)
        box.add_widget(btn_close)
        modal.add_widget(box)
        modal.open()

    def _open_key_modal(self, *args):
        modal = ModalView(size_hint=(0.92, 0.78), background_color=(0, 0, 0, 0.95))
        box = BoxLayout(orientation="vertical", padding=14, spacing=8)
        box.add_widget(Label(text="5. ÖZEL ŞİFRELİ KANAL ERİŞİMİ", font_size="17sp", bold=True, color=(1, 0.85, 0.1, 1), size_hint_y=0.12))
        key_in = TextInput(hint_text="Kanal Şifresini Girin...", password=True, multiline=False, font_size="16sp", size_hint_y=0.13, background_normal="", background_color=(1, 1, 1, 1), foreground_color=(0, 0, 0, 1))
        info_lbl = Label(text="Şifreyi doğru girenler 5. kanalı dinleyebilir.", font_size="13sp", color=config.COLOR_TEXT_MUTED, size_hint_y=0.10)
        btn_enter = Button(text="ŞİFREYİ ONAYLA & 5. KANALA GEÇ", bold=True, size_hint_y=0.14, background_normal="", background_color=(0.1, 0.55, 0.2, 1))
        box.add_widget(key_in)
        box.add_widget(btn_enter)
        box.add_widget(info_lbl)
        box.add_widget(Label(text="--- ADMİN ŞİFRE DEĞİŞTİRME ---", font_size="14sp", bold=True, color=config.COLOR_SOS_WARNING, size_hint_y=0.10))
        admin_in = TextInput(hint_text="Admin Master Kodu", password=True, multiline=False, font_size="15sp", size_hint_y=0.12, background_normal="", background_color=(0.9, 0.9, 0.9, 1), foreground_color=(0, 0, 0, 1))
        new_key_in = TextInput(hint_text="Yeni Kanal Şifresi Belirle", password=True, multiline=False, font_size="15sp", size_hint_y=0.12, background_normal="", background_color=(0.9, 0.9, 0.9, 1), foreground_color=(0, 0, 0, 1))
        btn_change = Button(text="ADMİN: ŞİFREYİ DEĞİŞTİR", bold=True, size_hint_y=0.13, background_normal="", background_color=(0.15, 0.45, 0.85, 1))
        btn_close = Button(text="KAPAT", bold=True, size_hint_y=0.11, background_normal="", background_color=(0.75, 0.1, 0.1, 1))
        btn_enter.bind(on_press=lambda *x: (setattr(self.channel_spinner, "text", config.PRIVATE_CHANNEL_NAME), modal.dismiss()) if self.callbacks["unlock_private"](key_in.text) else setattr(info_lbl, "text", "HATA: Yanlış Kanal Şifresi! Giriş Reddedildi."))
        btn_change.bind(on_press=lambda *x: setattr(info_lbl, "text", self.callbacks["change_private_key"](admin_in.text, new_key_in.text)))
        btn_close.bind(on_press=modal.dismiss)
        for w in (admin_in, new_key_in, btn_change, btn_close):
            box.add_widget(w)
        modal.add_widget(box)
        modal.open()
    def _build_ptt_button(self):
        ptt_area = FloatLayout(size_hint_y=0.31)
        self.ptt_btn = self._reg(Button(text="BAS - KONUŞ\n(MANDAL)", bold=True, size_hint=(1, 1), pos_hint={"x": 0, "y": 0}, background_normal="", background_down="", background_color=(0, 0, 0, 0), color=config.COLOR_TEXT_PRIMARY), 0.044)
        self.ptt_btn.bind(pos=lambda *a: self._draw_ptt_circle(), size=lambda *a: self._draw_ptt_circle(), on_press=self._on_ptt_press, on_release=self._on_ptt_release)
        self.stats_label = Label(text="AKTİF CİHAZ : 0\nACİL GÖRÜLME : 0", bold=True, color=(1, 1, 1, 0.42), size_hint=(0.35, 0.42), pos_hint={"x": 0.01, "top": 0.98}, halign="left", valign="top")
        self.stats_label.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.responsive_items.append((self.stats_label, 0.027))
        right_hint = Label(text="BASILI TUT = KONUŞ\nYEŞİL = DİNLE\nİNTERNETSİZ AĞ", bold=True, color=(1, 1, 1, 0.30), size_hint=(0.35, 0.55), pos_hint={"right": 0.99, "center_y": 0.5}, halign="right", valign="middle")
        right_hint.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.responsive_items.append((right_hint, 0.024))
        ptt_area.add_widget(self.ptt_btn)
        ptt_area.add_widget(self.stats_label)
        ptt_area.add_widget(right_hint)
        self.add_widget(ptt_area)

    def _draw_ptt_circle(self):
        self.ptt_btn.canvas.before.clear()
        cx, cy, rad = self.ptt_btn.center_x, self.ptt_btn.center_y, max(25, min(self.ptt_btn.width, self.ptt_btn.height) * 0.44)
        with self.ptt_btn.canvas.before:
            Color(*self._ptt_fill)
            Ellipse(pos=(cx - rad, cy - rad), size=(rad * 2, rad * 2))
            Color(*config.COLOR_BTN_TALK)
            Line(circle=(cx, cy, rad), width=max(3.5, rad * 0.08))

    def _build_mesh_log(self):
        container = FloatLayout(size_hint_y=0.24)
        self.scroll = ScrollView(size_hint=(1, 1), pos_hint={"x": 0, "y": 0})
        self.log_label = Label(text="--- MESH ACİL DURUM & SMS AKIŞI ---\n", color=config.COLOR_TEXT_PRIMARY, size_hint_y=None, halign="left", valign="top")
        self.responsive_items.append((self.log_label, 0.034))
        self.log_label.bind(texture_size=self.log_label.setter("size"), width=lambda *x: setattr(self.log_label, "text_size", (max(50, self.log_label.width - self.btn_clear.width - 8), None)))
        self.scroll.add_widget(self.log_label)
        self.btn_clear = Button(size_hint=(None, None), size=("36dp", "36dp"), pos_hint={"right": 0.99, "top": 0.98}, background_normal="", background_color=(0, 0, 0, 1))
        self.btn_clear.bind(pos=lambda *a: Clock.schedule_once(lambda dt: self._draw_trash_icon(), 0), size=lambda *a: Clock.schedule_once(lambda dt: self._draw_trash_icon(), 0), on_press=self._on_clear_logs)
        container.add_widget(self.scroll)
        container.add_widget(self.btn_clear)
        self.add_widget(container)

    def _draw_trash_icon(self):
        self.btn_clear.canvas.after.clear()
        cx, cy, r = self.btn_clear.center_x, self.btn_clear.center_y, self.btn_clear.width * 0.25
        with self.btn_clear.canvas.after:
            Color(0.85, 0.85, 0.85, 1)
            Line(points=[cx - r * 0.45, cy + r * 0.75, cx - r * 0.45, cy + r, cx + r * 0.45, cy + r, cx + r * 0.45, cy + r * 0.75], width=1.3)
            Line(points=[cx - r, cy + r * 0.75, cx + r, cy + r * 0.75], width=1.5)
            Line(points=[cx - r * 0.8, cy + r * 0.55, cx - r * 0.65, cy - r, cx + r * 0.65, cy - r, cx + r * 0.8, cy + r * 0.55], width=1.3)
            Line(points=[cx - r * 0.25, cy + r * 0.3, cx - r * 0.25, cy - r * 0.65], width=1.1)
            Line(points=[cx + r * 0.25, cy + r * 0.3, cx + r * 0.25, cy - r * 0.65], width=1.1)

    def _on_clear_logs(self, *args):
        self.log_label.text = "--- MESH ACİL DURUM & SMS AKIŞI ---\n"
        if "clear_logs" in self.callbacks:
            self.callbacks["clear_logs"]()

    def _build_custom_sms_bar(self):
        sms_box = BoxLayout(orientation="horizontal", size_hint_y=0.10, spacing=6)
        self.sms_input = TextInput(hint_text="İnternetsiz SMS mesajı yazın...", multiline=False, background_normal="", background_color=(1, 1, 1, 1), foreground_color=(0, 0, 0, 1), cursor_color=(0, 0, 0, 1))
        self.responsive_items.append((self.sms_input, 0.038))
        self.sms_input.bind(on_text_validate=self._on_send_custom_sms)
        btn_send = self._reg(Button(text="GÖNDER", size_hint_x=0.31, bold=True, background_normal="", background_color=(0.15, 0.45, 0.85, 1)), 0.028, icon="send")
        btn_send.bind(on_press=self._on_send_custom_sms)
        sms_box.add_widget(self.sms_input)
        sms_box.add_widget(btn_send)
        self.add_widget(sms_box)

    def _build_emergency_bar(self):
        grid = GridLayout(cols=2, size_hint_y=0.18, spacing=6)
        btn_trapped = self._reg(Button(text="ENKAZ ALTINDAYIM", bold=True, background_normal="", background_color=(0.75, 0.1, 0.1, 1)), 0.032, icon="trapped")
        btn_safe = self._reg(Button(text="GÜVENDEYİM", bold=True, background_normal="", background_color=(0.1, 0.55, 0.2, 1)), 0.032, icon="happy")
        self.btn_sos = self._reg(Button(text="SOS DÜDÜK & FLAŞ", bold=True, background_normal="", background_color=config.COLOR_SOS_WARNING), 0.032, icon="sos")
        self.btn_share = self._reg(Button(text="UYGULAMAYI PAYLAŞ", bold=True, background_normal="", background_color=config.COLOR_BTN_IDLE), 0.028, icon="share")
        btn_trapped.bind(on_press=lambda *x: self.callbacks["send_trapped"]())
        btn_safe.bind(on_press=lambda *x: self.callbacks["send_mesh"]("BİLGİ: GÜVENDEYİM."))
        self.btn_sos.bind(on_press=self._on_sos_toggle)
        self.btn_share.bind(on_press=self._on_share_click)
        for b in (btn_trapped, btn_safe, self.btn_sos, self.btn_share):
            grid.add_widget(b)
        self.add_widget(grid)

    def _on_share_click(self, *args):
        is_active = self.callbacks["share_apk"]()
        if self._share_wait_ev:
            self._share_wait_ev.cancel()
        if is_active:
            self.btn_share.background_color, self.btn_share.text = (0.15, 0.45, 0.85, 1), "UYGULAMA PAYLAŞILIYOR BEKLE..."
            self._share_wait_ev = Clock.schedule_once(lambda dt: (setattr(self.btn_share, "background_color", (0.75, 0.1, 0.1, 1)), setattr(self.btn_share, "text", "UYGULAMA PAYLAŞIMINI SONLANDIR")), 2.0)
        else:
            self.btn_share.background_color, self.btn_share.text = config.COLOR_BTN_IDLE, "UYGULAMAYI PAYLAŞ"

    def _on_send_custom_sms(self, *args):
        if msg := self.sms_input.text.strip():
            self.callbacks["send_mesh"](msg)
            self.sms_input.text = ""

    def _on_ptt_press(self, *args):
        self._ptt_fill, self.ptt_btn.text = config.COLOR_BTN_TALK, "KONUŞULUYOR...\n(YAYINDA)"
        self._draw_ptt_circle()
        self.callbacks["ptt_press"]()

    def _on_ptt_release(self, *args):
        self._ptt_fill, self.ptt_btn.text = config.COLOR_BTN_IDLE, "BAS - KONUŞ\n(MANDAL)"
        self._draw_ptt_circle()
        self.callbacks["ptt_release"]()

    def _on_sos_toggle(self, *args):
        self.btn_sos.text = "SOS AKTİF (DURDUR)" if self.callbacks["toggle_sos"]() else "SOS DÜDÜK & FLAŞ"

    def set_receiving_state(self, is_receiving: bool, sender_ip: str = ""):
        def _update(dt):
            if self.ptt_btn.state != "down":
                self._ptt_fill = config.COLOR_BTN_RECEIVE if is_receiving else config.COLOR_BTN_IDLE
                self.ptt_btn.text = f"SES GELİYOR...\n({sender_ip})" if is_receiving else "BAS - KONUŞ\n(MANDAL)"
                self._draw_ptt_circle()
        Clock.schedule_once(_update)

    def update_stats(self, active_count: int, seen_count: int):
        Clock.schedule_once(lambda dt: setattr(self.stats_label, "text", f"AKTİF CİHAZ : {active_count}\nACİL GÖRÜLME : {seen_count}"))

    def update_status(self, text: str):
        Clock.schedule_once(lambda dt: setattr(self.status_label, "text", text))

    def append_log(self, line: str):
        def _add(dt):
            self.log_label.text += line + "\n"
            Clock.schedule_once(lambda d: setattr(self.scroll, "scroll_y", 0), 0.02)
        Clock.schedule_once(_add)
