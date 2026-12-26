#!/usr/bin/env python3
"""Gemini hata davranışı testleri — istemci sahte, ağsız."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import Sayac, cti  # noqa: E402

s = Sayac()
kontrol = s.kontrol
cti._MODEL_MIN_INTERVAL = 0
MAKALELER = [{"title": f"haber-{i}", "link": f"l{i}", "rss_metni": "metin"} for i in range(4)]


class ApiHatasi(Exception):
    def __init__(self, code, mesaj):
        super().__init__(f"{code} {mesaj}")
        self.code = code


def calistir(davranis):
    """davranis(model, prompt) -> istisna | None. (sonuçlar, çağrılar) döner."""
    cagrilar = []

    def generate_content(model, contents, config):
        cagrilar.append((model, contents))
        hata = davranis(model, contents)
        if hata:
            raise hata
        return SimpleNamespace(text=json.dumps({"baslik": " iki \n boşluk "}))

    cti.genai.Client = lambda **_: SimpleNamespace(models=SimpleNamespace(generate_content=generate_content))
    return cti.analyze_articles(MAKALELER, {}), cagrilar


sonuc, _ = calistir(lambda m, p: None)
kontrol("tüm haberler analiz edilir", set(sonuc) == {0, 1, 2, 3})
kontrol("model metnindeki fazla boşluk temizlenir", sonuc[0]["baslik"] == "iki boşluk")

sonuc, cagrilar = calistir(lambda m, p: ApiHatasi(400, "INVALID_ARGUMENT") if "haber-1" in p else None)
kontrol("tek haberin 400 hatası diğerlerini düşürmez", set(sonuc) == {0, 2, 3}, str(set(sonuc)))
kontrol("400 alan haber kotayı yakarak yeniden denenmez", sum("haber-1" in p for _, p in cagrilar) == 1)

try:
    calistir(lambda m, p: ApiHatasi(400, "API key not valid. API_KEY_INVALID"))
    kontrol("geçersiz API anahtarı hata verir", False)
except RuntimeError:
    kontrol("geçersiz API anahtarı hata verir", True)

sonuc, _ = calistir(lambda m, p: ApiHatasi(429, "RESOURCE_EXHAUSTED") if m in cti.ANALYSIS_MODELS else None)
kontrol("birincil kota dolunca yedek modeller devralır", set(sonuc) == {0, 1, 2, 3})

s.bitir()
