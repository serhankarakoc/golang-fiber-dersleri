# Ders 1.3.4 — Tip Assertion: `v, ok := x.(Type)`

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.3.3 — Boş arayüz: `any`](03-03-bos-arayuz-any-interface.md)

---

## 1. Bu Nedir?

**Tip assertion (tip iddiası)**, bir arayüz değerinin altında yatan **gerçek concrete tipi** çıkarmak için kullanılır.

```go
var x any = "Go"

s := x.(string)        // s = "Go"
// i := x.(int)        // panic: interface conversion

s, ok := x.(string)    // s = "Go", ok = true
i, ok := x.(int)       // i = 0, ok = false — panic yok
```

İki form vardır:

| Form | Davranış |
|------|----------|
| `v := x.(T)` | Başarısızsa **panic** |
| `v, ok := x.(T)` | Başarısızsa `ok = false`, panic yok |

Günlük hayattan örnek:

> **Arayüz** = mühürlü kutu.  
> **Tip assertion** = kutuyu açıp "içinde gerçekten çay mı var?" diye kontrol etmek.  
> `ok` formu = kontrol et, yanlışsa kırma.

```
any değeri  →  x.(string)  →  concrete string (veya panic)
any değeri  →  x.(string), ok  →  güvenli kontrol
```

---

## 2. Neden Lazım?

`any` veya genel bir arayüz kullandığında derleyici concrete tipi bilmez:

```go
func Islem(v any) {
	// v üzerinde string metodları çağıramazsın
	// Önce string olduğunu kanıtlaman gerekir
}
```

Tip assertion şu senaryolarda şart:

- JSON `map[string]any` içinden alan okuma
- Hata zincirinde özel hata tipine erişim (`err.(*MyError)`)
- Plugin/dinamik yapılarda tip doğrulama
- Arayüz → concrete dönüşüm (debug, log)

---

## 3. Nasıl Yapılır?

### Temel assertion

```go
package main

import "fmt"

func main() {
	var x any = 42

	// Güvenli form — her zaman bunu tercih et
	n, ok := x.(int)
	if ok {
		fmt.Println("Sayı:", n)
	} else {
		fmt.Println("int değil")
	}

	// Tehlikeli form — tip kesin biliyorsan
	s := x.(string) // panic!
	_ = s
}
```

### Arayüz → concrete

```go
package main

import "fmt"

type Yazici interface {
	Yaz()
}

type Konsol struct{}

func (Konsol) Yaz() { fmt.Println("Konsol") }

func main() {
	var w Yazici = Konsol{}

	// Yazici arayüzünden concrete tipe
	if k, ok := w.(Konsol); ok {
		fmt.Printf("Concrete tip: %T\n", k)
	}
}
```

### Pointer assertion

```go
var err error = fmt.Errorf("hata")
if pe, ok := err.(*os.PathError); ok {
	fmt.Println(pe.Path)
}
```

Hata işlemede modern Go 1.26'da `errors.AsType` tercih edilir (Ders 1.4.3).

### JSON alanı okuma

```go
package main

import (
	"encoding/json"
	"fmt"
)

func main() {
	ham := `{"ad":"Ali","puan":95.5}`
	var m map[string]any
	json.Unmarshal([]byte(ham), &m)

	ad, ok := m["ad"].(string)
	if !ok {
		fmt.Println("ad alanı string değil veya yok")
		return
	}

	puan, ok := m["puan"].(float64) // JSON sayı = float64
	if ok {
		fmt.Printf("%s: %.1f puan\n", ad, puan)
	}
}
```

### İki tip assertion — zincir

```go
func Coz(v any) {
	if s, ok := v.(string); ok {
		fmt.Println("String:", s)
		return
	}
	if n, ok := v.(int); ok {
		fmt.Println("Int:", n)
		return
	}
	fmt.Println("Bilinmeyen tip:", v)
}
```

Çok tip varsa **type switch** daha okunaklı (Ders 1.3.5).

---

## 4. Dene

### Adım 1: Güvenli vs güvensiz

`alistirmalar/ders-1-3-4` klasöründe:

```go
package main

import "fmt"

func Guvenli(v any) {
	if s, ok := v.(string); ok {
		fmt.Println("String:", s)
	} else {
		fmt.Println("String değil, tip:", fmt.Sprintf("%T", v))
	}
}

func main() {
	Guvenli("Merhaba")
	Guvenli(123)
}
```

### Adım 2: JSON alanı

Yukarıdaki JSON örneğini çalıştır. `puan` alanını `int` olarak assert etmeyi dene — `ok` ne döner?

### Adım 3: Panic gözlemle

```go
var x any = true
_ = x.(string) // panic — yorum satırını kaldırıp dene
```

Terminaldeki panic mesajını oku: `interface conversion` ne diyor?

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `x.(T)` ile kontrolsüz assertion | Yanlış tipte panic; `ok` formunu kullan |
| JSON sayısını `int` assert etmek | Unmarshal sonrası sayılar `float64`'tür |
| nil arayüzde assertion | nil arayüzde assertion başarısız olur |
| Aynı tip için uzun if zinciri | 3+ tip → type switch kullan |
| Pointer/value karışıklığı | `*MyError` ile `MyError` farklı assertion |

---

## 6. Mini Quiz

**S1:** `v, ok := x.(T)` formunda `ok == false` ise ne olur?

**S2:** `x.(string)` ne zaman panic yapar?

**S3:** JSON `map[string]any` içindeki `42` sayısını okumak için hangi tip assertion gerekir?

**S4:** Arayüz değişkeninden concrete struct'a nasıl geçilir?

**S5:** Tip assertion ile type switch arasındaki fark nedir (kısaca)?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `v` tip T'nin sıfır değerini alır; program panic olmaz.

**C2:** `x`'in altındaki concrete tip `T` değilse.

**C3:** `.(float64)` — JSON number varsayılanı float64.

**C4:** `concrete, ok := arayuzDegiskeni.(ConcreteTip)` ile.

**C5:** Assertion tek tip kontrol eder; type switch aynı ifade üzerinde çoklu tip dallanması sağlar.

</details>

---

## 7. Ödev

**Görev:** `ParseConfig(raw map[string]any) (Config, error)` yaz:

```go
type Config struct {
	Host string
	Port int
	Debug bool
}
```

- `host` → string assertion, yoksa hata
- `port` → float64'ten int'e çevir (JSON), yoksa varsayılan 8080
- `debug` → bool assertion, yoksa false

**Başarı kriteri:** Eksik/hatalı alanlarda anlamlı `error` döndür; panic olmasın.

---

## Sonraki Ders

→ [Ders 1.3.5 — Tip switch: `switch v := x.(type)`](03-05-tip-switch-switch-v-x-type.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
