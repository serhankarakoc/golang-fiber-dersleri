# Ders 1.1.8 — Temel Tipler: bool, string, int, int8/16/32/64, uint, float32/64

🟢 **Seviye:** Başlangıç  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.1.7 — Değişkenler: var, :=, const, iota](01-07-degiskenler-var-sabitler-const-iota.md)

---

## 1. Bu Nedir?

Go'daki **temel tipler (basic types)**, en basit veri birimleridir. Daha karmaşık struct, slice, map hepsi bunların üzerine inşa edilir.

Günlük hayattan örnek:

> Bir form düşün.  
> **bool** = evet/hayır kutucuğu (onayladım mı?).  
> **string** = metin alanı (ad, adres, e-posta).  
> **int** = tam sayı (yaş, adet — platforma göre 32 veya 64 bit).  
> **int8/16/32/64** = kesin boyutlu tam sayı (protokol, dosya formatı).  
> **uint** = negatif olmayan tam sayı (hash, boyut).  
> **float32/64** = ondalıklı sayı (fiyat, oran, sıcaklık).

```
bool     →  true / false
string   →  "Merhaba" (UTF-8 byte dizisi)
int      →  ..., -1, 0, 1, ... (makineye bağlı)
float64  →  3.14, -0.001 (varsayılan ondalık)
```

---

## 2. Neden Lazım?

API geliştirirken doğru tip seçimi performans ve doğruluk sağlar:

- Kullanıcı yaşı → `int` veya `uint8` (0-255 yeterliyse)
- Fiyat → `float64` veya para için `int64` (kuruş cinsinden — tercih edilen)
- Aktif mi? → `bool`
- E-posta → `string`

Yanlış tip: `float64` ile para toplama (yuvarlama hatası), `int8` ile büyük sayaç (taşma).

---

## 3. Nasıl Yapılır?

### bool

```go
package main

import "fmt"

func main() {
	aktif := true
	onayli := false

	fmt.Println(aktif && onayli)  // false
	fmt.Println(aktif || onayli)  // true
	fmt.Println(!aktif)           // false

	// Karşılaştırma sonucu bool
	yas := 20
	fmt.Println(yas >= 18) // true
}
```

### string

```go
func main() {
	ad := "Serhan"
	soyad := "KARAKOÇ"
	tamAd := ad + " " + soyad

	fmt.Println(tamAd)
	fmt.Println(len(tamAd))       // byte uzunluğu (UTF-8)
	fmt.Println(len("İstanbul"))  // 8 (İ = 2 byte)

	// Raw string — kaçış karakteri yok
	yol := `C:\Users\Pc\projeler`
	fmt.Println(yol)

	// Karakter erişimi (byte — Unicode dersinde detay)
	fmt.Println(tamAd[0]) // ilk byte
}
```

### int ve boyutlu tamsayılar

```go
import (
	"fmt"
	"math"
)

func main() {
	var sayi int = 42        // platform: 32 veya 64 bit
	var kucuk int8 = 127     // -128 .. 127
	var buyuk int64 = 1_000_000_000

	var pozitif uint = 100
	var bayt uint8 = 255

	fmt.Println(sayi, kucuk, buyuk, pozitif, bayt)

	// Taşma örneği (int8)
	var x int8 = 127
	x++ // -128 olur (overflow, sessiz)
	fmt.Println(x)
}
```

Sayı okunabilirliği için alt çizgi:

```go
n := 1_000_000
```

### float32 ve float64

```go
func main() {
	var f32 float32 = 3.14
	f64 := 3.141592653589793

	fmt.Printf("f32: %.20f\n", f32)
	fmt.Printf("f64: %.20f\n", f64)

	// Para için float riski
	a := 0.1
	b := 0.2
	fmt.Println(a+b == 0.3) // false!

	// math paketi
	fmt.Println(math.Sqrt(2))
}
```

Para hesabı için pratik desen:

```go
type Kurus int64 // 1 TL = 100 kuruş

func (k Kurus) TL() float64 {
	return float64(k) / 100
}

func main() {
	fiyat := Kurus(1999) // 19.99 TL
	fmt.Printf("%.2f TL\n", fiyat.TL())
}
```

### Tip dönüşümü (casting)

Go **implicit conversion yapmaz**:

```go
var i int = 42
var f float64 = float64(i)
var u uint = uint(i)

// var sum = i + f  // HATA: mismatched types

var b byte = 65
s := string(b) // "A" — tek byte'dan string, Unicode için uygun değil
fmt.Println(s)
```

### fmt ile yazdırma

```go
import "fmt"

func main() {
	n := 255
	fmt.Printf("decimal: %d\n", n)
	fmt.Printf("binary: %b\n", n)
	fmt.Printf("hex: %X\n", n)
	fmt.Printf("float: %.2f\n", 19.999)
}
```

### Tüm temel tipler özeti

| Tip | Açıklama | Örnek kullanım |
|-----|----------|----------------|
| `bool` | Mantıksal | `isActive`, `hasError` |
| `string` | UTF-8 metin | `email`, `title` |
| `int` | Platform int | döngü sayacı, index |
| `int8/16/32/64` | Sabit boyut | binary protokol |
| `uint`, `uint8`… | İşaretsiz | `len`, hash, `byte` alias |
| `float32` | 32-bit float | grafik, oyun (nadiren) |
| `float64` | 64-bit float | bilimsel, varsayılan ondalık |

### Karşılaştırma ve tip güvenliği

```go
func yasGrubu(yas int) string {
	switch {
	case yas < 0:
		return "Geçersiz"
	case yas < 18:
		return "Reşit değil"
	default:
		return "Reşit"
	}
}

func main() {
	fmt.Println(yasGrubu(17))
	fmt.Println(yasGrubu(25))
}
```

---

## 4. Dene

### Adım 1: Tip laboratuvarı

```go
package main

import (
	"fmt"
	"reflect"
	"unsafe"
)

func main() {
	tipler := []any{
		true,
		"Go",
		int(1),
		int8(1),
		int32(1),
		uint(1),
		float32(1.0),
		float64(1.0),
	}

	for _, v := range tipler {
		t := reflect.TypeOf(v)
		fmt.Printf("%-10v → tip: %-8s boyut: %d byte\n",
			v, t.Kind(), unsafe.Sizeof(v))
	}
}
```

Çalıştır; hangi tipin kaç byte olduğunu gör.

### Adım 2: string birleştirme

Ad, soyad, yaş bilgisini `string` birleştirme ve `fmt.Sprintf` ile yaz:

```go
mesaj := fmt.Sprintf("Kullanıcı: %s %s, yaş: %d", ad, soyad, yas)
```

### Adım 3: float tuzağı

```go
fmt.Println(0.1 + 0.2)
fmt.Printf("%.17f\n", 0.1+0.2)
```

Neden `0.3` olmadığını not al.

### Adım 4: Tip dönüşümü

`int` → `float64` → `int` dönüşümünde kesir kaybını gözlemle:

```go
f := float64(9) / 2
fmt.Println(f)       // 4.5
i := int(f)
fmt.Println(i)       // 4
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `int` ile `int32`'yi doğrudan toplamak | Explicit cast gerekir: `int(a) + int(b)`. |
| Para için `float64` kullanmak | Yuvarlama hatası; kuruş cinsinden `int64` tercih et. |
| `len("İ") == 1 sanmak | `len` byte sayar; `İ` 2 byte. Karakter sayısı için `range` veya `utf8`. |
| `string(123)` ile sayıyı metne çevirmek | Unicode kod noktası üretir; `strconv.Itoa` kullan. |
| `uint` ile negatif değer atamak | Derleme hatası; işaretli tip kullan. |

---

## 6. Mini Quiz

**S1:** Go'da varsayılan ondalık tip hangisi?

**S2:** `bool` zero value nedir?

**S3:** `int` ile `int64` aynı boyutta mı?

**S4:** `"Go"[0]` ne döndürür, tipi ne?

**S5:** Neden `0.1 + 0.2 == 0.3` false olabilir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `float64` (kısa bildirimde ondalık literal float64 olur).

**C2:** `false`

**C3:** Platforma bağlı; 64-bit sistemde genelde ikisi de 64 bit, ama tip olarak farklıdır — dönüşüm gerekir.

**C4:** `71` (byte), tip `uint8`/`byte` — 'G' harfinin ASCII/UTF-8 ilk byte'ı.

**C5:** IEEE 754 kayan nokta gösterimi 0.1 ve 0.2'yi tam temsil edemez; toplam 0.3'e eşit olmayabilir.

</details>

---

## 7. Ödev

**Görev:** "Tip Seçici Profil Kartı"

1. Bir kullanıcı profili için şu alanları tanımla (uygun tip seç, yanına nedenini yaz):
   - ID, ad, soyad, e-posta, yaş, aktif mi, bakiye (TL), puan (0.0-5.0)
2. Profil bilgisini tek satır özet string olarak yazdıran fonksiyon yaz.
3. `yasGrubu` benzeri `bakiyeDurumu(bakiye Kurus int64)` fonksiyonu yaz (düşük/orta/yüksek).
4. Tip laboratuvarı programını çalıştır; profil alanlarının boyutlarını tabloya ekle.
5. Bir alan için yanlış tip seç (ör. yaş için float); sorunu açıkla.

**Başarı kriteri:** Program derleniyor, en az 4 farklı temel tip kullanılıyor ve para alanı float değil int tabanlıysa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.9 — byte vs rune — Karakter ve Unicode](01-09-byte-vs-rune-karakter-ve-unicode.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
