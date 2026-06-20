# Ders 1.1.10 — Sıfır Değerler (zero value) — Tanımsız Değişken Olmaz

🟢 **Seviye:** Başlangıç  
**Süre:** ~25 dakika  
**Ön koşul:** [Ders 1.1.9 — byte vs rune](01-09-byte-vs-rune-karakter-ve-unicode.md)

---

## 1. Bu Nedir?

Go'da bir değişken tanımladığında değer vermezsen Go **otomatik bir başlangıç değeri** atar. Buna **sıfır değer (zero value)** denir.

Go'da **tanımsız (uninitialized) değişken yoktur**. Her değişkenin her zaman bir değeri vardır.

Günlük hayattan örnek:

> Yeni bir daireye taşındın. Mobilya yok ama duvarlar, kapı, prizler **hazır durumda**.  
> Zero value = "boş ama **tanımlı**" durum.  
> Python/JavaScript'teki `undefined` gibi belirsizlik Go'da yok.

```
int     →  0
float64 →  0.0
bool    →  false
string  →  ""  (boş string, nil değil)
pointer →  nil
slice   →  nil
map     →  nil
```

---

## 2. Neden Lazım?

Zero value sayesinde:

- Değişkeni kullanmadan önce "acaba değer atandı mı?" diye düşünmezsin
- Struct alanları otomatik dolar — kısmi başlatma güvenli
- API'de `bool` alanı zero value `false` → "varsayılan kapalı" mantığı kolay

Fiber handler'ında `var kullanici User` yazdığında tüm alanlar güvenli başlangıç değerine sahip olur.

---

## 3. Nasıl Yapılır?

### Temel tipler

```go
package main

import "fmt"

func main() {
	var sayi int
	var oran float64
	var aktif bool
	var isim string

	fmt.Println(sayi)   // 0
	fmt.Println(oran)   // 0
	fmt.Println(aktif)  // false
	fmt.Println(isim)   // (boş satır — "")
	fmt.Printf("isim == \"\": %v\n", isim == "")
}
```

### Pointer, slice, map, channel

```go
package main

import "fmt"

func main() {
	var p *int
	var s []int
	var m map[string]int
	var ch chan int

	fmt.Println("pointer:", p == nil)  // true
	fmt.Println("slice:", s == nil)    // true
	fmt.Println("map:", m == nil)      // true
	fmt.Println("channel:", ch == nil) // true
}
```

### Struct zero value

```go
package main

import "fmt"

type Kullanici struct {
	ID     int
	Ad     string
	Aktif  bool
	Puan   float64
	Etiket []string
}

func main() {
	var u Kullanici
	fmt.Printf("%+v\n", u)
	// {ID:0 Ad: Aktif:false Puan:0 Etiket:[]}
}
```

### := ile bildirim vs zero value

```go
package main

import "fmt"

func main() {
	// := kullanırsan sağ taraf zorunlu
	x := 42
	fmt.Println(x)

	// var ile zero value alırsın
	var y int
	y = y + 10 // zero value 0'dan başlar
	fmt.Println(y) // 10
}
```

### Zero value ile çalışan mantık

```go
package main

import "fmt"

type Ayarlar struct {
	Port    int
	Timeout int // saniye, 0 = varsayılan kullan
}

func portGoster(a Ayarlar) {
	port := a.Port
	if port == 0 {
		port = 8080 // zero value → varsayılan
	}
	fmt.Println("Port:", port)
}

func main() {
	portGoster(Ayarlar{})      // Port: 8080
	portGoster(Ayarlar{Port: 3000}) // Port: 3000
}
```

---

## 4. Dene

### Adım 1: Zero value laboratuvarı

```go
package main

import "fmt"

func main() {
	tipler := struct {
		i int
		f float64
		b bool
		s string
	}{}

	fmt.Printf("%+v\n", tipler)
}
```

### Adım 2: Struct karşılaştır

```go
var a, b Kullanici
fmt.Println(a == b) // true — ikisi de zero value
```

### Adım 3: nil slice vs boş slice

```go
var nilSlice []int
bosSlice := []int{}
fmt.Println(nilSlice == nil) // true
fmt.Println(bosSlice == nil) // false
fmt.Println(len(nilSlice), len(bosSlice)) // 0, 0 — ikisi de len 0
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| "Değer atamadım, undefined olur" | Go'da undefined yok; zero value atanır. |
| `string` zero value = nil sanmak | `""` boş string; nil string diye bir şey yok. |
| Zero value map'e yazmak | `var m map[string]int` nil map — yazma **panic** verir. Önce `make` kullan. |
| Zero value slice'a append | Nil slice'a append **çalışır** — Go otomatik allocate eder. |
| `false` zero value'yu "atanmamış" sanmak | `false` geçerli bir değer; pointer veya `*bool` ile ayırt et. |

---

## 6. Mini Quiz

**S1:** `var x int` bildiriminden sonra `x`'in değeri nedir?

**S2:** Hangi tiplerin zero value'su `nil`'dir?

**S3:** `string` zero value nedir — `nil` mi `""` mi?

**S4:** `var s []int` slice'a `append(s, 1)` yapılabilir mi?

**S5:** Struct'taki tüm alanlar zero value alır mı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `0`

**C2:** Pointer, slice, map, channel, function, interface.

**C3:** `""` (boş string).

**C4:** Evet — nil slice'a append güvenlidir.

**C5:** Evet — her alan kendi tipinin zero value'sunu alır.

</details>

---

## 7. Ödev

**Görev:** "Zero Value Profil Sistemi"

1. `Profil` struct'ı tanımla: `ID int`, `Ad string`, `Yas int`, `Aktif bool`, `Etiketler []string`.
2. Zero value ile bir profil oluştur; tüm alanları yazdır.
3. "Boş profil mi?" kontrol eden `bosMu(p Profil) bool` fonksiyonu yaz (Ad boş ve ID 0 ise boş).
4. Zero value map ile yazmayı dene — panic'i gözlemle, sonra `make` ile düzelt.

**Başarı kriteri:** `bosMu(Profil{})` true döner, map panic'i anlatılmış ve `make` ile çalışan versiyon yazılmışsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.11 — fmt Paketi: Print, Printf, Println, Sprintf](01-11-fmt-paketi-print-printf-println-sprintf.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
