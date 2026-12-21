import os
import re
import threading

import certifi
os.environ["SSL_CERT_FILE"] = certifi.where()

from kivy.app import App
from kivy.clock import mainthread
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.utils import platform

KV = """
BoxLayout:
    orientation: "vertical"
    padding: dp(18)
    spacing: dp(12)
    Label:
        text: "TikTok Downloader"
        font_size: sp(28)
        bold: True
        size_hint_y: None
        height: dp(70)
    TextInput:
        id: link
        hint_text: "Tempel tautan video di sini"
        multiline: False
        size_hint_y: None
        height: dp(50)
    BoxLayout:
        size_hint_y: None
        height: dp(52)
        spacing: dp(12)
        Button:
            text: "Tempel"
            on_release: app.tempel()
        Button:
            id: unduh
            text: "Unduh"
            background_color: 1, .2, .45, 1
            on_release: app.mulai()
    ProgressBar:
        id: bar
        max: 100
        size_hint_y: None
        height: dp(20)
    Label:
        id: status
        text: "Siap"
        text_size: self.width, None
        halign: "center"
        size_hint_y: None
        height: dp(70)
    Label:
        text: "Riwayat"
        bold: True
        size_hint_y: None
        height: dp(30)
    Label:
        id: riwayat
        text: "-"
        text_size: self.size
        valign: "top"
        halign: "center"
"""

POLA = re.compile(r"https?://(?:[\w-]+\.)?tiktok\.com/\S+")


class Diam:
    def debug(self, pesan): pass
    def warning(self, pesan): pass
    def error(self, pesan): pass


class TikTokApp(App):
    def build(self):
        Window.clearcolor = (.07, .07, .11, 1)
        Window.softinput_mode = "below_target"
        return Builder.load_string(KV)

    def on_start(self):
        self.daftar = []
        if platform == "android":
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.WRITE_EXTERNAL_STORAGE])

    def tempel(self):
        self.root.ids.link.text = (Clipboard.paste() or "").strip()

    def mulai(self):
        cocok = POLA.search(self.root.ids.link.text)
        if not cocok:
            self.status("Tautan TikTok tidak valid")
            return
        self.root.ids.unduh.disabled = True
        self.root.ids.bar.value = 0
        self.status("Mengambil video...")
        threading.Thread(target=self.unduh, args=(cocok.group(0),), daemon=True).start()

    def unduh(self, url):
        try:
            import yt_dlp
            folder = self.user_data_dir
            opsi = {
                # "download" = versi resmi berwatermark, nama pembuat tetap ada
                "format": "download/best[ext=mp4]/best",
                "outtmpl": os.path.join(folder, "tiktok_%(id)s.%(ext)s"),
                "noplaylist": True,
                "quiet": True,
                "noprogress": True,
                "logger": Diam(),
                "progress_hooks": [self.kemajuan],
            }
            with yt_dlp.YoutubeDL(opsi) as ydl:
                info = ydl.extract_info(url, download=True)
                berkas = ydl.prepare_filename(info)
            nama = os.path.basename(berkas)
            if platform == "android":
                from androidstorage4kivy import SharedStorage
                if not SharedStorage().copy_to_shared(berkas):
                    raise RuntimeError("Gagal menyimpan ke galeri")
                os.remove(berkas)
            self.selesai(nama, None)
        except Exception as e:
            self.selesai(None, str(e))

    def kemajuan(self, d):
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        if total:
            self.persen(d.get("downloaded_bytes", 0) * 100 / total)

    @mainthread
    def persen(self, nilai):
        self.root.ids.bar.value = nilai

    @mainthread
    def status(self, teks):
        self.root.ids.status.text = teks

    @mainthread
    def selesai(self, nama, galat):
        self.root.ids.unduh.disabled = False
        if galat:
            self.status("Gagal: " + galat[:150])
            return
        self.root.ids.bar.value = 100
        self.status("Tersimpan di galeri (folder Movies)")
        self.daftar.insert(0, nama)
        self.root.ids.riwayat.text = "\n".join(self.daftar[:8])


if __name__ == "__main__":
    TikTokApp().run()
