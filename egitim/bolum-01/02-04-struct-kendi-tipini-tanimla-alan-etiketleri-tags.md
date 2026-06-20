# Ders 1.2.4 — Struct: Kendi Tipini Tanımla, Alan Etiketleri (tags)

🟢 **Seviye:** Başlangıç  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.2.3 — map](02-03-map-anahtar-deger-sozlugu.md)

---

## 1. Bu Nedir?

**Struct**, farklı tiplerde alanları bir arada gruplayan özel tip tanımıdır. Go'da "sınıf" yok — veri yapısı struct ile modellenir.

```go
type Kullanici struct {
    ID    int
    Ad    string
    Email string
    Aktif bool
}
```

**Struct tag**, alanın yanındaki backtick string — JSON, veritabanı, form mapping için metadata.

```go
type Kullanici struct {
    ID   int    `json:"id"`
    Ad   string `json:"ad,omitempty"`
}
```

Günlük hayattan örnek:

> Kimlik kartı düşün.  
> **Struct** = kartın alanları (ad, soyad, doğum tarihi).  
> **Tag** = kartın arka yüzündeki barkod kuralları ("JSON'da `ad` diye yaz").

---

## 2. Neden Lazım?

- API request/response modelleri
- Veritabanı satır → struct mapping
- Domain model: User, Product, Order

Fiber + JSON API'de struct ve tag olmadan ilerleyemezsin:

```go
return c.JSON(kullanici) // json tag'leri kullanılır
```

---

## 3. Nasıl Yapılır?

### Struct tanımı ve kullanım

```go
package main

import "fmt"

type Kullanici struct {
	ID    int
	Ad    string
	Email string
	Aktif bool
}

func main() {
	// Literal
	u1 := Kullanici{ID: 1, Ad: "Ali", Email: "ali@test.com", Aktif: true}

	// Alan sırasıyla
	u2 := Kullanici{2, "Ayşe", "ayse@test.com", false}

	// İsimli alanlar (tercih edilen)
	u3 := Kullanici{
		Ad:    "Mehmet",
		Email: "mehmet@test.com",
	}

	fmt.Printf("%+v\n", u1)
	fmt.Println(u3.Ad)
}
```

### Anonim struct

```go
package main

import "fmt"

func main() {
	config := struct {
		Host string
		Port int
	}{
		Host: "localhost",
		Port: 8080,
	}
	fmt.Printf("%+v\n", config)
}
```

### JSON struct tags

```go
package main

import (
	"encoding/json"
	"fmt"
)

type Kullanici struct {
	ID       int    `json:"id"`
	Ad       string `json:"ad"`
	Email    string `json:"email,omitempty"`
	Sifre    string `json:"-"`              // JSON'a dahil etme
	GizliAlan string `json:"gizli,omitempty"` // unexported olsaydı json ignore
}

func main() {
	u := Kullanici{ID: 1, Ad: "Ali", Sifre: "12345"}
	data, _ := json.Marshal(u)
	fmt.Println(string(data))
	// {"id":1,"ad":"Ali"}
}
```

### omitempty

```go
type Profil struct {
	Ad   string `json:"ad"`
	Bio  string `json:"bio,omitempty"` // boşsa JSON'da yok
	Yas  int    `json:"yas,omitempty"`   // 0 ise yok
}
```

### Pointer alanlar (opsiyonel JSON)

```go
type Urun struct {
	Ad       string  `json:"ad"`
	Indirim  *float64 `json:"indirim,omitempty"` // nil = alan yok
}
```

### Struct karşılaştırma

```go
package main

import "fmt"

type Nokta struct {
	X, Y int
}

func main() {
	a := Nokta{1, 2}
	b := Nokta{1, 2}
	fmt.Println(a == b) // true — tüm alanlar comparable ise
}
```

---

## 4. Dene

### Adım 1: JSON round-trip

```go
package main

import (
	"encoding/json"
	"fmt"
)

type Kitap struct {
	Baslik  string `json:"baslik"`
	Yazar   string `json:"yazar"`
	Sayfa   int    `json:"sayfa,omitempty"`
}

func main() {
	k := Kitap{Baslik: "Go Programlama", Yazar: "Serhan"}
	data, _ := json.MarshalIndent(k, "", "  ")
	fmt.Println(string(data))

	var k2 Kitap
	json.Unmarshal(data, &k2)
	fmt.Printf("%+v\n", k2)
}
```

### Adım 2: Tag'siz vs tag'li fark

Tag olmadan `json.Marshal` — alan adları büyük harfle export edilmeli.

### Adım 3: `-` tag

Şifre alanını JSON'dan gizle; marshal çıktısını kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Küçük harf alanı JSON'a koymak | Unexported alanlar encode edilmez. |
| Tag syntax hatası | Backtick içinde `json:"ad"` — çift tırnak. |
| omitempty ile 0/false kaybetmek | 0 ve false de omit edilir; pointer veya `*bool` düşün. |
| Struct'ı JSON'dan pointer olmadan unmarshal | `json.Unmarshal(data, &u)` — adres gerekir. |
| Tag'in çalışacağını sanmak export olmadan | Alan büyük harfle başlamalı. |

---

## 6. Mini Quiz

**S1:** Struct alanı JSON'a gitmesi için ne gerekir?

**S2:** `` `json:"-"` `` ne yapar?

**S3:** `omitempty` ne zaman alanı atlar?

**S4:** `Kullanici{1, "Ali"}` geçerli mi (4 alan varsa)?

**S5:** Anonim struct ne zaman kullanılır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Exported (büyük harf) + genelde json tag.

**C2:** Alanı JSON encode/decode'dan tamamen hariç tutar.

**C3:** Zero value ise ("" , 0, false, nil).

**C4:** Evet — eksik alanlar zero value alır (sıra tip sırasına uymalı).

**C5:** Tek kullanımlık, küçük yapılar; test ve geçici config.

</details>

---

## 7. Ödev

**Görev:** "API Kullanıcı Modeli"

1. `User` struct: ID, Username, Email, Password, CreatedAt (string), Active.
2. JSON tag'leri: password `-`, email omitempty, json key'ler snake_case.
3. Marshal → JSON yazdır; password görünmemeli.
4. JSON'dan Unmarshal ile yeni struct oluştur.

**Başarı kriteri:** JSON çıktısı tag kurallarına uyuyor, unmarshal çalışıyor, en az 4 tag kullanılmışsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.2.5 — Struct Embedding](02-05-struct-embedding-ic-ice-yapilar.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
