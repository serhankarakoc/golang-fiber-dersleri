# Ders 1.2.8 — nil Ne Demek? Hangi Tipler nil Olabilir?

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** [Ders 1.2.7 — new ve make](02-07-new-ve-make-farki.md)

---

## 1. Bu Nedir?

**nil**, Go'da "değer yok" veya "henüz atanmamış" anlamına gelen **sıfır değer**dir. Sadece belirli tipler nil olabilir:

- pointer (`*T`)
- slice (`[]T`)
- map (`map[K]V`)
- channel (`chan T`)
- function (`func(...)`)
- interface (`any` / `interface{}`)

**nil olamaz:** int, string, bool, array, struct (içindeki pointer alanlar nil olabilir).

```go
var p *int = nil
var s []int = nil
var m map[string]int = nil
```

Günlük hayattan örnek:

> Boş kutu etiketi düşün.  
> **nil** = "Bu rafta kutu yok" veya "kutu var ama içi boş değil — kutu hiç yok".  
> **""** (boş string) = kutu var, içi boş.  
> **0** = sayaç sıfırda — nil değil, geçerli değer.

---

## 2. Neden Lazım?

- Hata kontrolü: `if err != nil`
- Opsiyonel değer: pointer nil = "değer yok"
- JSON `null` vs `[]` ayrımı
- Fiber/database: kayıt bulunamadı → nil pointer

nil ile zero value karışıklığı en sık Go hatalarından biridir.

---

## 3. Nasıl Yapılır?

### nil olan tipler

```go
package main

import "fmt"

func main() {
	var p *int
	var s []int
	var m map[string]int
	var ch chan int
	var f func()
	var i any

	fmt.Println(p == nil) // true
	fmt.Println(s == nil) // true
	fmt.Println(m == nil) // true
	fmt.Println(ch == nil)
	fmt.Println(f == nil)
	fmt.Println(i == nil)
}
```

### nil olmayan zero value

```go
package main

import "fmt"

func main() {
	var n int
	var b bool
	var str string
	var arr [3]int

	fmt.Println(n == 0)       // true — nil değil
	fmt.Println(b == false)
	fmt.Println(str == "")    // boş string ≠ nil
	fmt.Println(arr)          // [0 0 0]
}
```

### nil slice vs boş slice

```go
package main

import (
	"encoding/json"
	"fmt"
)

func main() {
	var nilSlice []int
	bosSlice := []int{}
	makeSlice := make([]int, 0)

	fmt.Println(nilSlice == nil)  // true
	fmt.Println(bosSlice == nil)  // false
	fmt.Println(makeSlice == nil) // false

	fmt.Println(len(nilSlice), len(bosSlice)) // 0, 0

	// JSON farkı
	j1, _ := json.Marshal(nilSlice)  // null
	j2, _ := json.Marshal(bosSlice)  // []
	fmt.Println(string(j1), string(j2))
}
```

### nil map — yazılamaz

```go
package main

import "fmt"

func main() {
	var m map[string]int
	fmt.Println(m == nil)

	// m["a"] = 1 // panic!

	m = make(map[string]int)
	m["a"] = 1 // OK
}
```

### nil pointer

```go
package main

import "fmt"

func main() {
	var u *Kullanici
	if u == nil {
		fmt.Println("Kullanıcı yok")
	}

	u = &Kullanici{Ad: "Ali"}
	fmt.Println(u.Ad)
}

type Kullanici struct {
	Ad string
}
```

### nil interface tuzağı

```go
package main

import "fmt"

func main() {
	var p *int = nil
	var i any = p

	fmt.Println(p == nil) // true
	fmt.Println(i == nil) // false! — interface (tip, değer) çifti tutar
	// i tipi *int, değeri nil — interface'in kendisi nil değil
}
```

### err != nil kalıbı

```go
package main

import (
	"errors"
	"fmt"
)

func bol(a, b float64) (float64, error) {
	if b == 0 {
		return 0, errors.New("sıfıra bölme")
	}
	return a / b, nil // başarı — nil error
}

func main() {
	_, err := bol(1, 0)
	if err != nil {
		fmt.Println("Hata:", err)
	}
}
```

---

## 4. Dene

### Adım 1: nil kontrol listesi

Her tip için `== nil` ve zero value karşılaştır.

### Adım 2: JSON null vs []

nil slice ve boş slice marshal farkını yazdır.

### Adım 3: Güvenli pointer kullanım

```go
func yazAd(u *Kullanici) {
	if u == nil {
		fmt.Println("nil kullanıcı")
		return
	}
	fmt.Println(u.Ad)
}
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| string nil sanmak | String nil olamaz; zero value `""`. |
| nil map'e yazmak | Panic — önce make. |
| nil slice'a append | **Çalışır** — Go allocate eder. |
| nil interface == nil | Tip bilgisi varsa false olabilir. |
| nil pointer dereference | Kullanmadan kontrol et. |

---

## 6. Mini Quiz

**S1:** Hangi tipler nil olabilir? (en az 4)

**S2:** nil slice ile boş slice `== nil` sonucu?

**S3:** nil map'e `m["k"]=v` yapılırsa?

**S4:** Başarılı Go fonksiyonu error olarak ne döndürür?

**S5:** `var s string; s == nil` geçerli mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** pointer, slice, map, channel, func, interface.

**C2:** nil slice true, boş slice false.

**C3:** Panic.

**C4:** `nil`

**C5:** Hayır — derleme hatası; string nil olamaz, `s == ""` kullan.

</details>

---

## 7. Ödev

**Görev:** "nil Dedektifi"

1. Tablo oluştur: int, string, pointer, slice, map, chan, func, interface — zero value ve nil olabilir mi?
2. nil vs `[]int{}` JSON çıktısını göster.
3. nil map ve make map yazma davranışını kodla.
4. `*Kullanici` nil iken güvenli `GetAd(u *Kullanici) string` yaz.

**Başarı kriteri:** Tablo eksiksiz, JSON farkı gösterilmiş, nil guard fonksiyonu varsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.3.1 — Metodlar: Value vs Pointer Receiver](03-01-metodlar-value-receiver-vs-pointer-receiver-ne-zaman-hangisi.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
