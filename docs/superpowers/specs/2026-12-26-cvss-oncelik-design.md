# CVSS öncelik bölümü ve e-posta tasarımı

**Amaç:** Brifingi açan kişi önce hangi CVE'ye bakacağını kaydırmadan görsün.

## Kararlar
- **Puan kaynağı:** Sürüm bilgisi için zaten sorgulanan CVE.org kaydı (CNA + CISA
  ADP `metrics`). Kayıtta birden çok v3/v4 puanı varsa en yükseği alınır; v2 ölçeği
  farklı olduğu için kullanılmaz. Model puan üretmez.
- **Eşik:** CVSS >= 9.0 (resmi "Critical" aralığı).
- **Puanı olmayan CVE** gizlenmez, "Puan yok" olarak listelenir.
- **Kapsam:** Envanterle eşleşen tüm haberler. Modelin "ürünle ilgisiz" dediği
  haberlerin CVE'leri acil uyarı üretmez.
- **Vurgu:** Konu satırında kritik CVE sayısı, en üstte kırmızı "ACİL" paneli,
  ilgili haber bloğunda "⚠️ ACİL · CVSS 9.8" etiketi. Bu haberler ilk sıraya çıkar.
- **CVE çekme:** Toplam süre bütçeli; CVE.org yavaşsa brifing puansız da gider.

## Değerlendirilen yaklaşımlar
1. Sadece kırmızı başlığa emoji: küçük, ama severite ile CVSS'i karıştırır ve
   öncelik listesi vermez.
2. **Seçilen:** üstte öncelik paneli + tam CVE tablosu + blok etiketi.
3. NVD API: daha geniş kapsam, ama hız sınırı ve yeni anahtar gerektirir.

## Test sınırları
`fetch_cve_context` (yalnız HTTP sahte), `build_cve_html`, `render_briefing_block`,
`main` (feed, model ve HTTP sahte, DRY_RUN).
