# Ders 1.2.1 — Diziler (array) — Sabit Boyut

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** [Ders 1.1.16 — defer](01-16-defer-fonksiyon-bitince-calistir-dosya-kapatma-vb.md)

---

## 1. Bu Nedir?

**Array (dizi)**, **sabit boyutlu**, aynı tipten elemanların ardışık saklandığı veri yapısıdır.

```go
var sayilar [5]int           // 5 elemanlı int dizisi
gunler := [3]string{"Pzt", "Sal", "Çar"}
```

Boyut **tipin parçasıdır**: `[3]int` ile `[5]int` **farklı tiplerdir**.

Günlük hayattan örnek:

> Otobüs koltukları düşün — **24 koltuk**, ne 23 ne 25.  
> **Array** = sabit koltuk sayılı otobüs.  
> **Slice** (sonraki ders) = koltuk sayısı artırılabilen midibüs.

---

## 2. Neden Lazım?

Go'da günlük kodda array nadir, slice çok kullanılır. Ama array önemlidir çünkü:

- Slice aslında array'in üzerine inşa edilir
- Sabit boyut gerektiğinde (matris, buffer, protokol) array kullanılır
- `[N]T` boyutu derleme zamanında bilinir — stack'te verimli

API'de genelde slice tercih edilir; array bilgisi slice'ı anlamak için şart.

---

## 3. Nasıl Yapılır?

### Bildirim ve başlatma

```go
package main

import "fmt"

func main() {
	var a [5]int
	fmt.Println(a) // [0 0 0 0 0]

	b := [3]string{"Go", "Fiber", "API"}
	fmt.Println(b[0]) // Go

	// Boyut çıkarımı
	c := [...]int{10, 20, 30}
	fmt.Println(len(c)) // 3
}
```

### Eleman erişimi ve atama

```go
package main

import "fmt"

func main() {
	var nums [4]int
	nums[0] = 10
	nums[1] = 20
	fmt.Println(nums[2]) // 0 (zero value)

	// nums[10] = 1 // derleme hatası veya runtime panic (sınır dışı)
}
```

### len ve döngü

```go
package main

import "fmt"

func main() {
	puanlar := [5]int{90, 85, 78, 92, 88}

	for i := 0; i < len(puanlar); i++ {
		fmt.Printf("[%d]=%d\n", i, puanlar[i])
	}

	for i, p := range puanlar {
		fmt.Printf("%d: %d\n", i, p)
	}
}
```

### Çok boyutlu array

```go
package main

import "fmt"

func main() {
	var matris [2][3]int
	matris[0][0] = 1
	matris[1][2] = 6
	fmt.Println(matris)
	// [[1 0 0] [0 0 6]]
}
```

### Array kopyalama — değer semantiği

```go
package main

import "fmt"

func main() {
	a := [3]int{1, 2, 3}
	b := a // TAM KOPYA
	b[0] = 99

	fmt.Println(a) // [1 2 3]
	fmt.Println(b) // [99 2 3]
}
```

### Fonksiyona geçirme

```go
package main

import "fmt"

func degistir(arr [3]int) {
	arr[0] = 100 // kopya üzerinde — orijinal değişmez
}

func main() {
	x := [3]int{1, 2, 3}
	degistir(x)
	fmt.Println(x) // [1 2 3]
}
```

---

## 4. Dene

### Adım 1: Haftalık sıcaklık

```go
package main

import "fmt"

func main() {
	sicaklik := [7]float64{22.5, 24.0, 19.5, 21.0, 25.5, 23.0, 20.5}
	toplam := 0.0
	for _, s := range sicaklik {
		toplam += s
	}
	fmt.Printf("Ortalama: %.1f\n", toplam/7)
}
```

### Adım 2: Tip farkını gör

```go
var a [3]int
var b [5]int
// a = b // derleme hatası: farklı tipler
```

### Adım 3: [...] ile boyut

```go
arr := [...]int{1, 2, 3, 4, 5}
fmt.Printf("%T\n", arr) // [5]int
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Array ile slice karıştırmak | `[5]int` ≠ `[]int` — farklı tipler. |
| Fonksiyona array verip değişmesini beklemek | Array kopyalanır; pointer veya slice kullan. |
| Sınır dışı indeks | Runtime panic: index out of range. |
| Her yerde array kullanmak | Dinamik listeler için slice tercih et. |
| `[ ]int` yazmak | Boş boyut geçersiz; `[...]int` veya `[N]int`. |

---

## 6. Mini Quiz

**S1:** `[3]int` ile `[5]int` aynı tip mi?

**S2:** Array'in zero value'su nedir?

**S3:** `b := a` (array) ne yapar — referans mı kopya mı?

**S4:** `[...]int{1,2,3}` boyutu nedir?

**S5:** Go'da günlük kodda array mi slice mı daha yaygın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Hayır — boyut tipin parçasıdır.

**C2:** Her eleman tipinin zero value'su (int için 0).

**C3:** Tam kopya (value semantics).

**C4:** 3 — `[3]int`.

**C5:** Slice.

</details>

---

## 7. Ödev

**Görev:** "Sabit Not Tablosu"

1. 5 öğrencinin notlarını `[5]int` array'inde tut.
2. Ortalama, en yüksek, en düşük notu hesapla.
3. Array'i fonksiyona geçir; fonksiyon içinde değiştir — dışarıda değişmediğini göster.
4. `[3][3]int` ile 3×3 matris oluştur; köşegen toplamını yazdır.

**Başarı kriteri:** Array kopya semantiği gösterilmiş, istatistikler doğru, matris örneği varsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.2.2 — Slice: append, copy, dilimleme](02-02-slice-dinamik-liste-append-copy-dilimleme.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
