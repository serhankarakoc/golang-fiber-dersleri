# Ders 1.4.4 — Generic Fonksiyonlar: `func Map[T any](...)`

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.4.3 — `errors.AsType`](04-03-errors-astype-tip-guvenli-hata-ayiklama.md)

---

## 1. Bu Nedir?

**Generic fonksiyon**, tip parametresi alan fonksiyondur. Aynı mantığı farklı tipler için tekrar yazmadan kullanırsın.

```go
func Map[T any, U any](slice []T, fn func(T) U) []U {
	sonuc := make([]U, len(slice))
	for i, v := range slice {
		sonuc[i] = fn(v)
	}
	return sonuc
}
```

Go 1.18+ ile geldi; Go 1.26 ile birlikte özyinelemeli constraint'ler de desteklenir (Ders 1.4.2).

Günlük hayattan örnek:

> **Generic fonksiyon** = ayarlanabilir kalıp.  
> Kurabiye kalıbı aynı; hamur (tip) değişir — çikolatalı, yulaflı.  
> `Map` kalıbı aynı; `int`, `string`, struct fark etmez.

```
func Map[T any](...)  →  T tip parametresi
[]int → []string      →  Map sayesinde tek fonksiyon
```

---

## 2. Neden Lazım?

Generic olmadan her tip için ayrı fonksiyon:

```go
func IntToString(nums []int) []string { ... }
func FloatToString(nums []float64) []string { ... }
// 10 tip = 10 fonksiyon — kod tekrarı
```

Generic ile:

```go
strings := Map([]int{1, 2, 3}, strconv.Itoa)
```

Kullanım alanları:

- Collection utility (`Map`, `Filter`, `Reduce`)
- Generic container (`Stack[T]`, `Queue[T]`)
- Repository pattern (`Find[T any](id int) T`)
- Fiber middleware'de tip güvenli helper'lar

---

## 3. Nasıl Yapılır?

### Temel generic fonksiyon

```go
package main

import "fmt"

func Swap[T any](a, b T) (T, T) {
	return b, a
}

func main() {
	x, y := Swap(1, 2)
	fmt.Println(x, y) // 2 1

	s, t := Swap("a", "b")
	fmt.Println(s, t) // b a
}
```

### Map — tam implementasyon

```go
func Map[T any, U any](slice []T, fn func(T) U) []U {
	sonuc := make([]U, len(slice))
	for i, v := range slice {
		sonuc[i] = fn(v)
	}
	return sonuc
}

func main() {
	nums := []int{1, 2, 3, 4, 5}

	kareler := Map(nums, func(n int) int {
		return n * n
	})
	fmt.Println(kareler) // [1 4 9 16 25]

	metinler := Map(nums, func(n int) string {
		return fmt.Sprintf("sayi-%d", n)
	})
	fmt.Println(metinler) // [sayi-1 sayi-2 ...]
}
```

### Filter

```go
func Filter[T any](slice []T, fn func(T) bool) []T {
	var sonuc []T
	for _, v := range slice {
		if fn(v) {
			sonuc = append(sonuc, v)
		}
	}
	return sonuc
}

func main() {
	nums := []int{1, 2, 3, 4, 5, 6}
	ciftler := Filter(nums, func(n int) bool {
		return n%2 == 0
	})
	fmt.Println(ciftler) // [2 4 6]
}
```

### Contains — comparable constraint

```go
func Contains[T comparable](slice []T, hedef T) bool {
	for _, v := range slice {
		if v == hedef {
			return true
		}
	}
	return false
}
```

`comparable` — `==` ve `!=` ile karşılaştırılabilen tipler (Ders 1.4.5'te detay).

### Generic struct + metod

```go
type Stack[T any] struct {
	elemanlar []T
}

func (s *Stack[T]) Push(v T) {
	s.elemanlar = append(s.elemanlar, v)
}

func (s *Stack[T]) Pop() (T, bool) {
	if len(s.elemanlar) == 0 {
		var zero T
		return zero, false
	}
	son := s.elemanlar[len(s.elemanlar)-1]
	s.elemanlar = s.elemanlar[:len(s.elemanlar)-1]
	return son, true
}
```

### Tip çıkarımı (type inference)

```go
// Tip parametresi açık
Map[int, string](nums, strconv.Itoa)

// Tip çıkarımı — Go çoğu zaman otomatik bilir
Map(nums, strconv.Itoa)
```

Parametrelerden tip çıkarılamazsa açık yazman gerekir.

---

## 4. Dene

### Adım 1: Map ile kare

`alistirmalar/ders-1-4-4` klasöründe `Map` fonksiyonunu yaz ve `[1,2,3,4,5]` için karelerini al.

### Adım 2: string → uzunluk

```go
kelimeler := []string{"Go", "Fiber", "API"}
uzunluklar := Map(kelimeler, func(s string) int {
	return len(s)
})
fmt.Println(uzunluklar) // [2 5 3]
```

### Adım 3: Stack

`Stack[string]` oluştur; Push/Pop ile LIFO davranışını test et.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Her şeyi generic yapmak | Basit concrete kod daha okunaklı olabilir |
| `any` constraint ile `==` kullanmak | `comparable` constraint gerekir |
| Tip çıkarımı başarısız | Derleyici uyarır — type parameter'ı açık yaz |
| Generic fonksiyonda çok fazla type param | Okunabilirlik düşer; sade tut |
| `interface{}` ile generic karıştırmak | Modern kodda generic tercih et |

---

## 6. Mini Quiz

**S1:** `func Map[T any, U any](...)` ifadesindeki `T` ve `U` nedir?

**S2:** Go tip parametresini ne zaman otomatik çıkarır?

**S3:** `Contains` fonksiyonu neden `comparable` constraint kullanır?

**S4:** Generic olmadan `Map` yazmak neden kötü?

**S5:** `Stack[T any]` nedir — fonksiyon mu tip mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Type parameter (tip parametresi) — T girdi tipi, U çıktı tipi.

**C2:** Fonksiyon argümanlarından tip çıkarılabildiğinde — açık belirtmeye gerek kalmaz.

**C3:** `==` operatörü sadece comparable tiplerde çalışır; constraint bunu garanti eder.

**C4:** Her tip çifti için ayrı fonksiyon — kod tekrarı ve bakım yükü.

**C5:** Generic struct (tip) — T parametreli Stack tipi.

</details>

---

## 7. Ödev

**Görev:** Üç generic fonksiyon yaz:

| Fonksiyon | İmza | Görev |
|-----------|------|-------|
| `Map` | `[T, U any]` | Dönüştür |
| `Filter` | `[T any]` | Süz |
| `Reduce` | `[T, U any]` | Biriktir (fold) |

Test:

```go
nums := []int{1, 2, 3, 4, 5}
toplam := Reduce(Filter(nums, func(n int) bool { return n%2 == 1 }),
	0, func(acc, n int) int { return acc + n })
// toplam = 9 (1+3+5)
```

**Başarı kriteri:** Derleme hatası olmadan çalışsın; tip çıkarımı kullan.

---

## Sonraki Ders

→ [Ders 1.4.5 — Generic tipler ve kısıtlar: `comparable`, `constraints.Ordered`](04-05-generic-tipler-ve-kisitlar-constraints-comparable-constraints-ordered.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
