# Ders 1.7.2 — `strconv` — String ↔ Sayı Dönüşümü

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.7.1 — strings](07-01-strings-split-join-contains-replace-builder.md)

---

## 1. Bu Nedir?

`strconv` paketi **string ile sayı arasında köprü** kurar. HTTP query parametreleri, form girdileri ve config dosyaları hep string gelir; hesaplama için `int`, `float64` gibi tiplere çevirmen gerekir.

Günlük hayattan örnek:

> Kasada fiyat etiketi "49,99" yazar — kasiyer bunu sayıya çevirip toplar.  
> `strconv` = Go'nun kasa çeviricisi: `"42"` → `42`, `3.14` → `"3.14"`.

```
"42"     →  strconv.Atoi     →  42 (int)
"3.14"   →  strconv.ParseFloat →  3.14 (float64)
255      →  strconv.Itoa     →  "255"
true     →  strconv.FormatBool → "true"
```

---

## 2. Neden Lazım?

| Senaryo | Fonksiyon |
|---------|-----------|
| `?page=2` query parametresi | `Atoi`, `ParseInt` |
| Fiyat / oran hesabı | `ParseFloat` |
| JSON dışı config | `ParseBool` |
| Log / yanıt formatlama | `Itoa`, `FormatFloat` |
| Hex renk kodu `#FF00AA` | `ParseUint` (base 16) |

Fiber'da `c.Query("limit")` string döner — `strconv` ile sayıya çevirirsin.

---

## 3. Nasıl Yapılır?

### strconv.Atoi ve strconv.Itoa

```go
package main

import (
	"fmt"
	"strconv"
)

func main() {
	// String → int
	sayi, err := strconv.Atoi("42")
	if err != nil {
		fmt.Println("Hata:", err)
		return
	}
	fmt.Println(sayi + 8) // 50

	// int → string
	metin := strconv.Itoa(255)
	fmt.Println(metin) // "255"
}
```

### strconv.ParseInt ve FormatInt

```go
package main

import (
	"fmt"
	"strconv"
)

func main() {
	// Base 10, 64-bit
	deger, err := strconv.ParseInt("1000", 10, 64)
	if err != nil {
		panic(err)
	}
	fmt.Println(deger)

	// int64 → string, base 16
	hex := strconv.FormatInt(255, 16)
	fmt.Println(hex) // ff
}
```

### strconv.ParseFloat ve FormatFloat

```go
package main

import (
	"fmt"
	"strconv"
)

func main() {
	fiyat, err := strconv.ParseFloat("49.99", 64)
	if err != nil {
		panic(err)
	}
	fmt.Printf("KDV dahil: %.2f\n", fiyat*1.20)

	metin := strconv.FormatFloat(3.14159, 'f', 2, 64)
	fmt.Println(metin) // 3.14
}
```

### strconv.ParseBool ve FormatBool

```go
package main

import (
	"fmt"
	"strconv"
)

func main() {
	aktif, _ := strconv.ParseBool("true")
	fmt.Println(aktif) // true

	// 1, t, T, TRUE, true, True kabul edilir
	v, _ := strconv.ParseBool("1")
	fmt.Println(v) // true

	fmt.Println(strconv.FormatBool(false)) // false
}
```

### strconv.ParseUint — hex renk kodu

```go
package main

import (
	"fmt"
	"strconv"
)

func main() {
	renk, err := strconv.ParseUint("FF5733", 16, 32)
	if err != nil {
		panic(err)
	}
	fmt.Printf("Renk değeri: %d (0x%X)\n", renk, renk)
}
```

### Hata yönetimi — kritik nokta

```go
package main

import (
	"fmt"
	"strconv"
)

func main() {
	_, err := strconv.Atoi("abc")
	if err != nil {
		// *strconv.NumError tipinde detaylı bilgi
		fmt.Println("Geçersiz sayı:", err)
	}

	_, err = strconv.Atoi("")
	if err != nil {
		fmt.Println("Boş string:", err) // strconv.ErrSyntax
	}
}
```

---

## 4. Dene

### Adım 1: Query parametresi simülasyonu

`alistirmalar/ders-1-7-2` klasöründe:

```go
package main

import (
	"fmt"
	"strconv"
)

func main() {
	limitStr := "25"
	limit, err := strconv.Atoi(limitStr)
	if err != nil {
		fmt.Println("Varsayılan limit: 10")
		limit = 10
	}
	fmt.Printf("Sayfa başına %d kayıt\n", limit)
}
```

### Adım 2: Geçersiz girdi testi

```go
for _, girdi := range []string{"10", "abc", "", "-5"} {
	n, err := strconv.Atoi(girdi)
	if err != nil {
		fmt.Printf("%q → hata: %v\n", girdi, err)
		continue
	}
	fmt.Printf("%q → %d\n", girdi, n)
}
```

### Adım 3: Fiyat formatlama

```go
fiyat := 1299.5
fmt.Println(strconv.FormatFloat(fiyat, 'f', 2, 64) + " TL")
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `Atoi` hatasını yok saymak | Kullanıcı girdisi her zaman geçerli değil; `err` kontrol et |
| `ParseFloat("49,99")` — virgül | Go nokta bekler; Türkçe format için önce `Replace` |
| `Itoa` ile `int64` dönüştürmek | `FormatInt(i, 10)` kullan |
| `Atoi` sonucunu `int32`'ye sığdırmak | Taşma riski; `ParseInt` ile bit boyutu belirt |
| `FormatFloat` 'g' modunu karıştırmak | `'f'` sabit ondalık, `'e'` bilimsel gösterim |

---

## 6. Mini Quiz

**S1:** `strconv.Atoi("007")` ne döndürür?

**S2:** `ParseInt("FF", 16, 8)` başarılı olur mu? Neden?

**S3:** `ParseBool` hangi string değerlerini `true` kabul eder?

**S4:** HTTP query'den gelen `"3.14"` için hangi fonksiyonu kullanırsın?

**S5:** `strconv.Itoa(0)` ne üretir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `7, nil` — baştaki sıfırlar yok sayılır.

**C2:** Hayır — `255` değeri 8-bit signed int'e sığmaz; taşma hatası.

**C3:** `1`, `t`, `T`, `true`, `TRUE`, `True`.

**C4:** `strconv.ParseFloat(s, 64)`.

**C5:** `"0"`.

</details>

---

## 7. Ödev

**Görev:** Sayfalama parametresi ayrıştırıcı yaz:

- `page` ve `limit` string olarak gelir
- Geçersizse varsayılan: `page=1`, `limit=20`
- `limit` 1–100 arasında değilse 20'ye düşür
- Sonuç: `offset = (page-1) * limit` hesapla ve yazdır

**Başarı kriteri:** `"abc"`, `"0"`, `"150"` gibi edge case'lerde doğru varsayılanlar.

---

## Sonraki Ders

→ [Ders 1.7.3 — `time` — Time, Duration, Parse, Format](07-03-time-time-duration-parse-format-sleep-ticker.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
