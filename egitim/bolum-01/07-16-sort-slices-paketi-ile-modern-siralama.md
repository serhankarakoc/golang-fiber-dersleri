# Ders 1.7.16 — `sort` ve `slices` — Modern Sıralama

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.7.15 — regexp](07-15-regexp-duzenli-ifadeler.md)

---

## 1. Bu Nedir?

Go'da sıralama iki katmanda:

- **`sort`** — klasik paket (Go 1.0+); `sort.Interface` ve `sort.Slice`
- **`slices`** — Go 1.21+ generic sıralama; daha temiz API

Günlük hayattan örnek:

> Sıralama = kitapları raflara dizmek — alfabetik, fiyata göre veya tarihe göre.  
> `slices.Sort` = "şu listeyi küçükten büyüğe diz" deyince otomatik halleder.

```
[]int{3,1,4}  →  slices.Sort  →  []int{1,3,4}
Kullanıcılar  →  slices.SortFunc (yaşa göre)  →  sıralı liste
```

---

## 2. Neden Lazım?

| Senaryo | Fonksiyon |
|---------|-----------|
| Sayı listesi sıralama | `slices.Sort` |
| Özel kriter (struct alanı) | `slices.SortFunc` |
| Sıralı mı kontrol | `slices.IsSorted` |
| İkili arama öncesi | `slices.Sort` + `slices.BinarySearch` |
| Eski kod / Interface | `sort.Slice` |

API yanıtlarında kullanıcıları, ürünleri fiyata göre sıralamak yaygındır.

---

## 3. Nasıl Yapılır?

### slices.Sort — generic sıralama

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	sayilar := []int{42, 7, 19, 3, 1}
	slices.Sort(sayilar)
	fmt.Println(sayilar) // [1 3 7 19 42]

	isimler := []string{"Zeynep", "Ali", "Berat"}
	slices.Sort(isimler)
	fmt.Println(isimler) // [Ali Berat Zeynep]
}
```

### slices.SortFunc — özel karşılaştırma

```go
package main

import (
	"cmp"
	"fmt"
	"slices"
)

type Urun struct {
	Ad    string
	Fiyat int
}

func main() {
	urunler := []Urun{
		{"Kitap", 50},
		{"Kalem", 10},
		{"Defter", 30},
	}

	// Fiyata göre artan
	slices.SortFunc(urunler, func(a, b Urun) int {
		return cmp.Compare(a.Fiyat, b.Fiyat)
	})

	for _, u := range urunler {
		fmt.Printf("%s: %d TL\n", u.Ad, u.Fiyat)
	}
}
```

### slices.IsSorted — kontrol

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	sirali := []int{1, 2, 3, 4}
	karisik := []int{3, 1, 2}

	fmt.Println(slices.IsSorted(sirali))  // true
	fmt.Println(slices.IsSorted(karisik)) // false
}
```

### slices.Reverse — ters çevir

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	s := []int{1, 2, 3, 4, 5}
	slices.Reverse(s)
	fmt.Println(s) // [5 4 3 2 1]
}
```

### sort.Slice — eski stil (hâlâ yaygın)

```go
package main

import (
	"fmt"
	"sort"
)

type Kullanici struct {
	Ad  string
	Yas int
}

func main() {
	kullanicilar := []Kullanici{
		{"Serhan", 30},
		{"Ali", 25},
		{"Zeynep", 35},
	}

	sort.Slice(kullanicilar, func(i, j int) bool {
		return kullanicilar[i].Yas < kullanicilar[j].Yas
	})

	for _, k := range kullanicilar {
		fmt.Printf("%s (%d)\n", k.Ad, k.Yas)
	}
}
```

### sort.SliceStable — eşit elemanların sırasını korur

```go
package main

import (
	"fmt"
	"sort"
)

func main() {
	tip := []struct {
		Ad   string
		Puan int
	}{
		{"Ali", 90},
		{"Veli", 80},
		{"Ayşe", 90},
	}

	sort.SliceStable(tip, func(i, j int) bool {
		return tip[i].Puan > tip[j].Puan
	})
	// Aynı puanda orijinal sıra korunur
	fmt.Println(tip)
}
```

### slices.Compact — tekrarları temizle (sıralı slice)

```go
package main

import (
	"fmt"
	"slices"
)

func main() {
	s := []int{1, 1, 2, 2, 2, 3}
	s = slices.Compact(s)
	fmt.Println(s) // [1 2 3]
}
```

---

## 4. Dene

### Adım 1: Ürün sıralama

`alistirmalar/ders-1-7-16` klasöründe:

```go
package main

import (
	"cmp"
	"fmt"
	"slices"
)

type Urun struct {
	Ad    string
	Fiyat float64
}

func main() {
	urunler := []Urun{
		{"Laptop", 25000},
		{"Mouse", 350},
		{"Klavye", 1200},
	}

	slices.SortFunc(urunler, func(a, b Urun) int {
		return cmp.Compare(a.Fiyat, b.Fiyat)
	})

	for _, u := range urunler {
		fmt.Printf("%-10s %8.0f TL\n", u.Ad, u.Fiyat)
	}
}
```

### Adım 2: IsSorted kontrolü

Sıralamadan önce/sonra `slices.IsSorted` ile doğrula.

### Adım 3: Stable vs unstable

Aynı puana sahip 3 öğe ile `sort.Slice` ve `sort.SliceStable` farkını gözlemle.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Sıralanmamış slice'da `Compact` | Önce `Sort`, sonra `Compact` |
| `SortFunc` karşılaştırmada tutarsızlık | `cmp.Compare` kullan; antisimetrik olmalı |
| Orijinal slice'ı korumak istemek | `slices.Clone` sonra sırala |
| `sort.Sort` ile struct sıralama | `sort.Interface` implement et veya `SortFunc` |
| String sıralamada Türkçe locale | Varsayılan Unicode sıralama — özel locale için `x/text/collate` |

---

## 6. Mini Quiz

**S1:** `slices.Sort` hangi Go sürümünde eklendi?

**S2:** `slices.SortFunc` karşılaştırma fonksiyonu ne döndürmeli?

**S3:** `sort.SliceStable` ne zaman `sort.Slice` yerine?

**S4:** `slices.Compact` öncesi slice nasıl olmalı?

**S5:** `cmp.Compare(3, 7)` ne döndürür?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Go 1.21.

**C2:** Negatif (a<b), sıfır (a==b), pozitif (a>b) int.

**C3:** Eşit elemanların göreli sırasını korumak gerektiğinde.

**C4:** Sıralı olmalı — komşu eşit elemanları birleştirir.

**C5:** Negatif sayı (-1) — 3 < 7.

</details>

---

## 7. Ödev

**Görev:** Liderlik tablosu sıralayıcı:

- `Oyuncu` struct: Ad, Puan, Seviye
- Önce Puana göre azalan, eşitlikte Seviyeye göre azalan sırala
- `slices.SortFunc` + `cmp.Or` veya iç içe `cmp.Compare` kullan
- İlk 3'ü yazdır

**Başarı kriteri:** Aynı puanda yüksek seviye önce gelsin.

---

## Sonraki Ders

→ [Ders 1.7.17 — `maps` ve `slices` paketleri (Go 1.21+)](07-17-maps-ve-slices-paketleri-go-1-21.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
