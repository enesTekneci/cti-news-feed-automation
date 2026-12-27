#!/usr/bin/env python3
"""Örnek verilerle GERÇEK main() akışını çalıştırıp e-postayı üretir (mail atmaz).

    python3 tests/onizleme.py     # logs/onizleme.html yazar

Feed, sayfa, model, CVE.org ve SMTP sınırları sahtedir; ağ ve secret gerekmez.
"""
import base64
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import cti  # noqa: E402

PUANLAR = {
    "CVE-2026-3001": 9.8, "CVE-2026-3002": 8.8, "CVE-2026-3003": 10.0, "CVE-2026-3004": 9.1,
    "CVE-2026-3101": 7.5, "CVE-2026-3102": 6.1, "CVE-2026-3103": 5.3, "CVE-2026-3104": 3.7,
}

# (başlık, RSS metni, model analizi | None = analiz başarısız)
ORNEKLER = [
    ("Fortigate SSL VPN flaw actively exploited CVE-2026-3002",
     "Fortigate authentication bypass actively exploited in the wild.",
     {"baslik": "Fortigate SSL VPN'de aktif istismar edilen kimlik doğrulama açığı", "severite": "YÜKSEK",
      "etkilenen_surumler": "FortiOS 7.4.0 – 7.4.6", "yamali_surumler": "FortiOS 7.4.7",
      "etkilenen_kapsam": "SSL VPN açık cihazlar", "olay_tarihi": "24 Aralık 2026",
      "ozet": "Saldırganlar 24 Aralık 2026 tarihinden beri kimlik doğrulamasını atlayıp yönetici oturumu açıyor.",
      "aksiyon": "FortiOS'u 7.4.7'ye yükselt.", "oneri": "Yönetim arayüzünü internete kapat."}),
    ("NGINX HTTP/3 module heap overflow CVE-2026-3001",
     "NGINX remote code execution vulnerability in HTTP/3.",
     {"baslik": "NGINX HTTP/3 modülünde uzaktan kod çalıştırma açığı", "severite": "ORTA",
      "etkilenen_surumler": "NGINX 1.27.0 – 1.27.3", "yamali_surumler": "NGINX 1.27.4",
      "etkilenen_kapsam": "HTTP/3 etkin sunucular",
      "ozet": "Özel hazırlanmış QUIC paketi yığın taşmasına yol açıyor; HTTP/3 açıksa uzaktan kod çalıştırılabiliyor.",
      "aksiyon": "NGINX'i 1.27.4'e yükselt, yükseltene kadar HTTP/3'ü kapat.", "oneri": "Kullanılmayan modülleri kapat."}),
    ("PHP 8.3.12 monthly security bulletin",
     "PHP 8.3.12 fixes " + " ".join([f"CVE-2026-{n}" for n in (*range(3101, 3105), *range(3201, 3209))]),
     {"baslik": "PHP aylık güvenlik bülteni", "severite": "DÜŞÜK",
      "etkilenen_surumler": "PHP 8.3.12 öncesi", "yamali_surumler": "PHP 8.3.12",
      "etkilenen_kapsam": "PHP sunucuları", "ozet": "Aylık sürüm on iki güvenlik düzeltmesi içeriyor.",
      "aksiyon": "PHP'yi 8.3.12'ye yükselt.", "oneri": "Aylık yama penceresine ekle."}),
    ("Cisco mentioned in unrelated toy robot vulnerability CVE-2026-3003",
     "Remote code execution in a toy robot.",
     {"baslik": "Oyuncak robot açığı", "severite": "DÜŞÜK", "urun_ile_ilgili_mi": False}),
    ("Cisco IOS XE web interface privilege escalation CVE-2026-3004",
     "Critical vulnerability in web interface.", None),
]


def ornek_analizler(articles, *_):
    analiz_by_baslik = {b: a for b, _, a in ORNEKLER}
    return {i: analiz_by_baslik[m["title"]] for i, m in enumerate(articles) if analiz_by_baslik.get(m["title"])}


class _Yanit:
    status_code = 200

    def __init__(self, puan):
        self._puan = puan

    def json(self):
        metrics = [{"cvssV3_1": {"baseScore": self._puan}}] if self._puan is not None else []
        surum = {"version": "17.9.1", "lessThan": "17.9.5", "status": "affected"}
        return {"containers": {"cna": {"metrics": metrics, "affected": [
            {"vendor": "Örnek", "product": "Ürün", "versions": [surum]}]}}}


def brifing_uret(ornekler=ORNEKLER) -> dict:
    """main()'i sahte sınırlarla çalıştır; gönderilecek {subject, html_body, images} döner."""
    giden = {}
    feed = [{"title": b, "link": f"https://ornek.test/{i}", "pubDate": "26 Aralık 2026",
             "parsed_date": datetime.now(timezone.utc), "description": metin}
            for i, (b, metin, _) in enumerate(ornekler)]
    sahte = {
        "fetch_all_feeds": lambda: (feed, 0),
        "fetch_article_page": lambda url: ("", ""),
        "analyze_articles": ornek_analizler,
        "send_email": lambda **k: giden.update(k),
        "DRY_RUN": False,
    }
    asil = {ad: getattr(cti, ad) for ad in sahte}
    asil_get = cti.requests.get
    for ad, deger in sahte.items():
        setattr(cti, ad, deger)
    cti.requests.get = lambda url, **_: _Yanit(PUANLAR.get(url.rsplit("/", 1)[-1]))
    try:
        cti.main()
    finally:
        cti.requests.get = asil_get
        for ad, deger in asil.items():
            setattr(cti, ad, deger)
    return giden


if __name__ == "__main__":
    mail = brifing_uret()
    govde = mail["html_body"]
    for cid, veri in mail.get("images") or []:
        govde = govde.replace(f"cid:{cid}", "data:image/jpeg;base64," + base64.b64encode(veri).decode())
    yol = cti.LOG_DIR / "onizleme.html"
    yol.write_text(govde, encoding="utf-8")
    print(f"Konu: {mail['subject']}\n{yol}")
