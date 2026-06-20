# Ders 9.2 — API Gateway Pattern

🏆 **Seviye:** Uzman  
**Süre:** ~45 dakika  
**Ön koşul:** Ders 9.1

---

## 1. Bu Nedir?

**API Gateway**, istemcilerin tek giriş noktasıdır. Arka planda birden fazla servise yönlendirir.

```
İstemci → API Gateway → auth-service
                      → task-service
                      → notification-service
```

Gateway sorumlulukları: routing, auth, rate limit, SSL termination, request aggregation.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- İstemci tek URL bilir
- Cross-cutting concern'ler merkezi (auth, CORS, logging)
- Servis iç yapısı istemciden gizlenir
- Canary/blue-green routing gateway'de

---

## 3. Nasıl Yapılır?

### Fiber ile basit gateway

```go
gateway := fiber.New()

gateway.Use(middleware.Auth(jwtSecret))
gateway.Use(middleware.RateLimit())

gateway.All("/api/v1/auth/*", proxy.Forward("http://auth-service:3001"))
gateway.All("/api/v1/tasks/*", proxy.Forward("http://task-service:3002"))
gateway.All("/api/v1/notifications/*", proxy.Forward("http://notify-service:3003"))
```

### Yönlendirme tablosu

```go
var routes = map[string]string{
    "/api/v1/auth":          "http://auth:3001",
    "/api/v1/workspaces":    "http://task:3002",
    "/api/v1/notifications": "http://notify:3003",
}
```

### Gateway vs BFF

| | API Gateway | BFF (Backend for Frontend) |
|---|-------------|---------------------------|
| Hedef | Genel API | Belirli istemci (mobil/web) |
| Aggregation | Minimal | Ekran bazlı birleştirme |
| Örnek | Kong, Traefik | Mobile-BFF, Web-BFF |

### Production seçenekleri

- **Kong / Traefik / Envoy:** Özellik zengin, config ağır
- **Fiber gateway:** Hafif, Go ekibi için özelleştirilebilir
- **Cloud:** AWS API Gateway, GCP Apigee

### Auth merkezi

```go
func GatewayAuth(c fiber.Ctx) error {
    token := extractBearer(c)
    claims, err := validateJWT(token)
    if err != nil {
        return fiber.ErrUnauthorized
    }
    c.Set("X-User-ID", claims.Subject)
    c.Set("X-User-Email", claims.Email)
    return c.Next()
}
```

Downstream servisler `X-User-ID` header'ına güvenir (mTLS ile).
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. İki minimal Fiber servis (3001, 3002) + gateway (3000) kur.
2. Gateway'den auth ve task endpoint'ine proxy.
3. Gateway'de rate limit; downstream'de yok — farkı gözlemle.
4. Yanlış path → gateway 404.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Gateway'de iş mantığı | Sadece cross-cutting; domain logic serviste |
| Single point of failure | Gateway HA (en az 2 instance) |
| Timeout zinciri | Her hop için timeout; cascade failure önle |
| Header injection | Downstream'e güvenilir header set |
| Monolith'te gereksiz gateway | Tek serviste gateway katmanı ekleme |

---

## 6. Mini Quiz

**S1:** Gateway neden SSL termination yapar?

**S2:** BFF ne zaman gerekir?

**S3:** `X-User-ID` header güvenli mi?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Servisler HTTP ile iç network'te; TLS gateway'de sonlanır.

**C2:** Mobil ve web farklı veri şekline ihtiyaç duyduğunda.

**C3:** Sadece internal network + mTLS/servis auth ile güvenli.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

3 servisli minimal gateway PoC. README'de routing tablosu.

---

## Sonraki Ders

→ [Ders 9.3 — Event-driven architecture (NATS pub/sub)](09-03-event-driven-architecture-nats-pub-sub.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
