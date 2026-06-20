# Ders 1.4.1 — `new(expr)` — İfade ile Pointer Oluşturma (Go 1.26)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.3.7 — Stringer arayüzü](03-07-stringer-arayuzu-ve-fmt-stringer.md)

---

## 1. Bu Nedir?

Go 1.26'dan itibaren yerleşik `new` fonksiyonu sadece **tip** değil, **ifade (expression)** de kabul eder.

**Eski kullanım (hâlâ geçerli):**

```go
p := new(int)   // *int, değer 0 (sıfır değer)
```

**Go 1.26 yeniliği:**

```go
p := new(42)           // *int, değer 42
s := new("Go")         // *string, değer "Go"
ptr := new(int64(300)) // *int64, değer 300
```

`new(expr)` şunu yapar:

1. `expr`'in tipinde yeni bir değişken ayırır
2. Değişkeni `expr`'in değeriyle başlatır
3. Adresini (`*T`) döndürür

Günlük hayattan örnek:

> **Eski yol** = boş kutu al, sonra içine eşya koy, adresini yaz.  
> **new(expr)** = dolu kutu hazırla, adresini ver.  
> Tek adımda "şu değerin pointer'ını istiyorum" dersin.

```
Go 1.25 ve öncesi:
  x := int64(300)
  ptr := &x

Go 1.26+:
  ptr := new(int64(300))
```

---

## 2. Neden Lazım?

Özellikle **opsiyonel alanlar** için pointer gerekir:

- JSON'da `"age": null` vs `"age": 25` ayrımı (`*int` alan)
- Protobuf / OpenAPI optional field
- Config struct'larında "ayarlanmış mı?" kontrolü

Eskiden basit bir sayının pointer'ı için geçici değişken şarttı:

```go
// Go 1.25 — 2 satır, geçici değişken
x := int64(300)
ptr := &x
```

Go 1.26 ile tek satır:

```go
ptr := new(int64(300))
```

Resmi Go 1.26 blog yazısındaki örnek tam olarak budur.

---

## 3. Nasıl Yapılır?

### Go 1.26 resmi örneği — `new(int64(300))`

```go
package main

import "fmt"

func main() {
	// Go 1.25 ve öncesi
	x := int64(300)
	ptrEski := &x

	// Go 1.26+
	ptrYeni := new(int64(300))

	fmt.Println(*ptrEski) // 300
	fmt.Println(*ptrYeni) // 300
	fmt.Printf("Tip: %T\n", ptrYeni) // *int64
}
```

### Temel literal pointer'ları

```go
pInt := new(42)              // *int → 42
pStr := new("merhaba")       // *string → "merhaba"
pBool := new(true)           // *bool → true
pSlice := new([]int{1, 2, 3}) // *[]int → [1 2  3]
```

### Struct literal ile

```go
type Kullanici struct {
	Ad  string
	Yas *int // opsiyonel — nil = bilinmiyor
}

func main() {
	u := Kullanici{
		Ad:  "Ayşe",
		Yas: new(28),
	}
	fmt.Println(*u.Yas) // 28
}
```

### Fonksiyon çağrısı sonucu

```go
func yasHesapla(dogumYili int) int {
	return 2026 - dogumYili
}

type Person struct {
	Ad  string
	Yas *int
}

p := Person{
	Ad:  "Ali",
	Yas: new(yasHesapla(1990)),
}
```

### JSON opsiyonel alan — pratik kullanım

```go
package main

import (
	"encoding/json"
	"fmt"
)

type Urun struct {
	Ad       string   `json:"ad"`
	Indirim  *float64 `json:"indirim,omitempty"` // nil → JSON'da yok
}

func main() {
	// İndirim yok
	u1 := Urun{Ad: "Laptop"}
	b1, _ := json.Marshal(u1)
	fmt.Println(string(b1)) // {"ad":"Laptop"}

	// İndirim var — Go 1.26 ile tek satır
	u2 := Urun{
		Ad:      "Telefon",
		Indirim: new(15.5),
	}
	b2, _ := json.Marshal(u2)
	fmt.Println(string(b2)) // {"ad":"Telefon","indirim":15.5}
}
```

### Eski `new(T)` — sıfır değer

```go
p := new(int)     // *int, değer 0
p2 := new(string) // *string, değer ""
```

Hâlâ geçerli — sadece başlangıç değeri sıfır değerdir.

### Geçersiz kullanımlar

```go
// p := new(nil)  // DERLEME HATASI — nil'in tipi yok

// Yan etkili ifade — kaçın
// p := new(riskyFunction()) // çalışır ama önerilmez
```

---

## 4. Dene

### Adım 1: int64(300) karşılaştırması

`alistirmalar/ders-1-4-1` klasöründe resmi örneği çalıştır:

```powershell
go version   # go1.26 veya üzeri olmalı
go run main.go
```

### Adım 2: JSON opsiyonel alan

Yukarıdaki `Urun` struct'ını kullan. `Indirim: new(20.0)` ile marshal et; çıktıda `"indirim":20` gör.

### Adım 3: Tip kontrolü

```go
ptr := new(int64(300))
fmt.Printf("%T → %d\n", ptr, *ptr)
```

`*int64` ve `300` yazdığını doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `new(nil)` yazmak | Derleme hatası — nil'in concrete tipi yok |
| Go 1.25'te `new(42)` denemek | Go 1.26 özelliği; eski sürümde derlenmez |
| Her yerde `new(expr)` kullanmak | Struct için `&T{...}` hâlâ okunaklı; abartma |
| Yan etkili ifade geçirmek | `new(f())` — f iki kez çağrılabilir; değişkene al |
| `new(expr)` ile `make()` karıştırmak | `make` slice/map/channel içindir; `new` pointer döndürür |

---

## 6. Mini Quiz

**S1:** Go 1.26'da `new(int64(300))` ne döndürür?

**S2:** `new(42)` ile `new(int)` arasındaki fark nedir?

**S3:** Neden JSON struct'larında `*int` gibi pointer alanlar kullanılır?

**S4:** `new(nil)` neden geçersizdir?

**S5:** Go 1.25'te `int64(300)` pointer'ı nasıl oluşturulurdu?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `*int64` tipinde pointer; gösterdiği değer 300.

**C2:** `new(42)` değeri 42 ile başlatır; `new(int)` sıfır değer (0) ile başlatır.

**C3:** nil = alan yok/opsiyonel; pointer = değer var — JSON'da null vs değer ayrımı.

**C4:** nil untyped'dır; derleyici hangi tip için bellek ayıracağını bilemez.

**C5:** `x := int64(300); ptr := &x` — geçici değişken + adres operatörü.

</details>

---

## 7. Ödev

**Görev:** `APIConfig` struct'ı oluştur:

```go
type APIConfig struct {
	Host    string
	Port    *int
	Timeout *int  // saniye, opsiyonel
	Debug   *bool
}
```

- `Port` için `new(8080)` kullan
- `Timeout` nil bırak (JSON'da görünmesin)
- `Debug` için `new(true)` kullan
- `json.Marshal` ile çıktıyı yazdır

**Başarı kriteri:** JSON'da `timeout` alanı olmasın; `port` ve `debug` doğru görünsün.

---

## Sonraki Ders

→ [Ders 1.4.2 — Özyinelemeli generic tipler](04-02-ozyinelemeli-generic-tipler-kendi-kendine-referans-veren-constraint.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
