# Ders 1.2.2 — Slice: Dinamik Liste, append, copy, Dilimleme

🟢 **Seviye:** Başlangıç  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.2.1 — Diziler (array)](02-01-diziler-array-sabit-boyut.md)

---

## 1. Bu Nedir?

**Slice**, dinamik boyutlu, aynı tipten eleman listesidir. Go'da en çok kullanılan koleksiyon tipidir.

```go
var s []int           // nil slice
s = []int{1, 2, 3}    // literal
s = make([]int, 5)    // len=5, cap=5
```

Slice üçlü yapıdır: **pointer** (alttaki array), **len** (uzunluk), **cap** (kapasite).

Günlük hayattan örnek:

> **Array** = sabit 24 koltuklu otobüs.  
> **Slice** = "şu an 10 yolcu var, gerekirse 20'ye genişler" midibüs — koltuk eklenebilir (`append`).

---

## 2. Neden Lazım?

- Kullanıcı listesi, ürün listesi, HTTP header'ları — boyut önceden bilinmez
- JSON array → `[]T` slice
- Fiber'da query param listesi, middleware chain — slice

`append` ile büyütme, dilimleme ile alt liste alma Go'nun günlük işidir.

---

## 3. Nasıl Yapılır?

### Oluşturma

```go
package main

import "fmt"

func main() {
	var s1 []int              // nil
	s2 := []int{1, 2, 3}      // literal
	s3 := make([]int, 5)      // len=5, elemanlar 0
	s4 := make([]int, 3, 10)  // len=3, cap=10

	fmt.Println(s1 == nil) // true
	fmt.Println(len(s2), cap(s2)) // 3, 3
	fmt.Println(s3, s4)
}
```

### append — eleman ekleme

```go
package main

import "fmt"

func main() {
	s := []int{1, 2}
	fmt.Printf("len=%d cap=%d %v\n", len(s), cap(s), s)

	s = append(s, 3)
	s = append(s, 4, 5, 6)
	fmt.Printf("len=%d cap=%d %v\n", len(s), cap(s), s)

	// Başka slice ekle
	ek := []int{7, 8}
	s = append(s, ek...)
	fmt.Println(s)
}
```

### Dilimleme (slicing)

```go
package main

import "fmt"

func main() {
	s := []int{0, 1, 2, 3, 4, 5}

	fmt.Println(s[1:4])   // [1 2 3] — indeks 1 dahil, 4 hariç
	fmt.Println(s[:3])    // [0 1 2]
	fmt.Println(s[3:])    // [3 4 5]
	fmt.Println(s[:])     // tüm slice (aynı alttaki array'i paylaşır!)
}
```

### copy — bağımsız kopya

```go
package main

import "fmt"

func main() {
	kaynak := []int{1, 2, 3, 4, 5}
	hedef := make([]int, 3)

	n := copy(hedef, kaynak)
	fmt.Println(n, hedef) // 3 [1 2 3]

	hedef[0] = 99
	fmt.Println(kaynak[0]) // 1 — kaynak değişmedi
}
```

### Paylaşılan alttaki array (tuzağı)

```go
package main

import "fmt"

func main() {
	orijinal := []int{1, 2, 3, 4, 5}
	alt := orijinal[1:4] // [2 3 4]

	alt[0] = 99
	fmt.Println(orijinal) // [1 99 3 4 5] — orijinal de değişti!
}
```

Bağımsız alt slice için `copy` veya `append([]int(nil), orijinal[1:4]...)` kullan.

### Slice ile fonksiyon — referans gibi davranır

```go
package main

import "fmt"

func ekleEleman(s []int, v int) {
	s = append(s, v) // yerel s yeniden atandı — dışarıyı etkilemeyebilir
}

func degistirIlk(s []int) {
	if len(s) > 0 {
		s[0] = 100 // alttaki array değişir — dışarıda görünür
	}
}

func main() {
	nums := []int{1, 2, 3}
	degistirIlk(nums)
	fmt.Println(nums) // [100 2 3]
}
```

---

## 4. Dene

### Adım 1: append kapasite gözlemi

```go
s := []int{}
for i := 0; i < 10; i++ {
	s = append(s, i)
	fmt.Printf("len=%d cap=%d\n", len(s), cap(s))
}
// cap genelde 2 katına çıkar (implementasyon detayı)
```

### Adım 2: Filtre fonksiyonu

```go
func ciftleriFiltrele(nums []int) []int {
	sonuc := []int{}
	for _, n := range nums {
		if n%2 == 0 {
			sonuc = append(sonuc, n)
		}
	}
	return sonuc
}
```

### Adım 3: 2D slice

```go
grid := make([][]int, 3)
for i := range grid {
	grid[i] = make([]int, 4)
}
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| append sonucunu atamayı unutmak | `s = append(s, x)` — append yeni slice döndürebilir. |
| Dilimlemenin kopya olduğunu sanmak | Alt slice aynı array'i paylaşır. |
| nil slice vs boş slice | İkisi de len 0; nil JSON'da `null`, `[]int{}` → `[]`. |
| cap aşımı | `s[0:100]` len'den büyük olamaz — panic. |
| append ile döngüde defer/file | Slice büyür, eski array GC'ye gider — pointer dikkat. |

---

## 6. Mini Quiz

**S1:** Slice'ın üç bileşeni nedir?

**S2:** `append` ne döndürür?

**S3:** `s[1:3]` hangi indeksleri içerir?

**S4:** `copy(dst, src)` kaç eleman kopyalar?

**S5:** nil slice'a append yapılabilir mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Pointer (underlying array), len, cap.

**C2:** Güncellenmiş slice (her zaman atama yap).

**C3:** İndeks 1 ve 2 (3 hariç).

**C4:** min(len(dst), len(src)).

**C5:** Evet — Go otomatik allocate eder.

</details>

---

## 7. Ödev

**Görev:** "Dinamik Görev Listesi"

1. Boş slice ile başla; 5 görev string'i `append` ile ekle.
2. İlk 3 görevi dilimle; dilimde değişiklik yapınca orijinalin etkilendiğini göster.
3. `copy` ile bağımsız kopya al; kopyada değiştir, orijinali koru.
4. `Sil(s []string, index int) []string` — indeks silen fonksiyon yaz (append + dilimleme).

**Başarı kriteri:** Paylaşım tuzağı ve copy farkı gösterilmiş, Sil fonksiyonu çalışıyorsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.2.3 — map: Anahtar-Değer Sözlüğü](02-03-map-anahtar-deger-sozlugu.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
