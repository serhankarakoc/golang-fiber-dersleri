# Ek D — HTTP Durum Kodu Rehberi (Örneklerle)

📎 **Seviye:** Referans | **Ön koşul:** Bölüm 0.5

---

## 1. Bu Nedir?

TaskFlow API'de kullanılan **HTTP status code** rehberi — ne zaman hangi kod, Fiber'de nasıl döndürülür.

---

## 2. Neden Lazım?

- Tutarlı API sözleşmesi
- İstemci hata yönetimi
- REST best practice

---

## 3. Durum Kodu Tablosu

### 2xx Başarı

| Kod | Ad | TaskFlow örneği | Fiber |
|-----|-----|-----------------|-------|
| 200 | OK | Task listesi | `c.JSON(data)` |
| 201 | Created | Task oluşturuldu | `c.Status(201).JSON(task)` |
| 204 | No Content | Label attach | `c.SendStatus(204)` |

### 4xx İstemci hatası

| Kod | Ad | TaskFlow örneği | Fiber |
|-----|-----|-----------------|-------|
| 400 | Bad Request | Geçersiz JSON | `fiber.NewError(400, "msg")` |
| 401 | Unauthorized | Token yok/geçersiz | `fiber.ErrUnauthorized` |
| 403 | Forbidden | Viewer yazma denemesi | `fiber.NewError(403, "...")` |
| 404 | Not Found | Task yok | `fiber.NewError(404, "...")` |
| 409 | Conflict | Email zaten kayıtlı | `fiber.NewError(409, "...")` |
| 413 | Payload Too Large | 15MB dosya | `fiber.NewError(413, "...")` |
| 422 | Unprocessable | todo→done geçiş | `fiber.NewError(422, "...")` |
| 429 | Too Many Requests | Rate limit | limiter middleware |

### 5xx Sunucu hatası

| Kod | Ad | TaskFlow örneği | Fiber |
|-----|-----|-----------------|-------|
| 500 | Internal Error | DB bağlantı koptu | ErrorHandler |
| 503 | Service Unavailable | DB maintenance | `fiber.NewError(503, "...")` |

### Kod örnekleri

```go
// 400 — validation
if in.Title == "" {
    return fiber.NewError(fiber.StatusBadRequest, "title zorunlu")
}

// 401 — auth
return fiber.NewError(fiber.StatusUnauthorized, "token gerekli")

// 403 — RBAC
return fiber.NewError(fiber.StatusForbidden, "yazma yetkisi yok")

// 404 — not found
return fiber.NewError(fiber.StatusNotFound, "görev bulunamadı")

// 409 — conflict
return fiber.NewError(fiber.StatusConflict, "email kullanımda")

// 422 — business rule
return fiber.NewError(fiber.StatusUnprocessableEntity, "geçersiz durum geçişi")
```

### Yanıt formatı (tutarlı)

```json
{
  "error": {
    "code": "INVALID_TRANSITION",
    "message": "todo durumundan done'a geçilemez"
  }
}
```

---

## 4. Dene

Her status code için TaskFlow'da bir endpoint tetikle; curl ile doğrula.

---

## 7. Ödev

`docs/http-status-guide.md` — projene özel 10 senaryo ekle.

---

## Sonraki Ek

→ [Ek E — Proje klasör yapısı şablonu](ek-e-proje-klasor-yapisi-sablonu-kopyala-yapistir.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
