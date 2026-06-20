# Ders 1.1.14 — Değişken Sayıda Argüman: `...` (variadic)

🟢 **Seviye:** Başlangıç  
**Süre:** ~25 dakika  
**Ön koşul:** [Ders 1.1.13 — Fonksiyonlar](01-13-fonksiyonlar-parametreler-coklu-donus-isimlendirilmis-donus.md)

---

## 1. Bu Nedir?

**Variadic fonksiyon**, sabit sayıda parametre yerine **sıfır veya daha fazla** argüman alabilen fonksiyondur. Go'da son parametrenin önüne `...` konur.

```go
func topla(sayilar ...int) int { ... }
// topla() → 0 argüman
// topla(1, 2, 3) → 3 argüman
```

Günlük hayattan örnek:

> Market kasası düşün.  
> Normal kasa: "Tam 3 ürün getir."  
> **Variadic kasa:** "Elinde kaç ürün varsa getir — 0 da olur, 10 da."

`fmt.Println` variadic'tir — istediğin kadar argüman verirsin.

---

## 2. Neden Lazım?

- Bilinmeyen sayıda argüman: log, toplama, birleştirme
- `fmt.Printf`, `fmt.Sprintf`, `append` — hepsi variadic
- API'de opsiyonel parametre yok; variadic veya struct ile çözülür

```go
logMesaj("INFO", "Kullanıcı giriş yaptı", "id=42", "ip=1.2.3.4")
```

---

## 3. Nasıl Yapılır?

### Temel variadic fonksiyon

```go
package main

import "fmt"

func topla(sayilar ...int) int {
	toplam := 0
	for _, s := range sayilar {
		toplam += s
	}
	return toplam
}

func main() {
	fmt.Println(topla())           // 0
	fmt.Println(topla(1))          // 1
	fmt.Println(topla(1, 2, 3, 4)) // 10
}
```

### Fonksiyon içinde tip: slice

```go
func topla(sayilar ...int) int {
	// sayilar tipi []int — normal slice gibi kullanılır
	fmt.Printf("Argüman sayısı: %d\n", len(sayilar))
	// ...
}
```

### Slice'ı variadic'e açma (spread)

```go
package main

import "fmt"

func yazdir(elemanlar ...string) {
	for _, e := range elemanlar {
		fmt.Println(e)
	}
}

func main() {
	kelimeler := []string{"Go", "Fiber", "API"}
	yazdir(kelimeler...) // ... slice'ı tek tek argüman yapar
}
```

### Diğer parametrelerle birlikte

```go
package main

import "fmt"

func logla(seviye string, mesajlar ...string) {
	fmt.Printf("[%s] ", seviye)
	for _, m := range mesajlar {
		fmt.Print(m, " ")
	}
	fmt.Println()
}

func main() {
	logla("INFO", "Sunucu", "başlatıldı", "port=8080")
}
```

### Variadic + interface{} (any)

```go
package main

import "fmt"

func yazdir(degerler ...any) {
	for i, v := range degerler {
		fmt.Printf("[%d] %v (%T)\n", i, v, v)
	}
}

func main() {
	yazdir(42, "Go", true, 3.14)
}
```

### append — built-in variadic

```go
package main

import "fmt"

func main() {
	s := []int{1, 2, 3}
	s = append(s, 4, 5, 6)
	fmt.Println(s) // [1 2 3 4 5 6]

	s2 := []int{7, 8}
	s = append(s, s2...) // slice spread
	fmt.Println(s)
}
```

---

## 4. Dene

### Adım 1: Ortalama hesapla

```go
func ortalama(sayilar ...float64) float64 {
	if len(sayilar) == 0 {
		return 0
	}
	toplam := 0.0
	for _, s := range sayilar {
		toplam += s
	}
	return toplam / float64(len(sayilar))
}
```

### Adım 2: En büyük değer

`func enBuyuk(sayilar ...int) (int, error)` — boş slice'da hata.

### Adım 3: Spread tuzağı

```go
// nums... sadece son parametre variadic ise çalışır
// yazdir("prefix", kelimeler...) — seviye + mesajlar
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Variadic parametreyi ortaya koymak | Sadece **son** parametre variadic olabilir. |
| `slice` yerine `slice...` unutmak | Slice'ı tek tek açmak için `...` gerekir. |
| Boş variadic'i panic sanmak | `topla()` geçerli — len 0 slice. |
| Variadic ile opsiyonel parametre karıştırmak | Sıra önemli; struct options pattern ileri seviye alternatif. |
| `...int` ile `...float64` karıştırmak | Tip sabit; dönüşüm gerekir. |

---

## 6. Mini Quiz

**S1:** Variadic parametre fonksiyon içinde hangi tiptir?

**S2:** `fmt.Println(1, 2, 3)` kaç argüman alır?

**S3:** `append(s, elems...)` — `elems` ne olmalı?

**S4:** Variadic parametre nerede durmalı — başta mı sonda mı?

**S5:** `topla(1, 2, 3)` çağrısında `sayilar`'ın len'i nedir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Slice (ör. `...int` → `[]int`).

**C2:** 3 (Println variadic fonksiyondur).

**C3:** `[]T` tipinde slice — `...` ile açılır.

**C4:** Sonda — tek variadic parametre ve son parametre olmalı.

**C5:** 3.

</details>

---

## 7. Ödev

**Görev:** "Esnek Loglayıcı"

1. `Log(seviye string, alanlar ...string) string` — `[SEVIYE] alan1 alan2 ...` formatı.
2. `Birlestir(ayrac string, parcalar ...string) string` — parçaları ayraçla birleştir.
3. `Max(sayilar ...int) (int, error)` — boşsa hata.
4. Slice spread ile test: `Log("WARN", fields...)` ve `Max(nums...)`.

**Başarı kriteri:** Üç fonksiyon çalışıyor, spread syntax kullanılmış, boş Max hata veriyorsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.15 — Anonim Fonksiyonlar ve Closure](01-15-anonim-fonksiyonlar-ve-closure.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
