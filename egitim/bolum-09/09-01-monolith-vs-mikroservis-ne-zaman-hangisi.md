# Ders 9.1 — Monolith vs Mikroservis: Ne Zaman Hangisi?

🏆 **Seviye:** Uzman  
**Süre:** ~50 dakika  
**Ön koşul:** Bölüm 8 capstone (tercihen)

---

## 1. Bu Nedir?

**Monolith:** Tüm uygulama tek deploy biriminde (TaskFlow gibi).  
**Mikroservis:** Her iş alanı ayrı servis, ayrı deploy (auth-service, task-service, notification-service).

```
Monolith:  [ API + Auth + Tasks + Notify ] → tek binary
Mikroservis: [Auth] [Tasks] [Notify] → ayrı binary'ler, HTTP/gRPC ile konuşur
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Yanlış mimari seçimi en pahalı teknik borçtur. "Netflix mikroservis kullanıyor" diye 3 kişilik ekibe mikroservis dayatmak operasyonel felakettir.

---

## 3. Nasıl Yapılır?

### Karar matrisi

| Faktör | Monolith tercih | Mikroservis tercih |
|--------|-----------------|-------------------|
| Ekip boyutu | < 15 geliştirici | Çok ekip, bağımsız deploy |
| Domain karmaşıklığı | Orta | Yüksek, sınırlı bağlam (bounded context) |
| Ölçek ihtiyacı | Homojen | Heterojen (sadece notify ölçeklenir) |
| Operasyon olgunluğu | Düşük-orta | Yüksek (K8s, observability) |
| Time-to-market | Hızlı MVP | Yavaş başlangıç |

### TaskFlow örneği

MVP monolith doğru seçim:
- Tek repo, tek CI, tek deploy
- Modüler paketler (`internal/service`, `internal/handler`)
- Gelecekte `notification` paketi ayrı servise çıkarılabilir (**modular monolith**)

### Mikroservise geçiş tetikleyicileri

1. Notification servisi günde 10M event işliyor → ayrı ölçekle
2. Auth ekibi bağımsız release istiyor
3. Farklı SLA: auth %99.99, analytics %99

### Strangler Fig pattern

```
Eski monolith ──→ API Gateway ──→ Yeni task-service
                      │
                      └──→ Hâlâ monolith (geçiş süreci)
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. TaskFlow'u 3 bounded context'e böl: Identity, Work Management, Notification.
2. Hangi context'in önce ayrılacağını yaz ve gerekçelendir.
3. 5 kişilik startup ve 200 kişilik şirket için ayrı karar ver.
4. `notlarim/9.1.md`: "Monolith seçiyorum çünkü..." 5 cümle.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Erken mikroservis | Önce monolith; ihtiyaç kanıtlanınca böl |
| Distributed monolith | Ayrı servisler ama sıkı coupling |
| Network latency görmezden gelmek | Her çağrı +1-5ms; chatty API tehlikeli |
| Veri sahipliği belirsiz | Her servis kendi DB'si (database per service) |
| Operasyon ekibi yokken K8s | Managed PaaS veya monolith |

---

## 6. Mini Quiz

**S1:** Modular monolith nedir?

**S2:** TaskFlow MVP neden monolith?

**S3:** Strangler Fig pattern ne zaman kullanılır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Tek deploy ama paket sınırları net; gelecekte servise dönüşebilir.

**C2:** Küçük ekip, hızlı MVP, düşük operasyon yükü.

**C3:** Monolith'ten mikroservise kademeli geçişte.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

`docs/architecture-decision-record-001.md` (ADR): Monolith vs mikroservis kararı — bağlam, karar, sonuçlar.

---

## Sonraki Ders

→ [Ders 9.2 — API Gateway pattern](09-02-api-gateway-pattern.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
