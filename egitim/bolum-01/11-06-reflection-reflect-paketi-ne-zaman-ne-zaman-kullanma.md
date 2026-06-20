# Ders 1.11.6 — Reflection (reflect paketi) — ne zaman, ne zaman kullanma

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.11 — İleri Go Desenleri

---

## 1. Bu Nedir?

**Reflection**, programın **çalışma anında** tip ve değer bilgisini incelemesidir. Go'da `reflect` paketi `Type` ve `Value` tipleriyle struct alanları, metodlar ve tag'leri okur.

```go
import "reflect"

type User struct {
    ID   int    `json:"id"`
    Name string `json:"name"`
}

v := reflect.ValueOf(User{ID: 1, Name: "Ali"})
t := reflect.TypeOf(User{})

for i := 0; i < t.NumField(); i++ {
    field := t.Field(i)
    fmt.Println(field.Name, field.Tag.Get("json"))
}
```

Analoji: Kodun **röntgeni** — dışarıdan tipin iskeletini görürsün; ama her gün röntgen çektirmek sağlıklı değil (yavaş, karmaşık).

---

## 2. Neden Lazım?

**Ne zaman kullan:**

- JSON/XML encode-decode (stdlib içinde reflect var)
- ORM, validator (`validate:"required"`)
- Generic olmayan generic-benzeri yardımcılar (Go 1.18 öncesi kalıntılar)
- Test/debug araçları, deep equal

**Ne zaman kullanma:**

- Normal iş mantığı — compile-time tip güvenliği kaybolur
- Performans kritik hot path
- Basit problem için (struct field kopyalama → elle veya codegen)

Go topluluğu: *"Clear is better than clever"* — reflection son çaredir.

---

## 3. Nasıl Yapılır?

### Struct tag okuma (validation benzeri)

```go
// validate/reflect.go
package validate

import (
    "fmt"
    "reflect"
    "strings"
)

func Required(v any) error {
    rv := reflect.ValueOf(v)
    if rv.Kind() == reflect.Pointer {
        rv = rv.Elem()
    }
    if rv.Kind() != reflect.Struct {
        return fmt.Errorf("struct bekleniyor")
    }
    rt := rv.Type()
    for i := 0; i < rt.NumField(); i++ {
        tag := rt.Field(i).Tag.Get("validate")
        if !strings.Contains(tag, "required") {
            continue
        }
        fv := rv.Field(i)
        if fv.IsZero() {
            return fmt.Errorf("%s zorunlu", rt.Field(i).Name)
        }
    }
    return nil
}
```

```go
type Form struct {
    Email string `validate:"required"`
    Age   int
}
```

### Kind kontrolü

```go
func Describe(v any) string {
    rv := reflect.ValueOf(v)
    switch rv.Kind() {
    case reflect.String:
        return "string: " + rv.String()
    case reflect.Int, reflect.Int64:
        return fmt.Sprintf("int: %d", rv.Int())
    case reflect.Struct:
        return "struct: " + rv.Type().Name()
    default:
        return rv.Kind().String()
    }
}
```

### Set edilebilir alan (pointer gerekir)

```go
x := 42
pv := reflect.ValueOf(&x).Elem()
if pv.CanSet() {
    pv.SetInt(100)
}
```

### Generics ile alternatif (tercih)

```go
func Map[T, U any](in []T, fn func(T) U) []U {
    out := make([]U, len(in))
    for i, v := range in {
        out[i] = fn(v)
    }
    return out
}
```

Reflection yerine generics mümkünse generics kullan.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `validate` paketinde `required` tag kontrolü yaz.
2. Boş `Email` ile `Required` hata versin; dolu ile geçsin.
3. `Describe` ile 4 farklı tip dene.
4. Aynı tag okumayı generics + constraint ile yapılamayacağını not al (dinamik tag).
5. `go test -bench` ile reflect vs elle validasyon farkını kabaca ölç.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Her yerde reflect | Yavaş, kırılgan | Generics / codegen |
| Value'dan set (non-pointer) | Panic | Adres al, Elem() |
| Private field set | CanSet false | Export veya constructor |
| Tip assertion yerine reflect | Gereksiz karmaşık | `v, ok := x.(T)` |
| reflect.DeepEqual abuse | NaN/time farkları | `cmp.Equal` veya özel |

---

## 6. Mini Quiz

**S1:** Reflection ne zaman mantıklıdır?  
**S2:** `reflect.ValueOf(x).Kind()` ne döner?  
**S3:** Go 1.18+ sonrası reflection ihtiyacı neden azaldı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Struct tag, serialization, framework kodu — compile-time bilinmeyen tipler.  
**C2:** Değerin kind'ı: Struct, Int, Pointer, Slice vb.  
**C3:** Generics birçok generic-benzeri işi tip güvenli yapar.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- `json` tag'lerini okuyup map[string]any'e dönüştüren küçük fonksiyon yaz (stdlib json'a alternatif değil, öğrenme).
- Reflection kullanan ve kullanmayan iki validator versiyonu — okunabilirlik karşılaştırması.
- "Reflection kullanma" listesi (5 madde) oluştur.
- Commit mesajı: `ders 1.11.6: reflect tag validation`

---

## Sonraki Ders

→ [Ders 1.11.7 — unsafe paketi — uyarı ve sınırlar](11-07-unsafe-paketi-uyari-ve-sinirlar.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
