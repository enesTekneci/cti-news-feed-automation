#!/usr/bin/env python3
"""SMTP gönderim testleri — SMTP sahte, gerçek mail atılmaz."""
import logging
import os
import smtplib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import Sayac, cti  # noqa: E402

s = Sayac()
kontrol = s.kontrol
os.environ.update(SMTP_USERNAME="u@ornek.test", SMTP_PASSWORD="x", EMAIL_FROM="u@ornek.test",
                  EMAIL_TO="ali@ornek.test, ayse@ornek.test")
cti.SMTP_RETRY_DELAY_SEC = 0
cti._write_html_preview = lambda *a: None
satirlar = []
yakala = logging.Handler()
yakala.emit = lambda kayit: satirlar.append(kayit.getMessage())
cti.log.addHandler(yakala)
gonderilen = []


class SahteSMTP:
    hatalar = []

    def __init__(self, *a, **k): pass
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def ehlo(self): pass
    def starttls(self, context): pass
    def login(self, *a): pass

    def sendmail(self, kimden, kime, mesaj):
        if self.hatalar:
            raise self.hatalar.pop(0)
        gonderilen.append(kime)


cti.smtplib.SMTP = SahteSMTP
cti.send_email("konu", "<p>x</p>")
kontrol("tüm alıcılara gider", gonderilen == [["ali@ornek.test", "ayse@ornek.test"]])

SahteSMTP.hatalar = [TimeoutError()]
cti.send_email("konu", "<p>x</p>")
kontrol("geçici hatada yeniden denenir", len(gonderilen) == 2)

SahteSMTP.hatalar = [smtplib.SMTPRecipientsRefused({"ali@ornek.test": (550, b"yok")}) for _ in range(2)]
try:
    cti.send_email("konu", "<p>x</p>")
    kontrol("tüm denemeler başarısızsa hata verir", False)
except RuntimeError as exc:
    kontrol("tüm denemeler başarısızsa hata verir", True)
    kontrol("alıcı adresi hata zincirine sızmaz", exc.__cause__ is None and exc.__context__ is None)

# GitHub Actions logları public; secret maskeleme tekil adresleri yakalamıyor
kontrol("alıcı adresleri loga yazılmaz", not any("@ornek.test" in x for x in satirlar), str(satirlar))

s.bitir()
