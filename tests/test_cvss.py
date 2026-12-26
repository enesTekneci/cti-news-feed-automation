#!/usr/bin/env python3
"""CVSS testleri — puanın CVE kaydından alınması ve e-postada gösterimi.
Ağsız: yalnızca HTTP, feed ve model sınırları sahte."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import Sayac, cti  # noqa: E402

s = Sayac()
kontrol = s.kontrol


def kayit(cna=(), adp=()):
    """Gerçek CVE.org kaydının iskeleti; metrics öğeleri olduğu gibi verilir."""
    return {"containers": {"cna": {"metrics": list(cna)}, "adp": [{"metrics": list(adp)}]}}


KAYITLAR = {
    # CVE-2024-3400 biçimi: puan CNA'da
    "CVE-2026-1001": kayit(cna=[{"cvssV3_1": {"baseScore": 10}}]),
    # Log4Shell biçimi: CNA'da yalnız serbest metin, puan CISA ADP'de
    "CVE-2026-1002": kayit(cna=[{"other": {"type": "unknown"}}],
                           adp=[{"cvssV3_1": {"baseScore": 9.8}}, {"other": {"type": "kev"}}]),
    "CVE-2026-1003": kayit(cna=[{"cvssV3_1": {"baseScore": 8.8}, "cvssV4_0": {"baseScore": 9.3}}]),
    "CVE-2026-1004": kayit(cna=[{"cvssV2_0": {"baseScore": 10.0}}]),
    "CVE-2026-1005": kayit(cna=[{"cvssV3_1": {"baseScore": "bozuk"}}]),
    "CVE-2026-1006": kayit(cna=[{"cvssV3_1": {"baseScore": 5.4}}]),
}


class Yanit:
    def __init__(self, veri):
        self.status_code = 200 if veri else 404
        self._veri = veri

    def json(self):
        return self._veri


def sahte_get(url, **_):
    return Yanit(KAYITLAR.get(url.rsplit("/", 1)[-1]))


def test_puanlar_kayittan_alinir():
    makale = {"title": "Bülten", "link": "l1", "rss_metni": " ".join([*KAYITLAR, "CVE-2026-1099"])}
    _, _, puanlar = cti.fetch_cve_context([makale], {})
    kontrol("puan CNA kaydından alınır", puanlar.get("CVE-2026-1001") == 10.0)
    kontrol("CNA'da yoksa CISA ADP puanı alınır", puanlar.get("CVE-2026-1002") == 9.8)
    kontrol("birden çok puanda en yükseği alınır", puanlar.get("CVE-2026-1003") == 9.3)
    kontrol("haber başına ilk 3 ile SINIRLI DEĞİL", puanlar.get("CVE-2026-1006") == 5.4)
    kontrol("v2, bozuk puan ve bulunamayan kayıt puansız kalır",
            not {"CVE-2026-1004", "CVE-2026-1005", "CVE-2026-1099"} & set(puanlar), str(puanlar))


def test_metnin_ilerisindeki_cve():
    metin = "x" * 8000 + " CVE-2026-1001"
    kontrol("modelin okuduğu metnin tamamındaki CVE'ler bulunur",
            cti.makale_cveleri({"title": "", "rss_metni": metin}) == ["CVE-2026-1001"])


def test_yavas_servis_brifingi_bekletmez():
    eski_get, eski_butce = cti.requests.get, getattr(cti, "CVE_TOTAL_BUDGET_SEC", None)

    def yavas(url, **_):
        time.sleep(0.2)
        return Yanit(None)

    cti.requests.get, cti.CVE_TOTAL_BUDGET_SEC = yavas, 0.3
    try:
        cveler = " ".join(f"CVE-2025-{5000 + i}" for i in range(80))
        basla = time.monotonic()
        _, liste, _ = cti.fetch_cve_context([{"title": "", "link": "l", "rss_metni": cveler}], {})
        gecen = time.monotonic() - basla
        # Bütçesiz: 80 istek / 8 işçi * 0.2 sn = 2 sn
        kontrol("toplam süre bütçesi uygulanır", gecen < 1.2, f"{gecen:.1f} sn")
        kontrol("puanı alınamayan CVE'ler listede kalır", len(liste["l"]) == 80)
    finally:
        cti.requests.get, cti.CVE_TOTAL_BUDGET_SEC = eski_get, eski_butce


HABERLER = [
    {"title": "FortiOS <açığı>", "link": "https://ornek.test/1", "matched_product": "fortigate"},
    {"title": "Ubuntu bülteni", "link": "https://ornek.test/2", "matched_product": "ubuntu"},
]
CVE_LISTESI = {
    "https://ornek.test/1": ["CVE-2026-2001", "CVE-2026-2002"],
    "https://ornek.test/2": ["CVE-2026-2003", "CVE-2026-2002", "CVE-2026-2004", "CVE-2026-2005"],
}
PUANLAR = {"CVE-2026-2001": 8.9, "CVE-2026-2002": 9.0, "CVE-2026-2003": 5.5, "CVE-2026-2004": 9.8}


def test_cve_bolumu():
    h = cti.build_cve_html(HABERLER, CVE_LISTESI, PUANLAR)
    acil, diger = h.split("Diğer CVE")
    kontrol("9.0 ve üzeri ACİL panelinde", "ACİL" in acil and "CVE-2026-2002" in acil and "CVE-2026-2004" in acil)
    kontrol("8.9 ACİL panelinde DEĞİL", "CVE-2026-2001" not in acil and "CVE-2026-2001" in diger)
    kontrol("en yüksek puan önce", acil.index("CVE-2026-2004") < acil.index("CVE-2026-2002")
            and diger.index("CVE-2026-2001") < diger.index("CVE-2026-2003"))
    kontrol("iki haberde geçen CVE bir kez listelenir", h.count(">CVE-2026-2002<") == 1)
    kontrol("puanı bilinmeyen CVE gizlenmez", "Puan yok" in diger and "CVE-2026-2005" in diger)
    kontrol("haber başlığı escape edilir", "FortiOS &lt;açığı&gt;" in h and "<açığı>" not in h)

    sakin = cti.build_cve_html(HABERLER[:1], CVE_LISTESI, {"CVE-2026-2001": 8.9})
    kontrol("kritik CVE yoksa ACİL paneli yok", "ACİL" not in sakin and "CVE-2026-2001" in sakin)
    kontrol("hiç CVE yoksa bölüm yok", cti.build_cve_html(HABERLER, {}, {}) == "")


def test_haber_blogu():
    analiz = {"baslik": "Başlık", "severite": "ORTA"}
    cveler = ["CVE-2026-2003", "CVE-2026-2004"]
    h = cti.render_briefing_block(HABERLER[1], analiz, None, cveler, PUANLAR)
    kontrol("kritik CVE'li haber ACİL etiketi ve en yüksek puanı taşır", "ACİL · CVSS 9.8" in h)
    kontrol("CVE satırında puan yazar, yüksek olan önce",
            h.index("CVE-2026-2004 (9.8)") < h.index("CVE-2026-2003 (5.5)"))
    kontrol("kritik CVE yoksa ACİL etiketi yok",
            "ACİL" not in cti.render_briefing_block(HABERLER[1], analiz, None, cveler[:1], PUANLAR))


cti.requests.get = sahte_get
for test in [v for k, v in list(globals().items()) if k.startswith("test_")]:
    test()

s.bitir()
