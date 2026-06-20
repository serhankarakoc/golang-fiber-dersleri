# Ders 1.3.5 — Tip Switch: `switch v := x.(type)`

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.3.4 — Tip assertion](03-04-tip-assertion-v-ok-x-type.md)

---

## 1. Bu Nedir?

**Type switch (tip switch)**, bir arayüz değerinin **concrete tipine göre** dallanmanın Go yoludur.

```go
switch v := x.(type) {
case int:
	fmt.Println("Tam sayı:", v)
case string:
	fmt.Println("Metin:", v)
case bool:
	fmt.Println("Mantıksal:", v)
default:
	fmt.Printf("Bilinmeyen: %T\n", v)
}
```

`v` her `case` bloğunda o dalın tipindedir — ayrı assertion gerekmez.

Günlük hayattan örnek:

> **Type switch** = otomatik yönlendirme santrali.  
> Gelen aramayı numaraya göre doğru departmana aktarır.  
> Tek seferde tipi tespit edip işlemi yaparsın.

```
x.(type)  →  sadece switch içinde kullanılır
case int  →  v otomatik int tipinde
default    →  hiçbir case uymazsa
```

---

## 2. Neden Lazım?

Birden fazla tip beklediğinde if-assertion zinciri okunaksız olur:

```go
// Kötü — tekrarlı
if s, ok := x.(string); ok { ... }
else if n, ok := x.(int); ok { ... }
else if b, ok := x.(bool); ok { ... }
```

Type switch tek ifadede temiz:

```go
switch v := x.(type) {
case string: ...
case int: ...
case bool: ...
}
```

Kullanım alanları:

- JSON/API yanıtı işleme
- AST veya config ağacı gezme
- Log formatlayıcı (farklı tipleri yazdır)
- `fmt` paketinin iç mantığı

---

## 3. Nasıl Yapılır?

### Temel type switch

```go
package main

import "fmt"

func Acikla(x any) {
	switch v := x.(type) {
	case nil:
		fmt.Println("nil değer")
	case int:
		fmt.Printf("int: %d\n", v)
	case float64:
		fmt.Printf("float64: %.2f\n", v)
	case string:
		fmt.Printf("string: %q\n", v)
	case bool:
		fmt.Printf("bool: %t\n", v)
	default:
		fmt.Printf("diğer tip %T: %v\n", v, v)
	}
}

func main() {
	Acikla(42)
	Acikla("Go")
	Acikla(3.14)
	Acikla([]int{1, 2})
}
```

### Çoklu tip — aynı case

```go
switch v := x.(type) {
case int, int8, int16, int32, int64:
	fmt.Println("Tam sayı ailesi:", v)
case uint, uint8, uint16, uint32, uint64:
	fmt.Println("Unsigned:", v)
case string:
	fmt.Println("Metin:", v)
}
```

### Arayüz case'i

```go
package main

import (
	"fmt"
	"io"
	"strings"
)

func OkuKaynak(src any) {
	switch s := src.(type) {
	case string:
		fmt.Println("String kaynak:", s)
	case io.Reader:
		buf := new(strings.Builder)
		buf.ReadFrom(s) // io.Reader metodları kullanılabilir
		fmt.Println("Reader içeriği:", buf.String())
	default:
		fmt.Println("Desteklenmeyen kaynak")
	}
}
```

### Type switch + return

```go
func ToInt(v any) (int, bool) {
	switch n := v.(type) {
	case int:
		return n, true
	case float64:
		return int(n), true
	case string:
		// strconv.Atoi ile parse edilebilir
		return 0, false
	default:
		return 0, false
	}
}
```

### x.(type) kuralı

`.(type)` **sadece** type switch'te kullanılabilir:

```go
// HATA — derleme hatası
// t := x.(type)

// OK
switch t := x.(type) { ... }
```

---

## 4. Dene

### Adım 1: Formatlayıcı

`alistirmalar/ders-1-3-5` klasöründe:

```go
package main

import "fmt"

func Format(v any) string {
	switch val := v.(type) {
	case nil:
		return "<nil>"
	case string:
		return fmt.Sprintf("%q", val)
	case int, int64:
		return fmt.Sprintf("%d", val)
	case float64:
		return fmt.Sprintf("%.2f", val)
	case []any:
		return fmt.Sprintf("slice[%d]", len(val))
	default:
		return fmt.Sprintf("%v (%T)", val, val)
	}
}

func main() {
	testler := []any{nil, "Go", 42, 3.14159, []any{1, 2}, true}
	for _, t := range testler {
		fmt.Println(Format(t))
	}
}
```

### Adım 2: JSON tip ayrıştırıcı

```go
ham := map[string]any{
	"ad":    "Zeynep",
	"yas":   float64(25),
	"aktif": true,
}

for k, v := range ham {
	switch val := v.(type) {
	case string:
		fmt.Printf("%s = %s\n", k, val)
	case float64:
		fmt.Printf("%s = %.0f\n", k, val)
	case bool:
		fmt.Printf("%s = %t\n", k, val)
	}
}
```

### Adım 3: default dalını test et

`struct{}{}` veya `complex128(1+2i)` geçir — `default` dalı çalışıyor mu?

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `x.(type)` switch dışında kullanmak | Derleme hatası — sadece type switch'te geçerli |
| `case int:` beklerken `float64` gelmesi | JSON sayıları float64 — ayrı case yaz |
| `default`'u unutmak | Beklenmeyen tipler sessizce yutulur |
| Arayüz case'inde concrete beklentisi | `case io.Reader` — concrete tip değil, arayüz |
| Type switch sonrası `x`'i concrete sanmak | `x` hâlâ arayüz; sadece `v` concrete |

---

## 6. Mini Quiz

**S1:** `switch v := x.(type)` ifadesinde `v` ne tipindedir?

**S2:** `.(type)` nerede kullanılabilir?

**S3:** `case int, int64:` ne yapar?

**S4:** JSON'dan gelen `map[string]any` değerlerinde neden `case float64` gerekir?

**S5:** Type switch ile if-assertion zinciri ne zaman tercih edilir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Her `case` dalında o dalın concrete tipinde — `case int` ise `v` int'tir.

**C2:** Yalnızca type switch ifadesinde (`switch x.(type)` veya `switch v := x.(type)`).

**C3:** `int` veya `int64` tipindeki değerler aynı dala girer.

**C4:** `encoding/json` sayıları varsayılan olarak `float64`'e unmarshal eder.

**C5:** 2+ tip kontrolü gerektiğinde type switch daha okunaklı ve bakımı kolay.

</details>

---

## 7. Ödev

**Görev:** `Eval(expr any) (any, error)` fonksiyonu yaz:

| Girdi tipi | Davranış |
|------------|----------|
| `int` | Olduğu gibi döndür |
| `float64` | `int`'e yuvarla |
| `string` | Uzunluğunu `int` olarak döndür |
| `[]any` | Eleman sayısını `int` olarak döndür |
| diğer | `"desteklenmeyen tip"` hatası |

Type switch kullan; if-assertion zinciri yazma.

**Başarı kriteri:** 5 farklı girdi tipi ile doğru sonuç; bilinmeyen tip için hata.

---

## Sonraki Ders

→ [Ders 1.3.6 — `io.Reader` ve `io.Writer` — Go'nun en önemli arayüzleri](03-06-io-reader-ve-io-writer-go-nun-en-onemli-arayuzleri.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
