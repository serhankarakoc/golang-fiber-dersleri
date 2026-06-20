# Ders 1.4.6 — `any` Tipi ve Modern Go Sözdizimi

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.4.5 — Generic kısıtlar](04-05-generic-tipler-ve-kisitlar-constraints-comparable-constraints-ordered.md)

---

## 1. Bu Nedir?

Go 1.18'den itibaren `any`, `interface{}`'in resmi takma adıdır:

```go
type any = interface{}
```

Modern Go kodunda `any` tercih edilir — daha kısa, generics ile uyumlu.

```go
// Eski
func Eski(v interface{}) {}

// Modern
func Modern(v any) {}

// Generic constraint olarak
func Generic[T any](v T) {}
```

Go 1.26 ile birlikte dil daha da modernleşti:

- `new(expr)` — ifade ile pointer
- `errors.AsType[E]` — generic hata ayıklama
- Özyinelemeli generic constraint'ler

Günlük hayattan örnek:

> **Modern Go** = aynı ev, yenilenmiş tesisat.  
> Temel yapı (Go felsefesi) aynı; borular (`any`), prizler (`generics`), sigortalar (`AsType`) güncellendi.

```
interface{}  →  any           (Go 1.18+)
errors.As    →  errors.AsType (Go 1.26+)
x := T(); &x  →  new(expr)    (Go 1.26+)
```

---

## 2. Neden Lazım?

Tutarlı modern sözdizimi:

- Kod okunaklılığı artar
- Yeni geliştiriciler güncel idiom'ları öğrenir
- Linter ve `go fix` eski pattern'leri modernize eder
- Fiber/Go ekosistemi 1.18+ özelliklerine dayanır

`any` vs generics kararı:

| Durum | Tercih |
|-------|--------|
| JSON, fmt, reflect | `any` (standart kütüphane) |
| Kendi utility fonksiyonun | Generics `[T any]` |
| Gerçekten heterojen veri | `any` + type switch |
| Tip biliniyor | Concrete veya generic |

---

## 3. Nasıl Yapılır?

### any — temel kullanım

```go
package main

import "fmt"

func Yazdir(v any) {
	fmt.Printf("değer: %v, tip: %T\n", v, v)
}

func main() {
	Yazdir(42)
	Yazdir("Go 1.26")
	Yazdir([]int{1, 2, 3})
}
```

### any vs interface{} — aynı tip

```go
package main

import "fmt"

func main() {
	var a any = 42
	var b interface{} = 42

	// Aynı tip — birbirine atanabilir
	a = b
	fmt.Println(a == b) // true (her ikisi de 42)
}
```

### any generic constraint olarak

```go
func Identity[T any](v T) T {
	return v
}

func Keys[K comparable, V any](m map[K]V) []K {
	keys := make([]K, 0, len(m))
	for k := range m {
		keys = append(keys, k)
	}
	return keys
}
```

`V any` = value tipi herhangi bir şey olabilir.

### Modern hata işleme — Go 1.26

```go
import (
	"errors"
	"os"
)

func handle(err error) {
	if pathErr, ok := errors.AsType[*os.PathError](err); ok {
		_ = pathErr.Path
	}
}
```

### Modern pointer — Go 1.26

```go
config := Config{
	Port:  new(8080),
	Debug: new(true),
}
```

### map[string]any — JSON pattern

```go
package main

import (
	"encoding/json"
	"fmt"
)

func main() {
	ham := `{"ad":"Ayşe","roller":["admin","editor"],"aktif":true}`

	var veri map[string]any
	json.Unmarshal([]byte(ham), &veri)

	fmt.Println(veri["ad"])

	// Type assertion / switch gerekir
	roller := veri["roller"].([]any)
	for _, r := range roller {
		fmt.Println(r.(string))
	}
}
```

### Modern Go checklist

```go
// ✅ any kullan (interface{} yerine)
func Log(v any) {}

// ✅ generics tercih et (any yerine, tip biliniyorsa)
func First[T any](s []T) (T, bool) { ... }

// ✅ errors.AsType (Go 1.26+)
if e, ok := errors.AsType[*MyError](err); ok { ... }

// ✅ new(expr) opsiyonel alanlar için (Go 1.26+)
Age: new(25),

// ✅ cmp.Ordered veya constraints.Ordered
func Min[T cmp.Ordered](a, b T) T { ... }

// ❌ Kaçınılacaklar
func Eski(v interface{}) {}           // interface{} yerine any
var target *Err; errors.As(err, &t)    // AsType tercih (1.26+)
x := 42; p := &x                       // new(42) daha kısa (1.26+)
```

### go fix ile modernizasyon

Go 1.26 `go fix` aracı eski idiom'ları günceller:

```powershell
go fix ./...
```

`interface{}` → `any` dönüşümü gibi analyzer'lar çalışır (Modül 1.10'da detay).

---

## 4. Dene

### Adım 1: any vs generic

`alistirmalar/ders-1-4-6` klasöründe:

```go
package main

import "fmt"

func SumAny(values []any) float64 {
	var toplam float64
	for _, v := range values {
		switch n := v.(type) {
		case int:
			toplam += float64(n)
		case float64:
			toplam += n
		default:
			fmt.Printf("atlandı: %T\n", v)
		}
	}
	return toplam
}

func SumGeneric[T ~int | ~float64](values []T) T {
	var toplam T
	for _, v := range values {
		toplam += v
	}
	return toplam
}

func main() {
	heterojen := []any{1, 2.5, 3, "metin"}
	fmt.Println(SumAny(heterojen))

	homojen := []int{1, 2, 3, 4}
	fmt.Println(SumGeneric(homojen))
}
```

Hangisinin tip güvenli olduğunu not al.

### Adım 2: Modern JSON

`map[string]any` ile JSON parse et; type switch ile alanları oku.

### Adım 3: Kod gözden geçirme

Projende (veya bu dosyada) `interface{}` geçen yer var mı? `any` ile değiştir.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Hâlâ `interface{}` yazmak | `any` aynı şey — modern kodda `any` |
| Her yerde `any` — generic kaçınmak | Tip biliniyorsa generic daha güvenli |
| `any` constraint = her operasyon serbest | `any` sadece her tipi kabul eder; `==` için `comparable` |
| Go 1.26 özelliklerini eski sürümde denemek | `go version` kontrol et |
| Eski `errors.As` pattern'ini sürdürmek | Yeni kodda `AsType` (1.26+) |

---

## 6. Mini Quiz

**S1:** `any` ile `interface{}` arasındaki ilişki nedir?

**S2:** Generic `[T any]` constraint'inde `any` ne anlama gelir?

**S3:** JSON decode için neden hâlâ `map[string]any` kullanılır?

**S4:** Go 1.26'da pointer oluşturmanın modern yolu nedir? (basit int örneği)

**S5:** Heterojen slice için `any` mı generic mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `any`, `interface{}` için type alias — tamamen aynı tip.

**C2:** T herhangi bir concrete tip olabilir — kısıt yok.

**C3:** JSON alan tipleri derleme zamanında bilinmez; runtime'da type switch gerekir.

**C4:** `new(42)` veya `new(int64(300))` — ifade ile tek satır.

**C5:** `any` — elemanlar farklı tipler olabilir; generic homojen slice içindir.

</details>

---

## 7. Ödev

**Görev:** Modül 1.4'ü birleştiren mini proje:

```go
type APIResponse[T any] struct {
	Data  T      `json:"data"`
	Error *string `json:"error,omitempty"`
}

func OK[T any](data T) APIResponse[T] {
	return APIResponse[T]{Data: data}
}

func Fail[T any](msg string) APIResponse[T] {
	return APIResponse[T]{Error: new(msg)} // Go 1.26 new(expr)
}
```

- `OK` ve `Fail` ile `APIResponse[[]string]` ve `APIResponse[int]` oluştur
- JSON marshal et
- `Fail` yanıtında `error` alanının dolu, `data`'nın sıfır değer olduğunu doğrula

**Başarı kriteri:** Generic tip + `new(expr)` + `any` constraint bir arada çalışsın.

---

## Sonraki Ders

→ [Ders 1.5.1 — error arayüzü — hata bir değerdir, exception değil](05-01-error-arayuzu-hata-bir-degerdir-exception-degil.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
