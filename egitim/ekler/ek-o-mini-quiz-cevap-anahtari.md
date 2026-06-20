# Ek O — Mini Quiz Cevap Anahtarı (Bölüm 8–9 Özet)

📎 **Seviye:** Referans | **Ön koşul:** Bölüm 8–9

---

## 1. Bu Nedir?

Bölüm 8 (TaskFlow capstone) ve Bölüm 9 (uzmanlık) derslerindeki mini quiz sorularının **özet cevap anahtarı**.

---

## 2. Neden Lazım?

- Öz değerlendirme
- Sınav/mülakat hazırlığı
- Hızlı tekrar

---

## 3. Bölüm 8 Özet Cevaplar

| Ders | Soru | Kısa cevap |
|------|------|------------|
| 8.1 | FR vs NFR | FR davranış; NFR kalite kısıtı |
| 8.1 | viewer task oluşturur mu? | Hayır, 403 |
| 8.2 | workspace silinince tasks? | CASCADE silinir |
| 8.3 | internal/ anlamı? | Dış import yasak |
| 8.4 | migrate.ErrNoChange? | Zaten güncel, hata değil |
| 8.5 | env vs .env öncelik? | Ortam değişkeni kazanır |
| 8.6 | access vs refresh ömür? | Kısa vs uzun |
| 8.7 | rol nerede? | workspace_members.role |
| 8.8 | slug neden? | URL-dostu benzersiz isim |
| 8.9 | status PUT ile değişmez? | Durum makinesi kuralı |
| 8.10 | task_labels ilişki? | Çoka-çok |
| 8.11 | yorum silme yetkisi? | Yazar veya admin |
| 8.12 | presigned URL? | Süreli imzalı indirme |
| 8.13 | SSE format? | event:\n data:\n\n |
| 8.14 | email neden background? | HTTP bloklamasın |
| 8.15 | JWT'de CSRF? | Düşük risk (Bearer) |
| 8.16 | audit append-only? | Değiştirilemez geçmiş |
| 8.17 | OpenAPI vs Swagger UI? | Spec vs görselleştirme |
| 8.18 | unit vs integration? | Mock vs gerçek DB |
| 8.19 | CI'da postgres service? | Integration test |
| 8.20 | container'da localhost? | Service adı kullan |
| 8.21 | p95? | %95 istek bu sürenin altında |
| 8.22 | liveness vs readiness? | Ölü mü / trafik almaya hazır mı |
| 8.23 | v3 handler imzası? | fiber.Ctx (pointer değil) |

---

## 4. Bölüm 9 Özet Cevaplar

| Ders | Soru | Kısa cevap |
|------|------|------------|
| 9.1 | TaskFlow MVP monolith? | Küçük ekip, hızlı teslim |
| 9.2 | Gateway SSL termination? | İç network HTTP |
| 9.3 | JetStream neden? | Kalıcı mesaj, at-least-once |
| 9.4 | CQRS read model? | Denormalize hızlı okuma |
| 9.5 | RLS avantajı? | DB seviyesi tenant izolasyonu |
| 9.6 | Go .so plugin risk? | Versiyon kırılganlığı |
| 9.7 | kill switch? | Opsiyonel acil kapatma |
| 9.8 | expand-contract? | Uyumlu şema geçişi |
| 9.9 | graceful degradation? | Redis ölü → DB'den oku |
| 9.10 | gRPC dış dünyaya? | Hayır, iç iletişim |
| 9.11 | GraphQL N+1? | DataLoader ile batch |
| 9.12 | ideal PR boyutu? | < 400 satır |
| 9.13 | borç faizi? | Ertelemenin biriken maliyeti |
| 9.14 | p95 budget CI? | benchstat regression |
| 9.15 | IDOR? | Başka tenant kaynağına erişim |
| 9.16 | 5×25 pool? | 125 DB bağlantısı |
| 9.17 | SSE leak? | Unsubscribe unutma |
| 9.18 | GOMEMLIMIT? | Soft memory limit |
| 9.19 | Fiber routing? | Radix tree |
| 9.20 | ilk PR boyutu? | < 50 satır doc/test |

---

## 5. Genel Değerlendirme

| Skor | Seviye |
|------|--------|
| %90+ | Capstone hazır, portfolyo seviyesi |
| %70–89 | Tekrar: zayıf dersleri oku |
| <%70 | İlgili bölümü baştan |

---

## 7. Ödev

Tüm quizleri kapalı kitap çöz; skorunu `notlarim/quiz-score.md`'ye yaz.

---

## Sonraki Ek

→ [Ek P — Ödev projeleri listesi](ek-p-odev-projeleri-listesi-20-kucuk-proje.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
