# Ek C — Middleware Karar Ağacı: Hangi Middleware Ne Zaman?

📎 **Seviye:** Referans | **Ön koşul:** Bölüm 3

---

## 1. Bu Nedir?

Fiber uygulamasına hangi middleware'in ne sırayla ekleneceğine karar verme rehberi.

---

## 2. Neden Lazım?

- Gereksiz middleware performans kaybı
- Eksik middleware güvenlik açığı
- Sıra yanlış → auth önce logger sonra sorun

---

## 3. Karar Ağacı

```
Uygulama başlatılıyor
        │
        ▼
┌─ Recover (panic yakalama) ─────────── HER ZAMAN (prod dahil)
│
├─ Request ID ────────────────────────── Prod + tracing
│
├─ Logger ────────────────────────────── Prod: evet, test: hayır
│
├─ CORS ──────────────────────────────── SPA/mobile farklı origin → EVET
│
├─ Rate Limiter ──────────────────────── Public API → EVET
│       └─ Login endpoint → EKSTRA sıkı limit
│
├─ Compress (gzip) ───────────────────── Büyük JSON response → EVET
│
├─ Helmet (security headers) ─────────── Prod → EVET
│
├─ Auth (JWT) ────────────────────────── /api/v1/auth hariç korumalı route
│
├─ RBAC ──────────────────────────────── Workspace route'ları
│
├─ CSRF ──────────────────────────────── Cookie session → EVET
│                                       Bearer JWT → HAYIR (genelde)
│
└─ pprof ─────────────────────────────── Sadece dev/staging
```

### Önerilen sıra (TaskFlow)

```go
app.Use(recover.New())
app.Use(requestid.New())
app.Use(logger.New())
app.Use(cors.New(...))
app.Use(limiter.New(...))
app.Use(helmet.New())

protected := api.Group("", authMiddleware, rbacMiddleware)
```

### Middleware seçim tablosu

| Middleware | Dev | Staging | Prod | Not |
|------------|-----|---------|------|-----|
| recover | ✓ | ✓ | ✓ | Zorunlu |
| logger | ✓ | ✓ | ✓ | JSON format prod |
| cors | ✓ | ✓ | ✓ | Spesifik origin |
| limiter | gevşek | ✓ | ✓ | Login 5/dk |
| helmet | - | ✓ | ✓ | HSTS prod |
| compress | - | ✓ | ✓ | CPU trade-off |
| auth | ✓ | ✓ | ✓ | JWT |
| csrf | - | cookie ise | cookie ise | JWT'de opsiyonel |
| pprof | ✓ | ✓ | ✗ | Güvenlik |

---

## 4. Dene

TaskFlow middleware zincirini çiz; gereksiz olanı işaretle.

---

## 7. Ödev

Kendi projen için middleware diyagramı (5 middleware gerekçeli).

---

## Sonraki Ek

→ [Ek D — HTTP durum kodu rehberi](ek-d-http-durum-kodu-rehberi-orneklerle.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
