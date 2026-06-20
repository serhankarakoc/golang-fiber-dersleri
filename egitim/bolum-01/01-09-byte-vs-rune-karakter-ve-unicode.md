# Ders 1.1.9 — byte vs rune — Karakter ve Unicode

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** [Ders 1.1.8 — Temel Tipler](01-08-temel-tipler-bool-string-int-int8-16-32-64-uint-float32-64.md)

---

## 1. Bu Nedir?

Go'da **string** aslında **UTF-8 kodlanmış byte dizisidir**. Tek bir "harf" ile tek bir byte aynı şey değildir.

- **`byte`** = `uint8` takma adı. 0–255 arası ham byte.
- **`rune`** = `int32` takma adı. Bir **Unicode kod noktası** (gerçek karakter).

Günlük hayattan örnek:

> Bir kitabı düşün.  
> **byte** = sayfadaki her bir harf veya sembolün **mürekkep noktası** (ham parça).  
> **rune** = okuyucunun gördüğü **anlamlı harf** (A, ğ, 世, 😀).

```
"Go"     →  2 byte, 2 rune  (ASCII — her harf 1 byte)
"Gö"     →  3 byte, 2 rune  (ö = 2 byte)
"İstanbul" → 9 byte, 8 rune (İ = 2 byte)
```

---

## 2. Neden Lazım?

API geliştirirken metin işleme hataları en sık buradan çıkar:

- Kullanıcı adı uzunluğu limiti → `len(s)` byte sayar, karakter saymaz
- Şifre doğrulama → Türkçe karakterler yanlış kesilebilir
- JSON, URL, log mesajları → UTF-8 bozulursa garip karakterler görünür

Fiber handler'ında `"Merhaba Dünya"[7]` ile tek bir harf alamazsın — byte alırsın. Doğru yol: `range` veya `utf8` paketi.

---

## 3. Nasıl Yapılır?

### byte — ham veri

```go
package main

import "fmt"

func main() {
	s := "Go"
	fmt.Println(len(s))        // 2 (byte sayısı)
	fmt.Println(s[0])          // 71 ('G' ASCII)
	fmt.Printf("%T\n", s[0])   // uint8

	// byte slice'a çevirme
	b := []byte(s)
	fmt.Println(b) // [71 111]
}
```

### rune — Unicode karakter

```go
package main

import "fmt"

func main() {
	// Tek tırnak = rune literal
	var r rune = 'ğ'
	fmt.Printf("Karakter: %c, Kod: %U, Tip: %T\n", r, r, r)
	// Karakter: ğ, Kod: U+011F, Tip: int32

	s := "ğ"
	fmt.Println(len(s)) // 2 byte!
}
```

### range ile karakter karakter gezme

```go
package main

import "fmt"

func main() {
	s := "Gö"

	fmt.Println("Byte indeksi ile:")
	for i := 0; i < len(s); i++ {
		fmt.Printf("  [%d] = %d (%c)\n", i, s[i], s[i])
	}
	// [0]=71(G), [1]=195(?), [2]=182(?)

	fmt.Println("\nrange ile (rune):")
	for i, r := range s {
		fmt.Printf("  [%d] = %U (%c)\n", i, r, r)
	}
	// [0]=U+0047(G), [2]=U+00F6(ö) — dikkat: indeks 2'ye atlar
}
```

### utf8 paketi ile karakter sayma

```go
package main

import (
	"fmt"
	"unicode/utf8"
)

func main() {
	kelime := "İstanbul"
	fmt.Println("Byte:", len(kelime))              // 9
	fmt.Println("Karakter:", utf8.RuneCountInString(kelime)) // 8
}
```

### string ↔ []rune dönüşümü

```go
package main

import "fmt"

func main() {
	s := "Merhaba"
	runes := []rune(s)
	runes[0] = 'K'
	sonuc := string(runes)
	fmt.Println(sonuc) // Kerhaba
}
```

---

## 4. Dene

### Adım 1: Byte vs karakter farkını gör

`byte_rune.go` oluştur:

```go
package main

import (
	"fmt"
	"unicode/utf8"
)

func main() {
	kelime := "Çay"
	fmt.Println("len:", len(kelime))
	fmt.Println("rune sayısı:", utf8.RuneCountInString(kelime))

	for i, r := range kelime {
		fmt.Printf("i=%d r=%c U+%04X\n", i, r, r)
	}
}
```

Çalıştır: `go run byte_rune.go`

### Adım 2: Yanlış kesmeyi dene

```go
s := "Gö"
fmt.Println(s[:2]) // "G" — ö kesildi!
fmt.Println(string([]rune(s)[:2])) // "Gö" — doğru
```

### Adım 3: Not kartı

```
len(string)  → byte sayısı
range string → rune (karakter)
byte         → uint8, ham veri
rune         → int32, Unicode kod noktası
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `len("İ") == 1` sanmak | `İ` 2 byte; `len` = 2 döner. |
| `string[3]` ile 4. karakteri almak | 4. **byte**'ı alırsın; Türkçe metinde karakter ortadan kesilir. |
| `"ğ"` ile `'ğ'` karıştırmak | `"ğ"` string (2 byte), `'ğ'` rune (int32). |
| ASCII varsayarak substring | UTF-8'de güvenli kesim için `[]rune` veya `utf8` kullan. |
| `byte` ile `rune` toplamak | Tip uyumsuzluğu; önce dönüştür. |

---

## 6. Mini Quiz

**S1:** `byte` ve `rune` hangi tiplerin takma adıdır?

**S2:** `"Merhaba"` için `len()` ne döndürür — byte mı karakter mi?

**S3:** `'A'` ve `"A"` arasındaki fark nedir?

**S4:** `"Gö"` string'inde `range` ile döngü kaç iterasyon yapar?

**S5:** Kullanıcı adı max 10 **karakter** limiti için hangi yöntem doğrudur?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `byte` = `uint8`, `rune` = `int32`.

**C2:** Byte sayısı (7). Her harf ASCII olduğu için bu sefer aynı, ama `len` her zaman byte sayar.

**C3:** `'A'` rune (int32, tek karakter), `"A"` string (byte dizisi).

**C4:** 2 iterasyon (G ve ö — iki rune).

**C5:** `utf8.RuneCountInString(s) <= 10` veya `len([]rune(s)) <= 10`.

</details>

---

## 7. Ödev

**Görev:** "Metin Analiz Aracı"

1. Kullanıcıdan (sabit string olarak) bir Türkçe kelime al: `"Göğüs"`.
2. Yazdır: byte sayısı, karakter sayısı, her karakterin Unicode kodu.
3. İlk 2 **karakteri** doğru şekilde kesen fonksiyon yaz (`ilkNRunes(s string, n int) string`).
4. Yanlış kesim (`s[:2]`) ile doğru kesimi karşılaştır; farkı yorumla.

**Başarı kriteri:** Program derleniyor, `Göğüs` için karakter sayısı 5, byte sayısı 7 civarında ve `ilkNRunes("Göğüs", 2)` = `"Gö"` dönüyorsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.10 — Sıfır Değerler (zero value)](01-10-sifir-degerler-zero-value-tanimsiz-degisken-olmaz.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
