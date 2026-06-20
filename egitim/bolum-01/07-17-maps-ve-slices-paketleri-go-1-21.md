# Ders 1.7.17 — `maps` ve `slices` Paketleri (Go 1.21+)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.7.16 — sort ve slices](07-16-sort-slices-paketi-ile-modern-siralama.md)

---

## 1. Bu Nedir?

Go 1.21 ile `maps` ve `slices` paketleri eklendi — map ve slice üzerinde **generic, standart yardımcı fonksiyonlar**.

Günlük hayattan örnek:

> **slices** = bıçak seti — dilimleri kes, kopyala, birleştir, ara.  
> **maps** = harita araçları — anahtarları listele, kopyala, birleştir.

```
slices.Contains(liste, "go")     → var mı?
maps.Keys(sozluk)              → tüm anahtarlar
maps.Clone(sozluk)             → derin kopya
slices.BinarySearch(sirali, 5)  → ikili arama
```

---

## 2. Neden Lazım?

| Senaryo | Paket / Fonksiyon |
|---------|------------------|
| Slice'da eleman var mı | `slices.Contains` |
| Map kopyalama | `maps.Clone` |
| İki map birleştirme | `maps.Copy` |
| Map anahtarları listesi | `maps.Keys` |
| Sıralı slice'da arama | `slices.BinarySearch` |
| Slice kopyalama | `slices.Clone` |

Elle yazdığın yardımcı fonksiyonların çoğu artık stdlib'de.

---

## 3. Nasıl Yapılır?

### slices.Contains, Index, Equal

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	etiketler := []string{"go", "fiber", "api"}

	fmt.Println(slices.Contains(etiketler, "fiber")) // true
	fmt.Println(slices.Index(etiketler, "rust"))   // -1
	fmt.Println(slices.Equal(etiketler, []string{"go", "fiber", "api"})) // true
}
```

### slices.Clone ve Append

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	orijinal := []int{1, 2, 3}
	kopya := slices.Clone(orijinal)
	kopya[0] = 99

	fmt.Println(orijinal) // [1 2 3] — değişmedi
	fmt.Println(kopya)    // [99 2 3]

	birlesik := slices.Concat([]int{1, 2}, []int{3, 4})
	fmt.Println(birlesik) // [1 2 3 4]
}
```

### slices.Delete ve Insert

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	s := []int{10, 20, 30, 40, 50}

	// Index 2'deki elemanı sil
	s = slices.Delete(s, 2, 3)
	fmt.Println(s) // [10 20 40 50]

	// Index 1'e ekle
	s = slices.Insert(s, 1, 15)
	fmt.Println(s) // [10 15 20 40 50]
}
```

### slices.BinarySearch

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	sirali := []int{1, 3, 5, 7, 9, 11}

	idx, bulundu := slices.BinarySearch(sirali, 7)
	fmt.Println(idx, bulundu) // 3 true

	idx, bulundu = slices.BinarySearch(sirali, 6)
	fmt.Println(idx, bulundu) // 3 false (eklenecek pozisyon)
}
```

### slices.Max, Min, Compare

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	sayilar := []int{42, 7, 19, 3}
	fmt.Println(slices.Max(sayilar)) // 42
	fmt.Println(slices.Min(sayilar)) // 3

	a := []int{1, 2, 3}
	b := []int{1, 2, 4}
	fmt.Println(slices.Compare(a, b)) // -1 (a < b)
}
```

### maps.Keys ve maps.Values

```go
package main

import (
	"fmt"
	"maps"
	"slices"
)

func main() {
	skorlar := map[string]int{
		"Serhan": 95,
		"Ali":    87,
		"Zeynep": 92,
	}

	anahtarlar := slices.Sorted(maps.Keys(skorlar))
	fmt.Println(anahtarlar) // alfabetik sıralı keys

	for _, ad := range anahtarlar {
		fmt.Printf("%s: %d\n", ad, skorlar[ad])
	}
}
```

### maps.Clone ve maps.Copy

```go
package main

import (
	"fmt"
	"maps"
)

func main() {
	orijinal := map[string]int{"a": 1, "b": 2}
	kopya := maps.Clone(orijinal)
	kopya["a"] = 99

	fmt.Println(orijinal["a"]) // 1 — değişmedi

	hedef := map[string]int{"b": 20, "c": 30}
	maps.Copy(hedef, orijinal)
	fmt.Println(hedef) // b:2 (üzerine yazıldı), c:30, a:1 eklendi
}
```

### maps.Equal ve maps.DeleteFunc

```go
package main

import (
	"fmt"
	"maps"
)

func main() {
	a := map[string]int{"x": 1, "y": 2}
	b := map[string]int{"x": 1, "y": 2}
	fmt.Println(maps.Equal(a, b)) // true

	m := map[string]int{"a": 1, "b": 2, "c": 3}
	maps.DeleteFunc(m, func(k string, v int) bool {
		return v%2 == 0 // çift değerleri sil
	})
	fmt.Println(m) // map[a:1 c:3]
}
```

### slices.Chunk — Go 1.23+

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	veri := []int{1, 2, 3, 4, 5, 6, 7}
	for chunk := range slices.Chunk(veri, 3) {
		fmt.Println(chunk) // [1 2 3], [4 5 6], [7]
	}
}
```

---

## 4. Dene

### Adım 1: Etiket arama

`alistirmalar/ders-1-7-17` klasöründe:

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	izinler := []string{"read", "write", "admin"}
	istenen := "write"

	if slices.Contains(izinler, istenen) {
		fmt.Println("İzin var")
	} else {
		fmt.Println("İzin yok")
	}
}
```

### Adım 2: Map clone ve merge

İki config map'ini `maps.Clone` + `maps.Copy` ile birleştir.

### Adım 3: BinarySearch

1000 elemanlı sıralı slice oluştur, `slices.BinarySearch` ile ara.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `BinarySearch` sıralanmamış slice'da | Önce `slices.Sort` |
| `maps.Clone` ile deep copy sanmak | Sadece map kopyası; value'lar referans ise paylaşılır |
| `slices.Delete` sonucunu atamamak | `s = slices.Delete(s, i, j)` — yeni slice döner |
| `maps.Keys` sırasına güvenmek | Map sırasız — `slices.Sorted` ile sırala |
| `Contains` ile `nil` slice | `false` döner, panic olmaz |

---

## 6. Mini Quiz

**S1:** `slices.Clone` ne yapar?

**S2:** `maps.Copy(dst, src)` src'deki anahtarlar dst'de varsa ne olur?

**S3:** `slices.BinarySearch` öncesi slice nasıl olmalı?

**S4:** `maps.Keys` dönen slice sıralı mı?

**S5:** `slices.Delete(s, 1, 2)` ne yapar?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Slice'ın sığ kopyasını oluşturur — elemanlar kopyalanır.

**C2:** Üzerine yazar (dst değeri değişir).

**C3:** Artan sıralı olmalı.

**C4:** Hayır — rastgele sıra; `slices.Sorted(maps.Keys(m))` ile sırala.

**C5:** Index 1'deki tek elemanı siler (half-open aralık [1,2)).

</details>

---

## 7. Ödev

**Görev:** İzin yönetim sistemi:

- `kullaniciIzinleri map[string][]string` — kullanıcı → izin listesi
- `izinVar(kullanici, izin string) bool` — `slices.Contains` ile
- `tumKullanicilar() []string` — `maps.Keys` + `slices.Sorted`
- `izinEkle(kullanici, izin string)` — yoksa `slices.Clone` + append
- İki kullanıcının izinlerini birleştir (`slices.Concat`)

**Başarı kriteri:** Clone sayesinde orijinal map değişmesin.

---

## Sonraki Ders

→ [Ders 1.7.18 — `embed` — dosyaları binary'ye gömme](07-18-embed-dosyalari-binary-ye-gomme.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
