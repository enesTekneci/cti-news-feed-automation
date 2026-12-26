#!/usr/bin/env python3
"""Ağ güvenliği testleri — iç ağa istek (SSRF) ve indirme tavanı.
Yalnızca bu makinedeki geçici HTTP sunucusunu kullanır."""
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import Sayac, cti  # noqa: E402

s = Sayac()
kontrol = s.kontrol
istekler = []


class Sunucu(BaseHTTPRequestHandler):
    def do_GET(self):
        istekler.append(self.path)
        if self.path == "/yonlendir":
            self.send_response(302)
            self.send_header("Location", f"http://127.0.0.1:{PORT}/gizli")
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        if self.path == "/dev":
            try:
                for _ in range(400):
                    self.wfile.write(b"<p>" + b"a" * 65536)
            except OSError:
                istekler.append("kesildi")
        else:
            self.wfile.write("<p>Güvenlik açığı</p>".encode())

    def log_message(self, *_):
        pass


sunucu = HTTPServer(("127.0.0.1", 0), Sunucu)
PORT = sunucu.server_port
threading.Thread(target=sunucu.serve_forever, daemon=True).start()

for ad, url in {
    "onluk IP yazımı": f"http://2130706433:{PORT}/onluk",
    "kullanıcı adı arkasına gizlenmiş IP": f"http://ornek@127.0.0.1:{PORT}/kullanici",
    "iç ağa çözülen alan adı": f"http://localhost.:{PORT}/alan",
}.items():
    istekler.clear()
    cti.fetch_article_page(url)
    cti.process_image(url, "")
    kontrol(f"iç ağa istek gitmez: {ad}", not istekler, str(istekler))

# Yönlendirme: ilk adres "dış" sayılır, hedefi iç ağdır
asil = getattr(cti, "_genel_adres_mi", None)
cti._genel_adres_mi = lambda host: host == "localhost"
istekler.clear()
cti.fetch_article_page(f"http://localhost:{PORT}/yonlendir")
kontrol("yönlendirmenin iç ağdaki hedefine istek gitmez", istekler == ["/yonlendir"], str(istekler))

metin, _ = cti.fetch_article_page(f"http://localhost:{PORT}/normal")
kontrol("charset belirtilmemiş sayfa UTF-8 okunur", metin == "Güvenlik açığı", metin)
istekler.clear()
cti.fetch_article_page(f"http://localhost:{PORT}/dev")
bitis = time.monotonic() + 5
while "kesildi" not in istekler and time.monotonic() < bitis:
    time.sleep(0.05)
kontrol("dev sayfa tavanda kesilir", "kesildi" in istekler, str(istekler))
cti._genel_adres_mi = asil

s.bitir()
