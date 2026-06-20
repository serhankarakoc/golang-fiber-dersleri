# Ders 1.1.12 — Kontrol Akışı: if, switch, for, range, break, continue

🟢 **Seviye:** Başlangıç  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.1.11 — fmt Paketi](01-11-fmt-paketi-print-printf-println-sprintf.md)

---

## 1. Bu Nedir?

**Kontrol akışı**, programın hangi satırın ne zaman çalışacağını belirler. Go'da karar verme ve tekrar için temel yapılar:

- **`if` / `else`** — koşullu dallanma
- **`switch`** — çoklu seçim
- **`for`** — döngü (Go'da **tek** döngü anahtar kelimesi)
- **`range`** — koleksiyon üzerinde gezme
- **`break` / `continue`** — döngüyü kır / atla

Günlük hayattan örnek:

> Trafik ışığı düşün.  
> **if** = "Kırmızıysa dur, değilse git."  
> **switch** = "Yeşil → git, sarı → yavaşla, kırmızı → dur."  
> **for** = "10 tur koş."  
> **range** = "Sıradaki her öğrenciyi çağır."  
> **break** = "3. turda pes et."  
> **continue** = "Yorgun olanı atla, sonrakine geç."

---

## 2. Neden Lazım?

API handler'larında sürekli karar verirsin:

- HTTP method GET mi POST mu? → `switch`
- Kullanıcı yetkili mi? → `if`
- Liste üzerinde işlem → `for` + `range`
- İlk eşleşmede dur → `break`

Go'da `while` yok — her tekrar `for` ile yazılır. Bu sadeleştirme bilinçli bir tasarım kararıdır.

---

## 3. Nasıl Yapılır?

### if / else

```go
package main

import "fmt"

func main() {
	yas := 20

	if yas >= 18 {
		fmt.Println("Reşit")
	} else {
		fmt.Println("Reşit değil")
	}

	// if içinde kısa bildirim
	if puan := 85; puan >= 90 {
		fmt.Println("AA")
	} else if puan >= 70 {
		fmt.Println("Geçti")
	} else {
		fmt.Println("Kaldı")
	}
}
```

### switch

```go
package main

import "fmt"

func main() {
	method := "POST"

	switch method {
	case "GET":
		fmt.Println("Veri oku")
	case "POST":
		fmt.Println("Veri oluştur")
	case "PUT", "PATCH":
		fmt.Println("Veri güncelle")
	case "DELETE":
		fmt.Println("Veri sil")
	default:
		fmt.Println("Bilinmeyen method")
	}

	// Koşullu switch (if zinciri gibi)
	sicaklik := 38
	switch {
	case sicaklik < 0:
		fmt.Println("Don")
	case sicaklik < 20:
		fmt.Println("Serin")
	case sicaklik < 35:
		fmt.Println("Ilık")
	default:
		fmt.Println("Sıcak")
	}
}
```

### for — klasik, while, sonsuz

```go
package main

import "fmt"

func main() {
	// Klasik
	for i := 0; i < 5; i++ {
		fmt.Print(i, " ")
	}
	fmt.Println()

	// While gibi
	n := 10
	for n > 0 {
		n /= 2
	}
	fmt.Println("n:", n)

	// Sonsuz (dikkatli kullan)
	sayac := 0
	for {
		sayac++
		if sayac >= 3 {
			break
		}
	}
}
```

### range — slice, map, string

```go
package main

import "fmt"

func main() {
	// Slice
	sayilar := []int{10, 20, 30}
	for i, v := range sayilar {
		fmt.Printf("[%d]=%d ", i, v)
	}
	fmt.Println()

	// Sadece değer
	for _, v := range sayilar {
		fmt.Print(v, " ")
	}
	fmt.Println()

	// Map
	roller := map[string]int{"admin": 1, "user": 2}
	for anahtar, deger := range roller {
		fmt.Printf("%s→%d ", anahtar, deger)
	}
	fmt.Println()

	// String (rune)
	for i, r := range "Go" {
		fmt.Printf("%d:%c ", i, r)
	}
	fmt.Println()
}
```

### break ve continue

```go
package main

import "fmt"

func main() {
	for i := 1; i <= 10; i++ {
		if i%2 == 0 {
			continue // çiftleri atla
		}
		if i > 7 {
			break // 7'den sonra dur
		}
		fmt.Print(i, " ")
	}
	fmt.Println()
	// 1 3 5 7
}
```

### switch + fallthrough (nadir)

```go
package main

import "fmt"

func main() {
	deger := 1
	switch deger {
	case 1:
		fmt.Println("Bir")
		fallthrough // bir sonraki case'e düş (Go'da varsayılan break)
	case 2:
		fmt.Println("İki")
	}
	// Çıktı: Bir \n İki
}
```

---

## 4. Dene

### Adım 1: HTTP status yorumlayıcı

```go
package main

import "fmt"

func statusMesaji(kod int) string {
	switch {
	case kod >= 200 && kod < 300:
		return "Başarılı"
	case kod >= 400 && kod < 500:
		return "İstemci hatası"
	case kod >= 500:
		return "Sunucu hatası"
	default:
		return "Bilinmeyen"
	}
}

func main() {
	for _, kod := range []int{200, 404, 500, 999} {
		fmt.Printf("%d → %s\n", kod, statusMesaji(kod))
	}
}
```

### Adım 2: FizzBuzz

1'den 20'ye kadar say:
- 3'e bölünüyorsa "Fizz"
- 5'e bölünüyorsa "Buzz"
- Her ikisine "FizzBuzz"
- Değilse sayının kendisi

### Adım 3: range ile indeks tuzağı

```go
for i, v := range []int{1, 2, 3} {
	fmt.Println(i, v)
}
// i ve v'nin scope'u sadece for bloğu içinde
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `while` aramak | Go'da yok; `for koşul { }` kullan. |
| switch'te fallthrough varsaymak | Go'da varsayılan **break** — case bitince çıkar. |
| range'de slice'ı değiştirmek | `v` kopya; indeks ile değiştir: `sayilar[i] = x`. |
| `if x = 5` yazmak | Atama if'te `:=` veya `=` ile yapılır: `if x := 5; x > 0`. |
| Sonsuz for'da break unutmak | CPU %100; çıkış koşulu veya break şart. |

---

## 6. Mini Quiz

**S1:** Go'da kaç tane döngü anahtar kelimesi var?

**S2:** `switch`'te case bittikten sonra ne olur (fallthrough yoksa)?

**S3:** `for i, v := range slice` — `v` orijinal eleman mı kopya mı?

**S4:** `continue` ne yapar?

**S5:** `if err := islem(); err != nil { }` kalıbının adı nedir (yaygın kullanım)?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Bir tane: `for`.

**C2:** Switch'ten çıkılır (implicit break).

**C3:** Kopya — primitive tiplerde değişiklik orijinale yansımaz.

**C4:** Mevcut iterasyonu atlar, döngünün bir sonraki adımına geçer.

**C5:** Go'da yaygın hata kontrolü kalıbı (if err != nil).

</details>

---

## 7. Ödev

**Görev:** "Basit Komut Yorumlayıcı"

1. String slice komutları al: `[]string{"GET", "POST", "DELETE", "PATCH", "FOO"}`.
2. Her komut için `switch` ile anlamlı mesaj yazdır.
3. 1–100 arası sayılarda 3'e bölünenleri sayan, diğerlerini `continue` ile atlayan döngü yaz.
4. Bir map'te (`url → statusCode`) `range` ile gez; 400+ kodları listele.

**Başarı kriteri:** Bilinmeyen komut default'a düşüyor, FizzBuzz veya filtre döngüsü doğru çalışıyorsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.13 — Fonksiyonlar, Çoklu Dönüş, İsimlendirilmiş Dönüş](01-13-fonksiyonlar-parametreler-coklu-donus-isimlendirilmis-donus.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
