# Ders 1.5.6 — errors.Is — hata zincirinde arama

🟡 **Seviye:** Orta  
**Süre:** ~30 dakika  
**Modül:** Modül 1.5 — Hata Yönetimi

---

## 1. Bu Nedir?

`errors.Is`, wrap edilmiş hata zincirinde belirli bir hatayı **arar**:

```go
if errors.Is(err, os.ErrNotExist) {
    // dosya yok
}
```

Go 1.13 öncesinde `err == os.ErrNotExist` yeterliydi; `%w` ile wrap gelince `==` **false** döner:

```go
err := fmt.Errorf("config okunamadi: %w", os.ErrNotExist)

err == os.ErrNotExist           // false ❌
errors.Is(err, os.ErrNotExist)   // true  ✅
```

`Is` zinciri `Unwrap` ile dolaşır; her halkada eşitlik veya özel `Is(error) bool` metodu kontrol edilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Katmanlı kodda aynı sentinel farklı mesajlarla sarmalanır:

```
"api: profil yuklenemedi: service: kullanici bulunamadi: store: kayit bulunamadi"
```

Üst katman sadece "kullanıcı bulunamadı mı?" diye bakmak ister — mesaj parse etmeden. `errors.Is(err, store.ErrNotFound)` tam bunu yapar.

Retry mantığı için de kritik:

```go
if errors.Is(err, context.DeadlineExceeded) || errors.Is(err, context.Canceled) {
    return // retry yapma
}
if errors.Is(err, ErrTemporary) {
    retry()
}
```

---

## 3. Nasıl Yapılır?

### Temel kullanım

```go
package main

import (
    "errors"
    "fmt"
    "os"
)

var ErrNotFound = errors.New("bulunamadi")

func deepQuery() error {
    return fmt.Errorf("db: %w", os.ErrNotExist)
}

func service() error {
    return fmt.Errorf("is mantigi: %w", deepQuery())
}

func handler() error {
    return fmt.Errorf("http handler: %w", service())
}

func main() {
    err := handler()

    fmt.Println(errors.Is(err, os.ErrNotExist)) // true
    fmt.Println(err == os.ErrNotExist)          // false
}
```

### Sentinel ile

```go
func repoGet(id int) error {
    return fmt.Errorf("sql sorgusu: %w", ErrNotFound)
}

func handle(id int) {
    err := repoGet(id)
    switch {
    case errors.Is(err, ErrNotFound):
        fmt.Println("404")
    case err != nil:
        fmt.Println("500")
    default:
        fmt.Println("200")
    }
}
```

### Custom type'da Is desteği

Struct kendi sentinel'ini tanımlayabilir:

```go
type OpError struct {
    Op  string
    Err error
}

func (e *OpError) Error() string {
    return e.Op + ": " + e.Err.Error()
}

func (e *OpError) Unwrap() error {
    return e.Err
}

func (e *OpError) Is(target error) bool {
    t, ok := target.(*OpError)
    return ok && e.Op == t.Op
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-5-6/main.go` oluştur.
2. `ErrTimeout` ve `ErrNotFound` sentinel tanımla.
3. Üç katmanlı wrap zinciri kur.
4. Her sentinel için `errors.Is` test et.
5. `==` ile karşılaştır; farkı gözlemle.

```go
tests := []struct {
    err    error
    target error
    want   bool
}{
    {wrappedNotFound, ErrNotFound, true},
    {wrappedNotFound, ErrTimeout, false},
    {wrappedNotFound, ErrNotFound, true}, // == false olurdu
}
```

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Wrap sonrası `==` kullanmak | `errors.Is` |
| `err.Error()` string arama | Sentinel veya `Is` |
| `Is` yerine `As` (tip gerekmezken) | Sentinel için `Is` yeterli |
| `%v` ile wrap → `Is` çalışmaz | `%w` kullan |
| Nil err ile `Is` | `errors.Is(nil, x)` → false, panic yok |

---

## 6. Mini Quiz

**S1:** `errors.Is(nil, ErrNotFound)` sonucu nedir?  
**S2:** `%v` ile sarmalanmış hatada `Is` neden başarısız olur?  
**S3:** `Is` mi `As` mı — `ErrNotFound` sentinel kontrolü için?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `false`  
**C2:** `%v` zincir oluşturmaz; unwrap edilecek alt hata yoktur.  
**C3:** `errors.Is` — tip çıkarmaya gerek yok.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Dosya okuma senaryosu: `os.Open` → wrap → handler.
- `os.ErrNotExist` için 404, diğer hatalar için 500 dön.
- `%v` versiyonunu da yaz; `Is`'in neden çalışmadığını yorumla.
- Commit: `ders 1.5.6: errors-is`

---

## Sonraki Ders

→ [Ders 1.5.7 — errors.As vs errors.AsType — hangisi, ne zaman?](05-07-errors-as-vs-errors-astype-hangisi-ne-zaman.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
