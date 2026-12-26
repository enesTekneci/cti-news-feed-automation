---
name: eposta-onizle
description: Brifing e-postasını örnek verilerle üretip görsel olarak kontrol eder. E-posta şablonu, render_briefing_block, build_tablo_html veya CVSS gösterimi değiştiğinde kullan.
---

1. `venv/bin/python tests/onizleme.py` çalıştır. Gerçek `main()` akışını sahte feed, model ve SMTP ile yürütür; mail atmaz.
2. Üretilen `logs/onizleme.html` dosyasını tarayıcıda 700 px ve 375 px genişlikte aç.
3. Kontrol et: zafiyet tablosu en üstte, satırlar ilgili habere iniyor, yatay taşma yok, puansız CVE'ler haberin içinde, Türkçe karakterler düzgün.
4. Tablo kullan; tekrarlanan stilleri `EMAIL_TEMPLATE` içindeki `<style>` bloğuna, zemin ve yazı renklerini satır içine yaz; e-posta istemcileri flexbox, grid ve harici CSS'i desteklemez.
5. Gmail yaklaşık 102 KB üstündeki HTML'in sonunu gizler; blok başına eklenen her bayt haber sayısıyla çarpılır.
