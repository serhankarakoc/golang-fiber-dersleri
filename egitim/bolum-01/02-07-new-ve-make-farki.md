# Ders 1.2.7 — new() ve make() Farkı

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** [Ders 1.2.6 — Pointer ve &](02-06-pointer-ve-adres-operatoru-basit-anlatim.md)

---

## 1. Bu Nedir?

Go'da bellek ayırmanın iki built-in yolu:

| | `new(T)` | `make(T, args...)` |
|---|----------|---------------------|
| Döndürür | `*T` (pointer) | `T` (değer — slice, map, channel) |
| Kullanım | Herhangi bir tip | **Sadece** slice, map, channel |
| Başlangıç | Zero value | Kullanıma hazır (len/cap veya size) |

```go
p := new(int)        // *int, değer 0
s := make([]int, 5)    // len=5 slice, kullanıma hazır
m := make(map[string]int) // boş ama yazılabilir map
```

Günlük hayattan örnek:

> **`new`** = Boş kutu sipariş et, adres kağıdını al (içi boş/zero).  
> **`make`** = Hazır dolap sipariş et (raf sayısı belli) — **hemen eşya koyabilirsin**.

---

## 2. Neden Lazım?

- `var m map[string]int` → nil, **yazılamaz**
- `make(map[string]int)` → kullanıma hazır
- `make([]int, 0, 100)` → performans: önceden kapasite
- `new` nadiren; çoğu zaman `&T{}` veya literal tercih edilir

Go 1.26'da `new(expr)` ifade desteği eklendi (Modül 1.4'te detay) — bu derste klasik `new(T)` odak.

---

## 3. Nasıl Yapılır?

### new — pointer + zero value

```go
package main

import "fmt"

func main() {
	p := new(int)
	fmt.Println(p, *p) // 0xc... 0

	*p = 42
	fmt.Println(*p)

	// Eşdeğer alternatifler
	q := &int{} // int{} geçersiz — int struct değil
	// Pratikte: x := 0; q := &x  veya  q := new(int)
	_ = q
}
```

### make — slice

```go
package main

import "fmt"

func main() {
	// len=5, cap=5, elemanlar 0
	s1 := make([]int, 5)
	fmt.Println(s1, len(s1), cap(s1))

	// len=0, cap=10 — append için hazır buffer
	s2 := make([]int, 0, 10)
	s2 = append(s2, 1, 2, 3)
	fmt.Println(s2, len(s2), cap(s2))
}
```

### make — map

```go
package main

import "fmt"

func main() {
	m := make(map[string]int)
	m["Go"] = 2009
	fmt.Println(m)

	// Kapasite ipucu (Go 1.21+ hint)
	buyuk := make(map[string]int, 100)
	buyuk["a"] = 1
}
```

### make — channel

```go
package main

import "fmt"

func main() {
	ch := make(chan int, 2) // buffered, kapasite 2
	ch <- 1
	ch <- 2
	fmt.Println(<-ch, <-ch)
}
```

### new vs make — map karşılaştırma

```go
package main

import "fmt"

func main() {
	var m1 map[string]int // nil — yazma panic
	m2 := make(map[string]int)
	m3 := map[string]int{} // boş literal — yazılabilir

	fmt.Println(m1 == nil, m2 == nil, len(m3))
	m2["x"] = 1
	m3["y"] = 2
}
```

### new struct pointer

```go
package main

import "fmt"

type User struct {
	Name string
}

func main() {
	u1 := new(User)           // *User, zero value
	u2 := &User{Name: "Ali"}  // tercih edilen — alan set edilebilir

	u1.Name = "Ayşe"
	fmt.Printf("%+v\n", u1)
	fmt.Printf("%+v\n", u2)
}
```

---

## 4. Dene

### Adım 1: nil map vs make

```go
var m map[string]int
// m["a"] = 1 // panic
m = make(map[string]int)
m["a"] = 1 // OK
```

### Adım 2: slice kapasite

```go
s := make([]int, 0, 5)
for i := 0; i < 5; i++ {
	s = append(s, i)
}
fmt.Println(len(s), cap(s)) // cap muhtemelen 5 — realloc yok
```

### Adım 3: new ile struct

`new(Kullanici)` vs `&Kullanici{}` — ikisi de *User; ikincisi daha okunabilir.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `make` ile int/string | Derleme hatası — make sadece slice/map/chan. |
| `new` ile slice | `new([]int)` pointer to slice — neredeyse hiç kullanılmaz; `make` kullan. |
| nil map'e yazmak | `make` veya literal `{}` ile oluştur. |
| `make([]int, 5)` vs `make([]int, 0, 5)` | İlki 5 sıfır eleman; ikincisi boş len ama 5 cap. |
| Her yerde new | Struct için `&T{}` genelde daha net. |

---

## 6. Mini Quiz

**S1:** `make` hangi tipler için geçerlidir?

**S2:** `new(int)` ne döndürür?

**S3:** `var s []int` ile `make([]int, 0)` farkı?

**S4:** nil map'e yazınca ne olur?

**S5:** `make([]int, 3, 10)` len ve cap nedir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** slice, map, channel.

**C2:** `*int` — zero value 0 olan int pointer.

**C3:** İkisi de len 0; make ile cap belirlenebilir; nil slice'a append OK.

**C4:** Panic (assignment to entry in nil map).

**C5:** len=3, cap=10.

</details>

---

## 7. Ödev

**Görev:** "Bellek Ayırma Laboratuvarı"

1. nil map, `make` map, `{}` map — üçünü karşılaştır (nil mi, yazılabilir mi).
2. `make([]string, 0, 20)` ile 20 string append et; realloc sayısını gözlemle.
3. `new(User)` ve `&User{}` ile iki pointer oluştur; farkı not al.
4. `make(chan int, 3)` buffered channel ile 3 değer gönder/al.

**Başarı kriteri:** Dört örnek çalışıyor, new/make tablosu kendi cümlelerinle özetlenmişse ödev tamam.

---

## Sonraki Ders

→ [Ders 1.2.8 — nil Ne Demek?](02-08-nil-ne-demek-hangi-tipler-nil-olabilir.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
