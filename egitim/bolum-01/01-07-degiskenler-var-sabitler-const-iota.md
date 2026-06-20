# Ders 1.1.7 — Değişkenler: var, :=, const, iota

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** [Ders 1.1.6 — Yorum, gofmt, goimports](01-06-yorum-satirlari-gofmt-goimports-isimlendirme-kurallari.md)

---

## 1. Bu Nedir?

Go'da veri saklamak için **değişken** (`var`, `:=`) ve değişmeyen değerler için **sabit** (`const`, `iota`) kullanırsın.

Günlük hayattan örnek:

> Mutfak düzenini düşün.  
> **var** = etiketli kavanoz ("un kabı" — içeriği değişebilir).  
> **:=** = hızlı not kağıdı ("şu an 2 su bardağı un koydum").  
> **const** = duvara çivilenen tarif ("1 bardak = 200 ml, asla değişmez").  
> **iota** = numaralı adım listesi (1. adım, 2. adım, 3. adım — otomatik artar).

```
var isim string = "Ali"     →  Açık tip bildirimi
isim := "Ali"               →  Kısa bildirim (tip çıkarımı)
const Port = 8080           →  Derleme zamanında sabit
const ( A = iota; B; C )    →  Otomatik artan sabitler
```

---

## 2. Neden Lazım?

Fiber API'de port numarası, timeout süresi, durum kodları sabit tutulur. Kullanıcı adı, istek gövdesi, sayaç gibi değerler değişkendir.

Go'da **kullanılmayan değişken derleme hatası** verir — bu bilinçli tasarımdır. `:=` ile hızlı yazarsın; paket seviyesinde `var` tercih edilir.

---

## 3. Nasıl Yapılır?

### var — klasik bildirim

```go
package main

import "fmt"

var (
	appName    = "Fiber Eğitim API"
	maxRetries = 3
	debug      bool // zero value: false
)

func main() {
	var port int = 3000
	var host string = "localhost"

	fmt.Printf("%s → http://%s:%d\n", appName, host, port)
	fmt.Println("Max retry:", maxRetries, "Debug:", debug)
}
```

### Zero value (sıfır değer)

Tip belirtip değer vermezsen Go varsayılan atar:

```go
var sayac int       // 0
var oran float64    // 0.0
var aktif bool      // false
var mesaj string    // ""
var ptr *int        // nil
```

```go
func main() {
	var toplam int
	toplam = toplam + 10
	fmt.Println(toplam) // 10
}
```

### := — kısa bildirim (sadece fonksiyon içi)

```go
func main() {
	kullanici := "serhan"
	yas := 25
	aktif := true

	// çoklu atama
	x, y := 10, 20
	x, y = y, x // yeniden atama := değil =

	fmt.Println(kullanici, yas, aktif, x, y)
}
```

**Kural:** `:=` en az bir **yeni** değişken tanımlamalı:

```go
x := 1
x, err := 2, nil // OK: err yeni
x, err = 3, fmt.Errorf("hata") // err zaten var → =
```

### const — sabitler

```go
const (
	AppVersion = "1.0.0"
	DefaultPort = 8080
	MaxBodySize = 4 * 1024 * 1024 // 4 MB
)

func main() {
	// DefaultPort = 9000  // DERLEME HATASI
	fmt.Println(AppVersion, DefaultPort, MaxBodySize)
}
```

const sadece derleme zamanında bilinen değerler alır:

```go
const Pi = 3.14159       // OK
// const Now = time.Now() // HATA: runtime değeri
```

### iota — artan sabit üreteci

HTTP durum kodları örneği:

```go
const (
	StatusOK = 200 + iota // iota burada 0
	StatusCreated         // 201
	StatusAccepted        // 202
)
```

Daha yaygın bit flag / enum deseni:

```go
const (
	_  = iota             // 0'ı atla
	KB = 1 << (10 * iota) // 1 << 10 = 1024
	MB                    // 1 << 20
	GB                    // 1 << 30
)

func main() {
	fmt.Println(KB, MB, GB) // 1024 1048576 1073741824
}
```

Haftanın günleri:

```go
const (
	Pazartesi = iota + 1
	Sali
	Carsamba
	Persembe
	Cuma
)
```

### Tip belirtmeli const

```go
const timeout time.Duration = 5 * time.Second
```

### var vs := vs const — karar tablosu

| Durum | Kullan |
|-------|--------|
| Paket seviyesi değişken | `var` |
| Fonksiyon içi hızlı tanım | `:=` |
| Değişmeyecek sabit | `const` |
| Sıralı enum / birim | `const` + `iota` |
| Sıfır değerle başlat | `var x int` |

### Shadowing (gölgeleme) uyarısı

```go
func main() {
	x := 1
	if true {
		x := 2 // yeni x, dışarıdakini gölgeledi
		fmt.Println(x) // 2
	}
	fmt.Println(x) // 1
}
```

---

## 4. Dene

### Adım 1: Sipariş simülasyonu

```go
package main

import "fmt"

const (
	SiparisBekliyor = iota
	SiparisHazirlaniyor
	SiparisKargoda
	SiparisTeslim
)

func durumAdi(d int) string {
	switch d {
	case SiparisBekliyor:
		return "Bekliyor"
	case SiparisHazirlaniyor:
		return "Hazırlanıyor"
	case SiparisKargoda:
		return "Kargoda"
	case SiparisTeslim:
		return "Teslim edildi"
	default:
		return "Bilinmiyor"
	}
}

func main() {
	durum := SiparisBekliyor
	fmt.Println("Durum:", durumAdi(durum))

	durum = SiparisKargoda
	fmt.Println("Güncel:", durumAdi(durum))
}
```

### Adım 2: := ile çoklu dönüş

```go
func bol(a, b int) (int, int) {
	return a / b, a % b
}

func main() {
	bolum, kalan := bol(17, 5)
	fmt.Println(bolum, kalan) // 3 2
}
```

### Adım 3: Bilerek hata

```go
func main() {
	kullanilmayan := 42
	fmt.Println("test")
}
```

Derleyici: `kullanilmayan declared and not used`

### Adım 4: iota ile dosya boyutu

Kendi `KB`, `MB` sabitlerini yaz; `5 * MB` ifadesini hesapla.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Paket seviyesinde `:=` kullanmak | Sadece fonksiyon içinde geçerli; paket seviyesi `var`. |
| `const` ile runtime değeri atamak | `time.Now()`, random gibi değerler const olamaz. |
| iota'nın her const bloğunda 0'dan başladığını unutmak | Her `const (` bloğu iota'yı sıfırlar. |
| Shadowing fark etmemek | İç blokta `:=` dış değişkeni gizler; bug kaynağı. |
| Kullanılmayan değişken bırakmak | Go derlemez; sil veya `_` kullan. |

---

## 6. Mini Quiz

**S1:** `var x int` bildiriminde x'in başlangıç değeri nedir?

**S2:** `:=` operatörü nerede kullanılamaz?

**S3:** `const ( A = iota; B; C )` bloğunda B'nin değeri nedir?

**S4:** `1 << (10 * iota)` ikinci satırda (iota=1) ne üretir?

**S5:** Kullanılmayan yerel değişken neden derleme hatası?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `0` (int zero value).

**C2:** Paket (global) seviyesinde.

**C3:** `1` (A=0, B=1, C=2).

**C4:** `1 << 10` = 1024.

**C5:** Go, ölü kodu ve olası hataları erken yakalamak için zorunlu kılar.

</details>

---

## 7. Ödev

**Görev:** "Sabitler ve Durum Makinesi"

1. E-ticaret sipariş durumları için `iota` ile en az 5 sabit tanımla.
2. Her durum için Türkçe açıklama dönen `func DurumMetni(kod int) string` yaz.
3. `main` içinde `:=` ile sipariş ID ve durum simüle et; 3 durum değişimi yazdır.
4. Paket seviyesinde `var` ile uygulama adı; `const` ile API sürümü tanımla.
5. Bilerek kullanılmayan değişken ekle; hatayı gör ve düzelt.

**Başarı kriteri:** Program 3 farklı durum mesajı basıyorsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.8 — Temel Tipler: bool, string, int](01-08-temel-tipler-bool-string-int-int8-16-32-64-uint-float32-64.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
