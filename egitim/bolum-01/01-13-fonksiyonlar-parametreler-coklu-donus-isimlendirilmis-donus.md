# Ders 1.1.13 — Fonksiyonlar, Çoklu Dönüş, İsimlendirilmiş Dönüş

🟢 **Seviye:** Başlangıç  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.1.12 — Kontrol Akışı](01-12-kontrol-akisi-if-else-switch-for-range-break-continue.md)

---

## 1. Bu Nedir?

**Fonksiyon**, tekrar kullanılabilir kod bloğudur. Go'da fonksiyonlar birinci sınıf vatandaş değildir (fonksiyon değişkeni olabilir ama bu ileri konu) — ama programın yapı taşıdır.

Go'nun ayırt edici özelliği: **birden fazla değer döndürebilir**.

```go
func bol(a, b float64) (float64, error) {
    if b == 0 {
        return 0, fmt.Errorf("sıfıra bölme")
    }
    return a / b, nil
}
```

Günlük hayattan örnek:

> Restoran mutfağı düşün.  
> **Fonksiyon** = tarif kartı ("2 yumurta + un → omlet").  
> **Parametre** = malzemeler.  
> **Dönüş değeri** = tabak + "başarılı mı?" notu (Go'da ikisi birden).

---

## 2. Neden Lazım?

- Kod tekrarını önler
- Test edilebilir parçalara böler
- Go'da hata yönetimi çoğunlukla `(sonuc, error)` çifti ile yapılır

Fiber handler'ı aslında bir fonksiyondur:

```go
func GetUser(c fiber.Ctx) error { ... }
```

---

## 3. Nasıl Yapılır?

### Basit fonksiyon

```go
package main

import "fmt"

func selam(isim string) string {
	return "Merhaba, " + isim
}

func main() {
	fmt.Println(selam("Ayşe"))
}
```

### Çoklu parametre — aynı tip kısaltması

```go
package main

import "fmt"

func topla(a, b, c int) int {
	return a + b + c
}

func main() {
	fmt.Println(topla(1, 2, 3)) // 6
}
```

### Çoklu dönüş — Go'nun imzası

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
	return a / b, nil
}

func main() {
	sonuc, err := bol(10, 2)
	if err != nil {
		fmt.Println("Hata:", err)
		return
	}
	fmt.Println("Sonuç:", sonuc) // 5
}
```

### İsimlendirilmiş dönüş değerleri (named return)

```go
package main

import "fmt"

func dikdortgenAlan(genislik, yukseklik float64) (alan float64, cevre float64) {
	alan = genislik * yukseklik
	cevre = 2 * (genislik + yukseklik)
	return // "naked return" — isimli değişkenleri döndürür
}

func main() {
	a, c := dikdortgenAlan(5, 3)
	fmt.Printf("Alan: %.1f, Çevre: %.1f\n", a, c)
}
```

### Değer vs pointer parametre

```go
package main

import "fmt"

func arttirDeger(x int) {
	x++
}

func arttirPointer(x *int) {
	*x++
}

func main() {
	sayi := 10
	arttirDeger(sayi)
	fmt.Println(sayi) // 10 — değişmedi

	arttirPointer(&sayi)
	fmt.Println(sayi) // 11 — değişti
}
```

### Fonksiyon imzası ve sıfır değer

```go
package main

import "fmt"

func main() {
	var f func(int) int
	fmt.Println(f == nil) // true — fonksiyon zero value = nil
	// f(5) // panic: nil pointer
}
```

---

## 4. Dene

### Adım 1: Min/Max fonksiyonu

```go
package main

import "fmt"

func minMax(nums []int) (min, max int) {
	if len(nums) == 0 {
		return 0, 0
	}
	min, max = nums[0], nums[0]
	for _, v := range nums[1:] {
		if v < min {
			min = v
		}
		if v > max {
			max = v
		}
	}
	return
}

func main() {
	fmt.Println(minMax([]int{3, 1, 4, 1, 5}))
}
```

### Adım 2: Hata döndüren fonksiyon

`karekok(x float64) (float64, error)` — negatifse hata.

### Adım 3: İkinci dönüşü yok say

```go
sonuc, _ := bol(10, 2) // err'ı bilerek yoksay (dikkatli kullan)
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Hata dönüşünü kontrol etmemek | `if err != nil` Go'nun temel kalıbı. |
| Named return'ü her yerde kullanmak | Uzun fonksiyonlarda okunabilirliği düşürür; kısa fonksiyonlarda uygun. |
| Pointer olmadan struct güncellemek | Büyük struct veya değişiklik gerekiyorsa `*Struct` kullan. |
| `_` ile tüm hataları yutmak | Bilinçli ol; kritik hataları yutma. |
| Fonksiyon adını küçük harfle export sanmak | Büyük harf = exported (dışa açık). |

---

## 6. Mini Quiz

**S1:** Go fonksiyonu kaç değer döndürebilir?

**S2:** `(sonuc, err := bol(1, 0))` — `err` ne olur?

**S3:** Named return'de `return` tek başına ne yapar?

**S4:** `func f(a, b int)` ile `func f(a int, b int)` aynı mı?

**S5:** Nil fonksiyon çağrılırsa ne olur?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Sınırsız (pratikte birkaç; en yaygın ikili: değer + error).

**C2:** `nil` olmayan bir error (sıfıra bölme).

**C3:** İsimlendirilmiş dönüş değişkenlerinin güncel değerlerini döndürür.

**C4:** Evet — aynı tip ardışık parametreler kısaltılabilir.

**C5:** Panic (nil pointer dereference).

</details>

---

## 7. Ödev

**Görev:** "Hesap Makinesi Paketi"

1. `Topla`, `Cikar`, `Carp`, `Bol` fonksiyonları — `Bol` sıfıra bölmede error dönsün.
2. `Islem(op string, a, b float64) (float64, error)` — switch ile yönlendir.
3. `main`'de en az bir başarılı, bir hatalı senaryo test et.
4. Named return kullanan `istatistik(nums []int) (toplam, ortalama float64)` yaz.

**Başarı kriteri:** Tüm fonksiyonlar derleniyor, hata kontrolü yapılıyor, named return örneği varsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.14 — Değişken Sayıda Argüman (variadic)](01-14-degisken-sayida-arguman-variadic.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
