# Ders 1.3.1 — Metodlar — Value Receiver vs Pointer Receiver (Ne Zaman Hangisi?)

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.2.8 — nil ne demek?](02-08-nil-ne-demek-hangi-tipler-nil-olabilir.md)

---

## 1. Bu Nedir?

**Metod**, bir fonksiyonun belirli bir tipe "bağlanmış" halidir. Struct'ına davranış eklemenin Go yoludur.

```go
type Dikdortgen struct {
	Genislik, Yukseklik float64
}

// Value receiver — (d Dikdortgen) kopya alır
func (d Dikdortgen) Alan() float64 {
	return d.Genislik * d.Yukseklik
}

// Pointer receiver — (d *Dikdortgen) orijinale erişir
func (d *Dikdortgen) Buyut(carpan float64) {
	d.Genislik *= carpan
	d.Yukseklik *= carpan
}
```

Günlük hayattan örnek:

> **Value receiver** = fotokopi çekip fotokopiye yazmak. Orijinal değişmez.  
> **Pointer receiver** = orijinal belgeye kalemle yazmak. Belge gerçekten değişir.

```
func (d Dikdortgen) Alan()     →  kopya üzerinde okuma
func (d *Dikdortgen) Buyut()   →  orijinal struct'ı değiştirme
```

---

## 2. Neden Lazım?

API geliştirirken struct'lara metod ekleyeceksin:

- `user.Validate()` — doğrulama (genelde value receiver, sadece okur)
- `user.SetPassword()` — alan değiştirme (pointer receiver şart)
- `order.Total()` — hesaplama (value receiver yeterli)

Yanlış seçim:

- Pointer kullanman gerekirken value → değişiklik kaybolur
- Value yeterliyken pointer → gereksiz karmaşıklık, nil panik riski

Fiber'da `fiber.Ctx` bir **arayüzdür**; metodları pointer receiver ile tanımlanır. Metod mantığını anlamadan handler yazmak zorlaşır.

---

## 3. Nasıl Yapılır?

### Value receiver — ne zaman?

- Metod struct'ı **değiştirmiyorsa**
- Struct **küçükse** (birkaç alan)
- **Immutability** istiyorsan (kopya üzerinde çalış, orijinali koru)

```go
package main

import "fmt"

type Nokta struct {
	X, Y int
}

func (p Nokta) MesafeKare() int {
	return p.X*p.X + p.Y*p.Y
}

func main() {
	n := Nokta{3, 4}
	fmt.Println(n.MesafeKare()) // 25
}
```

### Pointer receiver — ne zaman?

- Metod struct'ın **alanlarını değiştiriyorsa**
- Struct **büyükse** (kopyalamak pahalı)
- **nil** kontrolü yapmak istiyorsan (`if p == nil { return }`)

```go
package main

import "fmt"

type Sayac struct {
	Deger int
}

func (s *Sayac) Arttir() {
	s.Deger++
}

func (s *Sayac) Sifirla() {
	s.Deger = 0
}

func main() {
	var s Sayac
	s.Arttir()
	s.Arttir()
	fmt.Println(s.Deger) // 2

	s.Sifirla()
	fmt.Println(s.Deger) // 0
}
```

### Go'nun otomatik dönüşümü

Go, value ve pointer arasında senin yerine dönüşüm yapar:

```go
s := Sayac{}
s.Arttir()   // Go bunu (&s).Arttir() olarak çevirir

ps := &Sayac{}
ps.Arttir()  // Doğrudan pointer receiver
```

Ama **tutarlı ol**: aynı tip için tüm metodları ya value ya pointer receiver ile yaz. Karışık kullanım kafa karıştırır.

### Karar tablosu

| Durum | Receiver |
|-------|----------|
| Sadece okuma | `(t T)` value |
| Alan değiştirme | `(t *T)` pointer |
| Büyük struct (>64 byte kuralı — rehber) | `(t *T)` pointer |
| `sync.Mutex` içeren struct | `(t *T)` pointer (kopyalanmamalı!) |
| Küçük, değişmez tip (ör. `time.Time` gibi) | `(t T)` value |

### Mutex uyarısı — kritik

```go
type Cache struct {
	mu sync.Mutex
	data map[string]string
}

// YANLIŞ — value receiver mutex'i kopyalar, kilit çalışmaz!
func (c Cache) Get(key string) string { ... }

// DOĞRU
func (c *Cache) Get(key string) string { ... }
```

---

## 4. Dene

### Adım 1: Banka hesabı struct'ı

`alistirmalar/ders-1-3-1` klasöründe şunu yaz:

```go
package main

import "fmt"

type Hesap struct {
	Sahip  string
	Bakiye float64
}

func (h *Hesap) ParaYatir(tutar float64) {
	h.Bakiye += tutar
}

func (h *Hesap) ParaCek(tutar float64) bool {
	if h.Bakiye < tutar {
		return false
	}
	h.Bakiye -= tutar
	return true
}

func (h Hesap) Ozet() string {
	return fmt.Sprintf("%s: %.2f TL", h.Sahip, h.Bakiye)
}

func main() {
	h := Hesap{Sahip: "Ayşe", Bakiye: 100}
	h.ParaYatir(50)
	h.ParaCek(30)
	fmt.Println(h.Ozet())
}
```

Çalıştır:

```powershell
go run main.go
```

### Adım 2: Bilerek boz

`ParaYatir` metodunu value receiver yap (`func (h Hesap) ParaYatir`). Bakiye neden değişmiyor? Terminal çıktısını not al, sonra düzelt.

### Adım 3: Kavram kartı

```
Value receiver   = kopya, değiştirmez
Pointer receiver = orijinal, değiştirir
Go otomatik      = s.Metod() → (&s).Metod() çevirir
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Değiştiren metodu value receiver ile yazmak | Kopya değişir, orijinal aynı kalır |
| Mutex içeren struct'ta value receiver | Mutex kopyalanır — deadlock veya veri yarışı |
| Aynı tip için karışık receiver | Derleyici izin verir ama okunabilirlik düşer; tek tip seç |
| "Her zaman pointer kullan" | Küçük, immutable tiplerde value daha temiz |
| nil pointer'da metod çağırmak | Pointer receiver nil kabul edebilir ama alan erişimi panik yapar |

---

## 6. Mini Quiz

Kendin cevapla, sonra aşağıya bak.

**S1:** Value receiver ile pointer receiver arasındaki temel fark nedir?

**S2:** `func (u *User) SetEmail(e string)` neden pointer receiver kullanır?

**S3:** `s := Sayac{}; s.Arttir()` çalışır mı? Go arka planda ne yapar?

**S4:** `sync.Mutex` içeren struct'ta neden value receiver tehlikelidir?

**S5:** Sadece okuma yapan küçük bir struct metodu için hangi receiver tercih edilir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Value receiver struct'ın kopyası üzerinde çalışır; pointer receiver orijinal struct'a erişir ve değiştirebilir.

**C2:** E-posta alanını değiştirmek orijinal struct'ı güncellemeyi gerektirir; kopya üzerinde değişiklik kalıcı olmaz.

**C3:** Evet çalışır. Go `s.Arttir()` ifadesini `(&s).Arttir()` olarak otomatik dönüştürür.

**C4:** Value receiver struct'ı kopyalar; mutex kopyalanınca kilit mekanizması bozulur.

**C5:** Value receiver `(t T)` — okuma-only, küçük struct için yeterli.

</details>

---

## 7. Ödev

**Görev:** `Urun` struct'ı oluştur:

| Metod | Receiver | Görev |
|-------|----------|-------|
| `FiyatKDV()` | value | KDV dahil fiyat hesapla (değiştirme) |
| `IndirimUygula(yuzde float64)` | pointer | Fiyatı indir |
| `String()` | value | `"Ad: X, Fiyat: Y"` döndür |

**Başarı kriteri:** İndirim uyguladıktan sonra `main`'de fiyatın gerçekten düştüğünü göster. Value receiver ile yazılmış `IndirimUygula` neden çalışmadığını yorum satırında açıkla.

---

## Sonraki Ders

→ [Ders 1.3.2 — Arayüz (interface) — Go'nun örtük arayüz modeli](03-02-arayuz-interface-go-nun-ortuk-implicit-arayuz-modeli.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
