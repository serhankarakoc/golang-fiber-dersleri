# Ders 1.1.15 — Anonim Fonksiyonlar ve Closure

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** [Ders 1.1.14 — Variadic](01-14-degisken-sayida-arguman-variadic.md)

---

## 1. Bu Nedir?

**Anonim fonksiyon**, ismi olmayan, tanımlandığı yerde kullanılan fonksiyondur. Değişkene atanıp sonra çağrılabilir.

**Closure**, anonim fonksiyonun **dış scope'taki değişkenlere erişmesi** ve onları "hatırlaması"dır.

```go
func main() {
    sayac := 0
    arttir := func() {
        sayac++ // dış sayac'a erişir — closure
    }
    arttir()
    arttir()
    fmt.Println(sayac) // 2
}
```

Günlük hayattan örnek:

> **Anonim fonksiyon** = not kağıdına yazılmış tek kullanımlık tarif (isim yok).  
> **Closure** = o tarifin **buzdolabındaki malzemeyi hatırlaması** — fonksiyon bittiğinde bile `sayac` hafızada kalır.

---

## 2. Neden Lazım?

- Kısa, tek kullanımlık callback'ler
- Middleware pattern (Fiber'da handler sarmalama)
- Goroutine başlatırken parametre yakalama
- `sort.Slice`, `http.HandlerFunc` benzeri API'ler

Fiber örneği (ileride göreceksin):

```go
app.Get("/", func(c fiber.Ctx) error {
    return c.SendString("Merhaba")
})
```

---

## 3. Nasıl Yapılır?

### Anonim fonksiyon — hemen çalıştır (IIFE)

```go
package main

import "fmt"

func main() {
	sonuc := func(a, b int) int {
		return a + b
	}(3, 4)

	fmt.Println(sonuc) // 7
}
```

### Değişkene atama

```go
package main

import "fmt"

func main() {
	kare := func(n int) int {
		return n * n
	}
	fmt.Println(kare(5))  // 25
	fmt.Println(kare(10)) // 100
}
```

### Closure — dış değişkeni yakalama

```go
package main

import "fmt"

func sayacOlustur() func() int {
	sayac := 0
	return func() int {
		sayac++
		return sayac
	}
}

func main() {
	say := sayacOlustur()
	fmt.Println(say()) // 1
	fmt.Println(say()) // 2
	fmt.Println(say()) // 3
}
```

### Closure ile yapılandırılmış davranış

```go
package main

import "fmt"

func carpani(carpan int) func(int) int {
	return func(x int) int {
		return x * carpan
	}
}

func main() {
	ikiKat := carpani(2)
	ucKat := carpani(3)

	fmt.Println(ikiKat(10)) // 20
	fmt.Println(ucKat(10))  // 30
}
```

### Döngü + closure tuzağı (önemli!)

```go
package main

import (
	"fmt"
	"time"
)

func main() {
	// YANLIŞ — tüm goroutine'ler aynı i'yi görür
	for i := 0; i < 3; i++ {
		go func() {
			fmt.Println(i) // muhtemelen 3, 3, 3
		}()
	}
	time.Sleep(time.Millisecond * 100)
}
```

Doğrusu — parametre olarak yakala:

```go
for i := 0; i < 3; i++ {
	go func(n int) {
		fmt.Println(n) // 0, 1, 2 (sıra karışabilir)
	}(i)
}
```

### sort.Slice ile anonim fonksiyon

```go
package main

import (
	"fmt"
	"sort"
)

func main() {
	kisiler := []struct {
		Ad  string
		Yas int
	}{
		{"Ali", 30},
		{"Ayşe", 25},
		{"Mehmet", 35},
	}

	sort.Slice(kisiler, func(i, j int) bool {
		return kisiler[i].Yas < kisiler[j].Yas
	})

	fmt.Printf("%+v\n", kisiler)
}
```

---

## 4. Dene

### Adım 1: Sayaç fabrikası

```go
s1 := sayacOlustur()
s2 := sayacOlustur()
fmt.Println(s1(), s1()) // 1, 2
fmt.Println(s2())       // 1 — bağımsız closure
```

### Adım 2: Filtre fonksiyonu

```go
func buyuktenFiltrele(esik int) func(int) bool {
	return func(n int) bool {
		return n > esik
	}
}
```

### Adım 3: Loop closure hatasını reproduce et

Yukarıdaki yanlış döngüyü çalıştır; sonra düzelt.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Döngüde closure'a doğrudan `i` vermek | Goroutine çalışınca döngü bitmiş olur; parametre ile yakala. |
| Closure'ın her zaman kopya aldığını sanmak | Değişken referansı yakalanır — `sayac++` dış değişkeni değiştirir. |
| Anonim fonksiyonu export etmeye çalışmak | Paket dışına sadece named fonksiyon/struct export edilir. |
| Closure ile memory leak (ileri) | Büyük struct yakalanırsa GC tutar — gerekirse kopyala. |
| IIFE parantezlerini unutmak | `func() { }()` — sonundaki `()` çağrıdır. |

---

## 6. Mini Quiz

**S1:** Closure nedir?

**S2:** `sayacOlustur()` iki kez çağrılırsa sayaçlar paylaşılır mı?

**S3:** Anonim fonksiyon isim alabilir mi?

**S4:** Döngüde `go func() { fmt.Println(i) }()` neden tehlikeli?

**S5:** Fiber handler'ı anonim fonksiyon örneği midir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Dış scope değişkenlerine erişen ve onları yaşatan fonksiyon.

**C2:** Hayır — her çağrı kendi `sayac` değişkenini oluşturur.

**C3:** Hayır (Go'da nested named function yok); değişkene atanır.

**C4:** Goroutine çalıştığında `i` genelde döngü son değerindedir.

**C5:** Evet — `func(c fiber.Ctx) error { ... }` anonim fonksiyondur.

</details>

---

## 7. Ödev

**Görev:** "Closure Araç Seti"

1. `oncekiDeger() func(int) int` — her çağrıda bir önceki girdiyi hatırlasın.
2. `esikFiltresi(esik int) func([]int) []int` — eşiği geçenleri döndürsün.
3. İki bağımsız sayaç oluştur; birbirini etkilemediğini göster.
4. Döngü+goroutine closure hatasını yaz, düzelt, yorumla.

**Başarı kriteri:** Üç closure örneği çalışıyor, loop tuzağı dokümante edilmişse ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.16 — defer](01-16-defer-fonksiyon-bitince-calistir-dosya-kapatma-vb.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
