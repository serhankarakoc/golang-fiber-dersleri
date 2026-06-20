# Ders 1.5.9 — Hata yönetimi en iyi uygulamalar (best practices)

🟡 **Seviye:** Orta  
**Süre:** ~45 dakika  
**Modül:** Modül 1.5 — Hata Yönetimi

---

## 1. Bu Nedir?

Modül 1.5 boyunca öğrendiklerinin **production'da nasıl birleştirileceğini** özetleyen rehber dersidir. Tek bir sihirli fonksiyon yok; tutarlı **ilkeler** ve **kalıplar** vardır:

```
Hata oluş → Bağlam ekle (wrap) → Uygun seviyede handle et → Log/metric → Kullanıcıya güvenli mesaj
```

Go topluluğunun kabul görmüş kuralları:

1. Hataları **gizleme** — `_` ile yutma
2. Hataları **zenginleştir** — `%w` + anlamlı mesaj
3. **Bir kez handle et** — ya logla ya döndür, ikisini karıştırma
4. **Sentinel / custom type** ile programatik karar ver
5. **panic** sadece bug veya init
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Kötü hata yönetimi production'da üç belirti gösterir:

- **Gece yarısı debug:** "internal error" log'u, kök neden yok
- **Sessiz veri kaybı:** `_, _ = db.Exec(...)` — hata yutulmuş
- **Yanlış HTTP status:** 500 dönülen 404 durumu

İyi hata yönetimi observability (log, trace, metric) ile birleşince MTTR (Mean Time To Repair) düşer.

---

## 3. Nasıl Yapılır?

### Katman sorumluluğu

```go
// repo: teknik detay, DB hatasını domain'e çevir
func (r *Repo) Find(id int) (*User, error) {
    row := r.db.QueryRow("SELECT ... WHERE id=$1", id)
    var u User
    if err := row.Scan(&u.ID, &u.Name); err != nil {
        if errors.Is(err, sql.ErrNoRows) {
            return nil, ErrNotFound
        }
        return nil, fmt.Errorf("repo Find id=%d: %w", id, err)
    }
    return &u, nil
}

// service: iş kuralı bağlamı
func (s *Service) GetProfile(id int) (*Profile, error) {
    user, err := s.repo.Find(id)
    if err != nil {
        return nil, fmt.Errorf("profil yuklenemedi: %w", err)
    }
    return toProfile(user), nil
}

// handler: HTTP eşlemesi, kullanıcı mesajı
func (h *Handler) GetProfile(c *fiber.Ctx) error {
    id, err := c.ParamsInt("id")
    if err != nil {
        return c.Status(400).JSON(fiber.Map{"error": "gecersiz id"})
    }
    profile, err := h.svc.GetProfile(id)
    if errors.Is(err, ErrNotFound) {
        return c.Status(404).JSON(fiber.Map{"error": "profil bulunamadi"})
    }
    if err != nil {
        slog.Error("profil hatasi", "err", err, "id", id)
        return c.Status(500).JSON(fiber.Map{"error": "sunucu hatasi"})
    }
    return c.JSON(profile)
}
```

### Loglama kuralları

```go
// Kotu — hem log hem return (ust katman tekrar loglar)
func bad() error {
    err := doWork()
    if err != nil {
        log.Println(err)
        return err
    }
    return nil
}

// Iyi — ya logla (en ust) ya da wrap edip don
func good() error {
    if err := doWork(); err != nil {
        return fmt.Errorf("islem basarisiz: %w", err)
    }
    return nil
}
```

### slog ile yapılandırılmış log (Go 1.21+)

```go
slog.Error("istek basarisiz",
    "err", err,
    "user_id", id,
    "request_id", reqID,
)
```

### Kullanıcıya güvenli mesaj

| Log (detaylı) | API yanıtı (genel) |
|---------------|-------------------|
| `sql: connection refused host=10.0.0.5` | `"sunucu gecici olarak kullanilamiyor"` |
| `validation [email]: invalid format` | `"email gecersiz"` |

Internal detayları asla JSON response'a sızdırma.

### Hata sınıflandırma özeti

```
Sentinel (ErrNotFound)     → errors.Is  → HTTP 404
Custom type (ValidationError) → AsType   → HTTP 400 + alan listesi
Bilinmeyen                 → log + 500
Temporary (Retryable)      → retry policy
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-5-9/` altında mini üç katmanlı proje kur: `repo`, `service`, `handler`.
2. En az iki sentinel ve bir custom validation error kullan.
3. Her katmanda wrap; handler'da `Is` / `AsType` ile doğru HTTP status dön.
4. `slog` veya `log` ile sadece handler'da (veya middleware'de) logla.
5. curl ile 200, 404, 400, 500 senaryolarını test et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Her katmanda log | Tek yerde (boundary) logla |
| `%v` wrap | `%w` kullan |
| String parse ile hata tipi | `Is` / `AsType` |
| panic ile iş kuralı | error return |
| Boş `if err != nil {}` | Handle et veya return |
| Testlerde hata kontrolü yok | `if err != nil { t.Fatal(err) }` |

---

## 6. Mini Quiz

**S1:** "Log once at the boundary" ne demek?  
**S2:** Handler'da `errors.Is(err, ErrNotFound)` sonrası ne dönersin?  
**S3:** Wrap derinliği sınırsız olmalı mı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hatayı en uygun sınırda (genelde handler/middleware) bir kez logla; ara katmanlar wrap edip iletsin.  
**C2:** 404 + kullanıcı dostu mesaj; internal detay log'da kalır.  
**C3:** Hayır; her katman bir bağlam eklemeli, gereksiz tekrar yapılmamalı.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Modül 1.5'teki tüm konuları kullanan **tek bir mini API** yaz (3 endpoint).
- README'de hata akış diyagramı (metin veya mermaid) ekle.
- Bilinçli bir anti-pattern (panic, `%v`, string parse) bırak; düzeltilmiş versiyonla karşılaştır.
- Commit: `ders 1.5.9: hata-yonetimi-best-practices`

---

## Sonraki Ders

→ [Ders 1.6.1 — Goroutine — go func() ile paralel çalıştırma](06-01-goroutine-go-func-ile-paralel-calistirma.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
