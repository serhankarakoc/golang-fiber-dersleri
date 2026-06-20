# Ders 2.8.5 — context.Context destekli storage metodları

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.8.4

---

## 1. Bu Nedir?

Fiber v3 storage sürücüleri, klasik `Get/Set/Delete/Reset` metodlarına ek olarak **context-aware** karşılıklar sunar:

| Klasik | Context destekli |
|--------|------------------|
| `Get(key)` | `GetWithContext(ctx, key)` |
| `Set(key, val, exp)` | `SetWithContext(ctx, key, val, exp)` |
| `Delete(key)` | `DeleteWithContext(ctx, key)` |
| `Reset()` | `ResetWithContext(ctx)` |

Context sayesinde istek iptali, deadline ve izleme (tracing) bilgisi depolama katmanına taşınır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

HTTP handler zaten `c.Context()` ile bir `context.Context` taşır. Yavaş Redis sorgusu istemci bağlantısı kapandıktan sonra devam ederse kaynak israfı olur. `GetWithContext` ile:

- İstemci isteği iptal edince storage çağrısı da durur
- `context.WithTimeout` ile sorgu süresi sınırlanır
- OpenTelemetry span'leri context üzerinden propagate edilir

---

## 3. Nasıl Yapılır?

### Handler içinde context ile okuma

```go
app.Get("/profil/:id", func(c fiber.Ctx) error {
    ctx := c.Context()

    // Storage çağrısına 500ms deadline
    ctx, cancel := context.WithTimeout(ctx, 500*time.Millisecond)
    defer cancel()

    key := "profil:" + c.Params("id")
    data, err := store.GetWithContext(ctx, key)
    if err != nil {
        return c.Status(503).JSON(fiber.Map{"hata": "depolama zaman aşımı"})
    }
    if data == nil {
        return c.Status(404).JSON(fiber.Map{"hata": "bulunamadı"})
    }
    return c.Send(data)
})
```

### Yazma ve silme

```go
func kaydetProfil(c fiber.Ctx, store fiber.Storage, id string, body []byte) error {
    ctx := c.Context()
    key := "profil:" + id
    return store.SetWithContext(ctx, key, body, time.Hour)
}

func silProfil(c fiber.Ctx, store fiber.Storage, id string) error {
    ctx := c.Context()
    return store.DeleteWithContext(ctx, "profil:"+id)
}
```

### Özel storage'da WithContext implementasyonu

```go
func (s *MapStorage) GetWithContext(ctx context.Context, key string) ([]byte, error) {
    select {
    case <-ctx.Done():
        return nil, ctx.Err()
    default:
        return s.Get(key)
    }
}

func (s *MapStorage) SetWithContext(ctx context.Context, key string, val []byte, exp time.Duration) error {
    select {
    case <-ctx.Done():
        return ctx.Err()
    default:
        return s.Set(key, val, exp)
    }
}
```

### Shutdown sırasında Reset

```go
app.Hooks().OnPostShutdown(func() error {
    ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
    defer cancel()
    return store.ResetWithContext(ctx)
})
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Redis'e yapay gecikme ekleyerek (veya yanlış host) `GetWithContext` + 100ms timeout dene; `context.DeadlineExceeded` yakala.
2. İstemci isteğini curl ile erken kes; context iptalinin loglandığını gözlemle.
3. Klasik `Get` ile `GetWithContext` arasındaki davranış farkını not al.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| `context.Background()` ile handler'da çağırmak | `c.Context()` kullan; istek iptali kaybolur |
| Timeout'suz yavaş storage | Her dış çağrıya makul deadline koy |
| `defer cancel()` unutmak | `WithTimeout`/`WithCancel` sonrası her zaman `cancel()` |
| Context metodlarını implemente etmemek | Özel storage yazıyorsan dört WithContext metodunu da ekle |
| `nil, nil` sonucunu timeout sanmak | Deadline hatası ayrı; boş anahtar `nil, nil` |

---

## 6. Mini Quiz

**S1:** Handler'da hangi context storage'a verilmeli?

**S2:** `GetWithContext` deadline aşılınca tipik hata nedir?

**S3:** Klasik `Get` ile `GetWithContext` arasındaki temel fark?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `c.Context()` (Fiber isteğinin context'i)
**C2:** `context.DeadlineExceeded` veya `ctx.Err()`
**C3:** WithContext istek iptali ve deadline'ı storage katmanına iletir

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Redis storage kullanan bir handler yaz: `GetWithContext` ile 200ms timeout, timeout'ta 503, bulunamadığında 404, başarıda JSON dönsün. Shutdown hook'unda `ResetWithContext` ile temizlik ekle.

---

## Sonraki Ders

→ [Ders 2.9.1 — View engine konfigürasyonu](09-01-view-engine-konfigurasyonu.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
