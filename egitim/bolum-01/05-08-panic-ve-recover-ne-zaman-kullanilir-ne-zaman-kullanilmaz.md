# Ders 1.5.8 — panic ve recover — ne zaman kullanılır, ne zaman kullanılmaz?

🔴 **Seviye:** Orta→İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.5 — Hata Yönetimi

---

## 1. Bu Nedir?

**panic**, Go'da programın normal akışını durduran ve stack trace fırlatan mekanizmadır:

```go
panic("something terrible happened")
```

**recover**, yalnızca `defer` fonksiyonu içinden çağrılabilir; panic'i yakalar ve programın çökmesini önler:

```go
func safeRun(fn func()) (err error) {
    defer func() {
        if r := recover(); r != nil {
            err = fmt.Errorf("panic yakalandi: %v", r)
        }
    }()
    fn()
    return nil
}
```

Go felsefesi: **normal hatalar `error` ile döner**; panic geri dönülemez programlama hataları veya başlatma (init) hataları içindir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Fiber/HTTP sunucularında tek bir istek panic atarsa tüm process çökebilir — kabul edilemez. `recover` ile istek bazında izole edersin:

```
İstek A → handler panic → recover → 500 JSON
İstek B → normal devam
```

Ama panic'i **kontrol akışı** için kullanmak anti-pattern'dir. `error` döndürmek her zaman tercih edilir.

---

## 3. Nasıl Yapılır?

### Panic ne zaman mantıklı?

| Durum | Örnek |
|-------|-------|
| Programlama hatası (bug) | `nil` pointer dereference (derleyici engelleyemez) |
| Init sırasında imkansız durum | config dosyası yok, uygulama başlayamaz |
| `Must*` fonksiyonlar | `template.Must`, `regexp.MustCompile` |

```go
func init() {
    if os.Getenv("APP_ENV") == "" {
        panic("APP_ENV zorunlu")
    }
}
```

### Panic ne zaman YANLIŞ?

```go
// Yanlis — normal is kurali hatasi
func GetUser(id int) *User {
    user, err := db.Find(id)
    if err != nil {
        panic(err) // handler her hatada patlar
    }
    return user
}

// Dogru
func GetUser(id int) (*User, error) {
    return db.Find(id)
}
```

### Fiber middleware örneği

```go
func RecoverMiddleware() fiber.Handler {
    return func(c *fiber.Ctx) error {
        defer func() {
            if r := recover(); r != nil {
                log.Printf("panic: %v\n%s", r, debug.Stack())
                _ = c.Status(fiber.StatusInternalServerError).JSON(fiber.Map{
                    "error": "ic sunucu hatasi",
                })
            }
        }()
        return c.Next()
    }
}
```

### recover davranışı

```go
func main() {
    defer func() {
        if r := recover(); r != nil {
            fmt.Println("yakalandi:", r)
        }
    }()

    fmt.Println("basla")
    panic("patladim")
    fmt.Println("buraya gelinmez") // unreachable
}
// Cikti: basla → yakalandi: patladim
```

`recover()` panic yoksa `nil` döner.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-5-8/main.go` oluştur.
2. `Divide(a, b int) int` — sıfıra bölmeyi **panic** ile yap (bilinçli anti-pattern demo).
3. `SafeDivide(a, b int) (result int, err error)` — `recover` ile sar.
4. `main`'de ikisini de test et; `SafeDivide`'ın programı çökertmediğini göster.
5. Bonus: `Divide`'ı `error` döndürecek şekilde refactor et — hangisi daha iyi?

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Her `err != nil`'de panic | `return err` |
| recover'i defer dışında çağırmak | Sadece defer içinde işe yarar |
| recover sonrası sessiz devam | Logla, metrik at, anlamlı yanıt dön |
| Goroutine içinde panic, recover yok | Her goroutine kendi recover'ına sahip olmalı |
| panic ile kontrol akışı | if/return ve error kullan |

---

## 6. Mini Quiz

**S1:** `recover()` nerede çağrılabilir?  
**S2:** HTTP handler'da panic atılırsa ne olur (recover yoksa)?  
**S3:** `json.Unmarshal` hata verince panic atar mı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Yalnızca defer edilmiş fonksiyon içinde.  
**C2:** İlgili goroutine çöker; sunucu process'i etkilenebilir.  
**C3:** Hayır; `(err error)` döner — normal error akışı.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Basit HTTP sunucu veya Fiber app: recover middleware ekle.
- Bilerek panic atan bir route yaz (`/panic-test`).
- Log'da stack trace gördüğünü doğrula; istemciye 500 JSON döndüğünü test et.
- Aynı route'u error döndürecek şekilde yeniden yaz; farkı not al.
- Commit: `ders 1.5.8: panic-recover`

---

## Sonraki Ders

→ [Ders 1.5.9 — Hata yönetimi en iyi uygulamalar (best practices)](05-09-hata-yonetimi-en-iyi-uygulamalar-best-practices.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
