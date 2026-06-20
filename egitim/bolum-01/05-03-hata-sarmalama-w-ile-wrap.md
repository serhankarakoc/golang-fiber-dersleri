# Ders 1.5.3 — Hata sarmalama: %w ile wrap

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.5 — Hata Yönetimi

---

## 1. Bu Nedir?

**Hata sarmalama (error wrapping)**, alt katmandan gelen hatayı üst katmanda bağlam ekleyerek sarmalamaktır. Go 1.13'ten beri `fmt.Errorf` içinde **`%w`** verb'i bunu yapar:

```go
if err != nil {
    return fmt.Errorf("veritabani sorgusu basarisiz: %w", err)
}
```

Sarmalanmış hata hem **yeni mesajı** hem **orijinal hatayı** taşır. `%v` kullanırsan sarmalama olmaz — sadece metin birleşir, zincir kopar:

```go
// Yanlış — zincir kırılır
fmt.Errorf("sorgu hatasi: %v", err)

// Doğru — zincir korunur
fmt.Errorf("sorgu hatasi: %w", err)
```

Analoji: Kargo kutusuna her katmanda etiket yapıştırmak. En dış etiket "depo → şube", içteki "fabrika → depo". Kutuyu açtığında tüm etiketleri görebilirsin.

---

## 2. Neden Lazım?

Katmanlı mimaride (handler → service → repo → DB) hata yukarı çıkarken **bağlam birikir**:

```
sql: connection refused
  ↓ wrap
repo: kullanici sorgulanamadi: sql: connection refused
  ↓ wrap
service: oturum acilamadi: kullanici sorgulanamadi: sql: connection refused
  ↓ wrap
handler: 500 Internal Server Error (log'da tam zincir)
```

Wrap olmadan sadece son mesaj kalır; kök nedeni (`connection refused`) kaybolur. `%w` sayesinde `errors.Is` ve `errors.As` ile zincirin herhangi bir halkasını bulabilirsin.

---

## 3. Nasıl Yapılır?

### Temel wrap kalıbı

```go
package main

import (
    "database/sql"
    "errors"
    "fmt"
)

func RepoFindUser(id int) error {
    return sql.ErrNoRows // simule DB hatasi
}

func ServiceGetUser(id int) error {
    err := RepoFindUser(id)
    if err != nil {
        return fmt.Errorf("kullanici getirilemedi (id=%d): %w", id, err)
    }
    return nil
}

func HandlerGetUser(id int) error {
    err := ServiceGetUser(id)
    if err != nil {
        return fmt.Errorf("api istegi basarisiz: %w", err)
    }
    return nil
}

func main() {
    err := HandlerGetUser(42)
    fmt.Println(err)
    // api istegi basarisiz: kullanici getirilemedi (id=42): sql: no rows in result set

    fmt.Println(errors.Is(err, sql.ErrNoRows)) // true
}
```

### Unwrap — zinciri çözme

```go
import "errors"

func KokHata(err error) error {
    for {
        unwrapped := errors.Unwrap(err)
        if unwrapped == nil {
            return err
        }
        err = unwrapped
    }
}
```

### %w kuralları

- Bir `fmt.Errorf` içinde **en fazla bir `%w`**
- `%w` sadece `error` tipinde argüman alır
- `%v` veya `%s` wrap yapmaz
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

1. `alistirmalar/ders-1-5-3/main.go` oluştur.
2. Üç katmanlı zincir yaz: `dbQuery` → `fetchUser` → `handleRequest`.
3. `dbQuery` `errors.New("timeout")` dönsün.
4. Her katman `%w` ile sarmalasın.
5. `errors.Is(err, ...)` ile kök hatayı bul.
6. `fmt.Printf("%+v\n", err)` ile tam zinciri yazdır (Go 1.13+).

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| `%v` ile wrap sanmak | `%w` kullan |
| Aynı hatayı iki kez wrap etmek | Her katman bir kez bağlam eklesin |
| Wrap yerine string birleştirme | `err.Error() + ": " + ...` yapma |
| `%w` ile non-error değer | Sadece `error` tipi geç |
| Wrap derinliğini sınırsız bırakmak | Makul katman sayısı; gereksiz ara wrap ekleme |

---

## 6. Mini Quiz

**S1:** `%w` ile `%v` arasındaki kritik fark nedir?  
**S2:** `errors.Unwrap` ne döner?  
**S3:** Bir `fmt.Errorf` çağrısında kaç tane `%w` kullanılabilir?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `%w` hatayı sarmalar ve `errors.Is`/`Unwrap` ile erişilebilir kılar; `%v` sadece metin yazar.  
**C2:** Bir alt hata veya `nil` (sarmalama yoksa).  
**C3:** En fazla bir.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- Gerçek bir senaryo: dosya okuma → JSON parse → validasyon. Her adımda anlamlı wrap ekle.
- `errors.Is` ile kök hatayı (`os.ErrNotExist` veya `json.SyntaxError`) tespit et.
- `%v` kullanan ve `%w` kullanan iki versiyon yaz; `errors.Is` sonuçlarını karşılaştır.
- Commit: `ders 1.5.3: hata-sarmalama-w-wrap`

---

## Sonraki Ders

→ [Ders 1.5.4 — Sentinel hatalar: var ErrNotFound = errors.New(...)](05-04-sentinel-hatalar-var-errnotfound-errors-new.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
