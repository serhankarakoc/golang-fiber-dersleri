# Ders 2.7.2 — GET/POST/PUT/DELETE istekleri

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.7.1

---

## 1. Bu Nedir?

v3 client axios-style kısayollar sunar: `Get`, `Post`, `Put`, `Delete` — base URL ve default header client'ta tanımlı kalır.

---

## 2. Neden Lazım?

Her outbound çağrıda boilerplate azaltır.
REST microservice mesh'te standart CRUD dış çağrıları bu API ile okunaklı olur.

---

## 3. Nasıl Yapılır?

```go
cc := client.New().SetBaseURL("https://api.example.com")

// GET
resp, err := cc.Get("/users/1")
if err != nil { return err }
defer resp.Close()

// POST JSON
resp, err = cc.Post("/users", client.Config{
    Body: map[string]any{"name": "Ayse"},
})

// PUT
resp, err = cc.Put("/users/1", client.Config{Body: fiber.Map{"name": "Ayse Y."}})

// DELETE
resp, err = cc.Delete("/users/1")
```

---

## 4. Dene

httpbin veya mock server'a dört metodu sırayla gönder; status kodlarını logla.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| resp.Close unutmak | defer resp.Close() ile connection leak önle |
| Error HTTP status'i success sanmak | resp.StatusCode() kontrol et |

---

## 6. Mini Quiz

**S1:** POST body nasıl?

**S2:** Base URL nerede?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `client.Config{Body: struct/map}`
**C2:** client.New().SetBaseURL(...)

</details>

---

## 7. Ödev

User CRUD proxy handler yaz; inbound Fiber → outbound client CRUD.

---

## Sonraki Ders

→ [Ders 2.7.3 — Client config](07-03-header-query-body-timeout-ayarlari.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
