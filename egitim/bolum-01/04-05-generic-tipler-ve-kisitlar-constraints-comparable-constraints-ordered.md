# Ders 1.4.5 — Generic Tipler ve Kısıtlar (Constraints): `comparable`, `constraints.Ordered`

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.4.4 — Generic fonksiyonlar](04-04-generic-fonksiyonlar-func-mapt-any.md)

---

## 1. Bu Nedir?

Generic fonksiyonlarda tip parametresi **herhangi bir tip** olamaz — bazen belirli özellikler gerekir. Buna **constraint (kısıt)** denir.

```go
// T herhangi bir tip olabilir
func Print[T any](v T) { ... }

// T karşılaştırılabilir olmalı
func Index[T comparable](slice []T, hedef T) int { ... }

// T sıralanabilir olmalı
func Min[T constraints.Ordered](a, b T) T { ... }
```

Yerleşik kısıtlar:

| Constraint | Anlam |
|------------|-------|
| `any` | Her tip (eski `interface{}`) |
| `comparable` | `==` ve `!=` kullanılabilir |
| `constraints.Ordered` | `<`, `>`, `<=`, `>=` kullanılabilir (x/exp/constraints) |

Günlük hayattan örnek:

> **Constraint** = iş ilanı şartları.  
> "Herkes başvurabilir" = `any`.  
> "Kimlik numarası karşılaştırılabilir olmalı" = `comparable`.  
> "Sayısal puan sıralanabilir olmalı" = `Ordered`.

```
[T any]           →  kısıt yok
[T comparable]    →  == kullanılabilir
[T Ordered]       →  < > kullanılabilir
```

---

## 2. Neden Lazım?

Constraint olmadan derleyici izin vermez:

```go
// DERLEME HATASI — T üzerinde == tanımlı değil
func Contains[T any](slice []T, hedef T) bool {
	return slice[0] == hedef // invalid operation
}
```

Doğrusu:

```go
func Contains[T comparable](slice []T, hedef T) bool { ... }
```

Kullanım alanları:

- Map key tipi → `comparable` şart
- Sıralama, min/max → `Ordered`
- Custom constraint → kendi arayüzünü tanımla

---

## 3. Nasıl Yapılır?

### any — en geniş kısıt

```go
func Reverse[T any](s []T) {
	for i, j := 0, len(s)-1; i < j; i, j = i+1, j-1 {
		s[i], s[j] = s[j], s[i]
	}
}
```

`==` gerekmez — sadece atama yeterli.

### comparable — eşitlik karşılaştırması

```go
package main

import "fmt"

func Index[T comparable](slice []T, hedef T) int {
	for i, v := range slice {
		if v == hedef {
			return i
		}
	}
	return -1
}

func Unique[T comparable](slice []T) []T {
	goruldu := make(map[T]struct{})
	var sonuc []T
	for _, v := range slice {
		if _, ok := goruldu[v]; !ok {
			goruldu[v] = struct{}{}
			sonuc = append(sonuc, v)
		}
	}
	return sonuc
}

func main() {
	fmt.Println(Index([]string{"a", "b", "c"}, "b")) // 1
	fmt.Println(Unique([]int{1, 2, 2, 3, 1, 4}))   // [1 2 3 4]
}
```

**comparable olmayan tipler:** slice, map, function — bunları map key veya `==` ile kullanamazsın.

### constraints.Ordered — sıralama

```go
package main

import (
	"fmt"

	"golang.org/x/exp/constraints"
)

func Min[T constraints.Ordered](a, b T) T {
	if a < b {
		return a
	}
	return b
}

func Max[T constraints.Ordered](a, b T) T {
	if a > b {
		return a
	}
	return b
}

func main() {
	fmt.Println(Min(3, 7))           // 3
	fmt.Println(Min(3.14, 2.71))      // 2.71
	fmt.Println(Min("apple", "banana")) // apple
}
```

Go 1.21+ `cmp` paketi de benzer iş görür:

```go
import "cmp"

func Min[T cmp.Ordered](a, b T) T {
	if cmp.Less(a, b) {
		return a
	}
	return b
}
```

### Custom constraint — arayüz ile

```go
type Stringer interface {
	String() string
}

func PrintAll[T Stringer](items []T) {
	for _, item := range items {
		fmt.Println(item.String())
	}
}
```

### Constraint birleştirme

```go
type Numeric interface {
	int | int8 | int16 | int32 | int64 |
		float32 | float64
}

func Sum[T Numeric](nums []T) T {
	var toplam T
	for _, n := range nums {
		toplam += n
	}
	return toplam
}
```

Union (`|`) ile izin verilen tipleri listelersin.

### Generic tip tanımı

```go
type Set[T comparable] struct {
	elemanlar map[T]struct{}
}

func NewSet[T comparable]() *Set[T] {
	return &Set[T]{elemanlar: make(map[T]struct{})}
}

func (s *Set[T]) Add(v T) {
	s.elemanlar[v] = struct{}{}
}

func (s *Set[T]) Has(v T) bool {
	_, ok := s.elemanlar[v]
	return ok
}
```

---

## 4. Dene

### Adım 1: Index ve Unique

`alistirmalar/ders-1-4-5` klasöründe `Index` ve `Unique` fonksiyonlarını test et.

### Adım 2: Min/Max

```go
fmt.Println(Min("z", "a"))
fmt.Println(Max(100, 200))
```

### Adım 3: Set

```go
s := NewSet[string]()
s.Add("Go")
s.Add("Fiber")
s.Add("Go")
fmt.Println(s.Has("Go"))    // true
fmt.Println(s.Has("Rust")) // false
```

### Adım 4: comparable olmayan tip

```go
// func Bad[T comparable](s []T) {}
// Bad[[]int]([][]int{{1}}) // DERLEME HATASI — slice comparable değil
```

Hatayı gözlemle.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `any` ile `==` kullanmak | `comparable` constraint gerekir |
| Slice/map'i map key yapmak | comparable değiller |
| `Ordered` ile struct kullanmak | Struct Ordered değil — custom Less yaz |
| `constraints.Ordered` import unutmak | `golang.org/x/exp/constraints` veya `cmp` |
| Aşırı union constraint | Çok geniş union okunurluğu düşürür |

---

## 6. Mini Quiz

**S1:** `comparable` constraint ne garanti eder?

**S2:** Hangi tipler `comparable` **değildir**?

**S3:** `constraints.Ordered` hangi operatörleri destekler?

**S4:** `type Set[T comparable]` neden `comparable` kullanır?

**S5:** Custom constraint nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Tip `==` ve `!=` operatörleriyle karşılaştırılabilir.

**C2:** Slice, map, function tipi ve bunları içeren struct'lar.

**C3:** `<`, `<=`, `>`, `>=` — sayılar, string gibi sıralanabilir tipler.

**C4:** Map key olarak kullanılan T'nin comparable olması zorunlu.

**C5:** Arayüz veya union constraint: `type Numeric interface { int | float64 }`.

</details>

---

## 7. Ödev

**Görev:** Generic `SortedInsert[T constraints.Ordered](slice []T, v T) []T` yaz:

- `v` değerini slice'a sıralı (küçükten büyüğe) ekle
- `int`, `string`, `float64` ile test et
- `Set[T comparable]` ile birlikte kullan: Set'teki elemanları sıralı slice'a dönüştür

**Başarı kriteri:** `[3,1,4]` + `2` → `[1,2,3,4]`; duplicate ekleme davranışını yorum satırında açıkla.

---

## Sonraki Ders

→ [Ders 1.4.6 — `any` tipi ve modern Go sözdizimi](04-06-any-tipi-ve-modern-go-sozdizimi.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
