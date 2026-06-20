# Ders 1.5.2 — Hata oluşturma: errors.New, fmt.Errorf

🟡 **Seviye:** Orta  
**Süre:** ~30 dakika  
**Modül:** Modül 1.5 — Hata Yönetimi

---

## 1. Bu Nedir?

Go'da hata **üretmek** için iki temel araç vardır:

| Fonksiyon | Paket | Ne zaman |
|-----------|-------|----------|
| `errors.New("mesaj")` | `errors` | Sabit, basit metin |
| `fmt.Errorf("format %v", arg)` | `fmt` | Dinamik, biçimlendirilmiş metin |

```go
import (
    "errors"
    "fmt"
)

var ErrGecersizGirdi = errors.New("gecersiz girdi")

func YasDogrula(yas int) error {
    if yas < 0 || yas > 150 {
        return fmt.Errorf("yas aralik disi: %d (0-150 bekleniyor)", yas)
    }
    return nil
}
```

`errors.New` en basit yoldur — tek satır, sabit string. `fmt.Errorf` ise `printf` gibi çalışır; değişkenleri mesaja gömersin.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Her katman kendi bağlamında anlamlı hata mesajı üretmelidir:

- **Repo katmanı:** `"kullanici bulunamadi: id=42"`
- **Service katmanı:** `"profil yuklenemedi: kullanici bulunamadi: id=42"`
- **Handler katmanı:** HTTP 404 + JSON body

Mesaj kalitesi debug süresini doğrudan etkiler. `"something went wrong"` yerine `"siparis olusturulamadi: stok yetersiz (urun_id=7, istenen=10, mevcut=3)"` yazmak, gece yarısı log okurken hayat kurtarır.

---

## 3. Nasıl Yapılır?

### errors.New — sentinel ve basit hatalar

```go
package main

import (
    "errors"
    "fmt"
)

var (
    ErrNotFound     = errors.New("kayit bulunamadi")
    ErrUnauthorized = errors.New("yetkisiz erisim")
)

func main() {
    err := errors.New("baglanti kurulamadi")
    fmt.Println(err.Error()) // baglanti kurulamadi
}
```

### fmt.Errorf — dinamik mesajlar

```go
func Transfer(gonderen, alici string, tutar float64) error {
    bakiye, err := BakiyeGetir(gonderen)
    if err != nil {
        return fmt.Errorf("transfer basarisiz: bakiye okunamadi: %w", err)
    }
    if bakiye < tutar {
        return fmt.Errorf("transfer basarisiz: yetersiz bakiye (mevcut=%.2f, istenen=%.2f)", bakiye, tutar)
    }
    return nil
}
```

### Ne zaman hangisi?

```
Sabit, karşılaştırılacak hata  →  errors.New  →  var ErrX = errors.New(...)
Değişken içeren mesaj          →  fmt.Errorf  →  fmt.Errorf("id=%d: %w", id, err)
```

 `%w` verb'i bir sonraki derste detaylandırılır; şimdilik "alt hatayı sarmala" olarak bil.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-5-2/main.go` oluştur.
2. `EmailDogrula(email string) error` yaz:
   - Boş string → `errors.New("email bos olamaz")`
   - `@` yoksa → `fmt.Errorf("gecersiz email formati: %q", email)`
3. Üç test: `""`, `"ahmet"`, `"ahmet@example.com"`.
4. Her sonucu yazdır.

```go
func main() {
    testler := []string{"", "ahmet", "ahmet@example.com"}
    for _, e := range testler {
        if err := EmailDogrula(e); err != nil {
            fmt.Printf("FAIL %q → %v\n", e, err)
        } else {
            fmt.Printf("OK   %q\n", e)
        }
    }
}
```

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| `fmt.Errorf` yerine `errors.New(fmt.Sprintf(...))` | `fmt.Errorf` daha okunaklı; wrap için `%w` destekler |
| Mesajda hassas veri (şifre, token) | Log/mesajda PII paylaşma |
| Her hatayı `errors.New("hata")` yapmak | Bağlam ekle: hangi ID, hangi alan? |
| İngilizce/Türkçe karışık mesajlar | Proje genelinde tek dil seç |
| `error` string'ini parse etmeye çalışmak | Sentinel veya custom type kullan (Ders 1.5.4–5) |

---

## 6. Mini Quiz

**S1:** `errors.New("x")` ile `fmt.Errorf("x")` arasındaki pratik fark nedir?  
**S2:** `fmt.Errorf("id=%d", 42)` çıktısı ne olur?  
**S3:** Paket seviyesinde `var ErrTimeout = errors.New(...)` tanımlamak hangi derse hazırlık?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İkisi de basit metin üretir; `fmt.Errorf` biçimlendirme ve `%w` wrap destekler.  
**C2:** `id=42`  
**C3:** Ders 1.5.4 — Sentinel hatalar.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- `SiparisOlustur(urunID int, adet int) error` yaz; stok 0 ise `fmt.Errorf`, geçersiz ID ise `errors.New` kullan — nedenini yorum satırında açıkla.
- Ürettiğin hataları `fmt.Println(err)` ile yazdır; mesajların yeterince açıklayıcı olduğunu doğrula.
- Commit: `ders 1.5.2: errors-new-fmt-errorf`

---

## Sonraki Ders

→ [Ders 1.5.3 — Hata sarmalama: %w ile wrap](05-03-hata-sarmalama-w-ile-wrap.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
