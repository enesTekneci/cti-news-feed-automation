#!/usr/bin/env python3
"""Envanter eşleştirme ve yinelenen haber eleme testleri. Ağsız."""
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import REPO_KOKU, Sayac, cti  # noqa: E402

s = Sayac()
kontrol = s.kontrol


def eslesen(*haberler):
    return [m["title"] for m in cti.match_articles(
        [{"title": b, "description": m, "link": b} for b, m in haberler])]


kontrol("envanterdeki ürün eşleşir", len(eslesen(("Fortigate RCE CVE-2026-1", "remote code execution"))) == 1)
kontrol("envanterde olmayan ürün eşleşmez", eslesen(("Acme router RCE", "remote code execution")) == [])
kontrol("güvenlik sinyali olmayan haber elenir", eslesen(("Fortigate new office", "a party")) == [])
kontrol("dosya uzantısı ürün sayılmaz", eslesen(("Acme RCE in index.php", "remote code execution")) == [])

ayni = [("Fortigate SSL VPN zero-day exploited in attacks CVE-2026-1111", "zero-day"),
        ("Fortigate SSL VPN zero-day exploited in attacks", "zero-day")]
kontrol("aynı haberin tekrarı elenir", len(eslesen(*ayni)) == 1)
kontrol("benzer başlıklı ama FARKLI CVE'li haber elenmez", len(eslesen(
    ("CVE-2026-1111 | PHP up to 8.3.1 libxml parser memory corruption", "cve-2026-1111"),
    ("CVE-2026-2222 | PHP up to 8.3.1 libxml parser memory corruption", "cve-2026-2222"))) == 2)
kontrol("ortak CVE'nin yanında yeni CVE getiren haber elenmez", len(eslesen(
    ("Fortigate firmware flaw", "CVE-2026-1111 rce"),
    ("Two bugs hit Cisco and others today", "CVE-2026-1111 CVE-2026-2222 rce in Fortigate 7.4.1"))) == 2)
kontrol("hiç yeni CVE getirmeyen haber elenir", len(eslesen(
    ("Fortigate firmware flaw", "CVE-2026-1111 rce"),
    ("Researchers publish analysis for Cisco", "CVE-2026-1111 rce"))) == 1)

bos = subprocess.run([sys.executable, "-c", "import cti_automation"], cwd=REPO_KOKU, capture_output=True,
                     env={**os.environ, "INVENTORY_JSON": "[]"})
kontrol("boş envanter sessizce 'tehdit yok' üretmez, hata verir",
        bos.returncode != 0 and b"INVENTORY_JSON" in bos.stderr)

s.bitir()
