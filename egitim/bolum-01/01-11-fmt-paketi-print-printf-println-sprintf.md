# Ders 1.1.11 — fmt Paketi: Print, Printf, Println, Sprintf

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** [Ders 1.1.10 — Sıfır Değerler](01-10-sifir-degerler-zero-value-tanimsiz-degisken-olmaz.md)

---

## 1. Bu Nedir?

**fmt** paketi, Go'nun biçimlendirilmiş çıktı (ve giriş) paketidir. Ekrana yazmak ve string oluşturmak için en çok kullandığın fonksiyonlar burada.

| Fonksiyon | Ne yapar? |
|-----------|-----------|
| `Print` | Argümanları yazar, araya boşluk koyar, satır sonu **eklemez** |
| `Println` | Argümanları yazar, araya boşluk koyar, **satır sonu ekler** |
| `Printf` | Biçim dizgesi (`%d`, `%s` vb.) ile yazar |
| `Sprintf` | Printf gibi ama **string döndürür**, ekrana yazmaz |

Günlük hayattan örnek:

> **Print** = not kağıdına kelime kelime yaz, satır bitirme.  
> **Println** = her cümleden sonra Enter bas.  
> **Printf** = "Ad: ___, Yaş: ___" şablonunu doldur.  
> **Sprintf** = şablonu doldur ama kağıda yazma — cevabı cebine (string) koy.

---

## 2. Neden Lazım?

Debug, log, API yanıtı hazırlama, hata mesajı oluşturma — hepsinde fmt kullanırsın.

- `fmt.Println` → hızlı debug
- `fmt.Printf` → tablo, hizalı çıktı
- `fmt.Sprintf` → JSON öncesi mesaj, HTTP body, error string

Üretimde yapılandırılmış log için `log/slog` tercih edilir; ama öğrenme aşamasında fmt vazgeçilmez.

---

## 3. Nasıl Yapılır?

### Print ve Println

```go
package main

import "fmt"

func main() {
	fmt.Print("Merhaba")
	fmt.Print(" Dünya")
	// Çıktı: Merhaba Dünya (aynı satır)

	fmt.Println()
	fmt.Println("Satır", "1")
	fmt.Println("Satır", "2")
	// Her Println sonunda \n
}
```

### Printf — biçim dizgeleri

```go
package main

import "fmt"

func main() {
	isim := "Ayşe"
	yas := 28
	aktif := true
	puan := 4.567

	fmt.Printf("İsim: %s, Yaş: %d, Aktif: %t\n", isim, yas, aktif)
	fmt.Printf("Puan: %.2f\n", puan)           // 2 ondalık: 4.57
	fmt.Printf("Tip: %T\n", yas)               // int
	fmt.Printf("Binary: %b, Hex: %X\n", 42, 42) // 101010, 2A
}
```

### Sık kullanılan verb'ler

| Verb | Anlam | Örnek |
|------|-------|-------|
| `%v` | Varsayılan biçim | `fmt.Printf("%v", x)` |
| `%+v` | Struct alan adlarıyla | `{Ad:Ali Yas:25}` |
| `%#v` | Go sözdizimi | `main.Kullanici{...}` |
| `%T` | Tip adı | `int`, `string` |
| `%d` | Tam sayı | `42` |
| `%f` | Ondalık | `3.140000` |
| `%s` | String | `Merhaba` |
| `%q` | Tırnaklı string | `"Merhaba"` |
| `%t` | Boolean | `true` |
| `%p` | Pointer adresi | `0xc0000140a8` |
| `%w` | Error wrap (errors ile) | hata zinciri |

### Sprintf — string üret

```go
package main

import "fmt"

func main() {
	id := 42
	mesaj := fmt.Sprintf("Kullanıcı #%d bulunamadı", id)
	fmt.Println(mesaj) // Kullanıcı #42 bulunamadı

	// API path oluşturma
	path := fmt.Sprintf("/api/v1/users/%d", id)
	fmt.Println(path) // /api/v1/users/42
}
```

### Struct yazdırma

```go
package main

import "fmt"

type Kullanici struct {
	ID   int
	Ad   string
	Aktif bool
}

func main() {
	u := Kullanici{ID: 1, Ad: "Mehmet", Aktif: true}

	fmt.Printf("%v\n", u)   // {1 Mehmet true}
	fmt.Printf("%+v\n", u)  // {ID:1 Ad:Mehmet Aktif:true}
	fmt.Printf("%#v\n", u)  // main.Kullanici{ID:1, Ad:"Mehmet", Aktif:true}
}
```

### Genişlik ve hizalama

```go
package main

import "fmt"

func main() {
	fmt.Printf("|%-10s|%5d|\n", "Go", 42)    // sola hizalı 10 char
	fmt.Printf("|%10s|%05d|\n", "Go", 42)   // sağa hizalı, sıfır doldurma
}
// |Go        |   42|
// |        Go|00042|
```

---

## 4. Dene

### Adım 1: Fatura şablonu

```go
package main

import "fmt"

func main() {
	urun := "Fiber Eğitim Kitabı"
	adet := 2
	birimFiyat := 14999 // kuruş
	toplam := adet * birimFiyat

	fmt.Printf("Ürün: %-25s Adet: %2d\n", urun, adet)
	fmt.Printf("Toplam: %8.2f TL\n", float64(toplam)/100)
}
```

### Adım 2: Sprintf ile hata mesajı

```go
func hataMesaji(kod int, detay string) string {
	return fmt.Sprintf("[%d] %s", kod, detay)
}
```

### Adım 3: Yanlış verb dene

```go
fmt.Printf("%d\n", "metin") // %!d(string=metin) — tip uyuşmazlığı
```

Hatayı gör, doğru verb'i (`%s`) kullan.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `Print` ile satır sonu beklemek | `Print` `\n` eklemez; `Println` veya `\n` kullan. |
| Verb sayısı ≠ argüman sayısı | `%!verb(MISSING)` veya fazla argüman uyarısı. |
| `%d` ile float yazmak | `%f` veya `%.2f` kullan. |
| Sprintf sonucunu yazdırmayı unutmak | `Sprintf` string döndürür; `Println(mesaj)` gerekir. |
| Production'da fmt.Println log sanmak | Üretimde `log/slog` veya structured logging tercih et. |

---

## 6. Mini Quiz

**S1:** `Print` ile `Println` arasındaki temel fark nedir?

**S2:** `"Port: %d"` ile port 8080 yazdırmak için hangi fonksiyon?

**S3:** `%+v` ne işe yarar?

**S4:** `Sprintf` ekrana yazar mı?

**S5:** `fmt.Printf("%05d", 42)` ne üretir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `Println` satır sonu (`\n`) ekler, `Print` eklemez.

**C2:** `fmt.Printf("Port: %d", 8080)` veya `fmt.Sprintf` + Println.

**C3:** Struct ve composite tipleri alan adlarıyla yazdırır.

**C4:** Hayır — string döndürür.

**C5:** `00042` (5 haneli, sıfırla doldurulmuş).

</details>

---

## 7. Ödev

**Görev:** "Mini Log Formatlayıcı"

1. `Log(level, mesaj string) string` fonksiyonu yaz — `Sprintf` ile `[LEVEL] mesaj` formatı.
2. `TabloYaz(basliklar []string, satirlar [][]string)` — sütunları hizalı yazdırsın (`Printf` genişlik).
3. Bir struct'ı `%+v`, `%#v`, `%v` ile yazdır; farkları not al.
4. Yanlış verb ile bilerek hata üret; çıktıyı düzelt.

**Başarı kriteri:** Tablo düzgün hizalanıyor, Log fonksiyonu string döndürüyor ve en az 3 farklı verb kullanılmışsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.12 — Kontrol Akışı: if, switch, for, range](01-12-kontrol-akisi-if-else-switch-for-range-break-continue.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
