# Ders 1.2.5 — Struct Embedding — İç İçe Yapılar

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** [Ders 1.2.4 — Struct ve Tags](02-04-struct-kendi-tipini-tanimla-alan-etiketleri-tags.md)

---

## 1. Bu Nedir?

**Struct embedding**, bir struct'ın başka bir struct'ı **isim vermeden** alanı olarak gömmesidir. Go'da klasik kalıtım (inheritance) yok — **composition (birleştirme)** vardır.

```go
type Kisi struct {
    Ad string
    Yas int
}

type Calisan struct {
    Kisi          // embedded — isim yok
    Departman string
}
```

Gömmiş alanların alanları ve metodları **doğrudan** dış struct'tan erişilebilir (promotion).

Günlük hayattan örnek:

> Lego düşün.  
> **Kalıtım** = "Bu parça o parçanın çocuğu" (Go'da yok).  
> **Embedding** = Küçük parçayı büyük modelin içine **tak** — dışarıdan tek parça gibi görünür.

---

## 2. Neden Lazım?

- Ortak alanları tekrar yazmamak (ID, CreatedAt, UpdatedAt)
- HTTP handler'da base struct + özel alanlar
- Interface uyumu — gömülü tipin metodları dışarıya "promote" edilir
- Fiber middleware ve model katmanlarında yaygın pattern

---

## 3. Nasıl Yapılır?

### Temel embedding

```go
package main

import "fmt"

type Kisi struct {
	Ad  string
	Yas int
}

type Calisan struct {
	Kisi // embedded
	Maas float64
}

func main() {
	c := Calisan{
		Kisi:  Kisi{Ad: "Ali", Yas: 30},
		Maas:  50000,
	}

	// Promotion — doğrudan erişim
	fmt.Println(c.Ad)  // Ali (c.Kisi.Ad ile aynı)
	fmt.Println(c.Yas) // 30
	fmt.Printf("%+v\n", c)
}
```

### İsimli alan vs embedded

```go
package main

import "fmt"

type A struct{ X int }
type B struct {
	A     // embedded — b.X çalışır
	a A     // isimli — sadece b.a.X
}

func main() {
	b := B{A: A{X: 10}}
	fmt.Println(b.X) // 10
}
```

### Çoklu embedding

```go
package main

import "fmt"

type Okuyucu struct{}
func (Okuyucu) Oku() { fmt.Println("Okuyor") }

type Yazici struct{}
func (Yazici) Yaz() { fmt.Println("Yazıyor") }

type Cihaz struct {
	Okuyucu
	Yazici
}

func main() {
	var c Cihaz
	c.Oku()
	c.Yaz()
}
```

### Alan gölgeleme (shadowing)

```go
package main

import "fmt"

type Base struct{ Ad string }
type Derived struct {
	Base
	Ad string // Base.Ad'ı gölgelemez — ikisi de var
}

func main() {
	d := Derived{
		Base: Base{Ad: "Base"},
		Ad:   "Derived",
	}
	fmt.Println(d.Ad)      // Derived
	fmt.Println(d.Base.Ad) // Base
}
```

### JSON embedding

```go
package main

import (
	"encoding/json"
	"fmt"
)

type Timestamps struct {
	CreatedAt string `json:"created_at"`
	UpdatedAt string `json:"updated_at"`
}

type Post struct {
	Timestamps // alanlar promote edilir
	Baslik     string `json:"baslik"`
	Icerik     string `json:"icerik"`
}

func main() {
	p := Post{
		Timestamps: Timestamps{CreatedAt: "2026-01-01", UpdatedAt: "2026-01-02"},
		Baslik:     "Merhaba",
	}
	data, _ := json.MarshalIndent(p, "", "  ")
	fmt.Println(string(data))
}
```

### Pointer embedding

```go
type Base struct{ Deger int }
type Wrapper struct {
	*Base // nil olabilir — dikkat
}
```

---

## 4. Dene

### Adım 1: Base model

```go
type Model struct {
	ID int `json:"id"`
}

type Article struct {
	Model // ID promote
	Title string `json:"title"`
}
```

### Adım 2: Metod promotion (ileri önizleme)

```go
type Greeter struct{}
func (Greeter) Selam() string { return "Merhaba" }

type App struct{ Greeter }

func main() {
	a := App{}
	fmt.Println(a.Selam()) // promote
}
```

### Adım 3: Gölgeleme

Aynı isimli alan ekle; hangi alanın okunduğunu test et.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Go'da kalıtım aramak | Embedding ≠ inheritance; "is-a" değil "has-a". |
| Nil pointer embed panic | `*Base` nil ise `w.Deger` panic. |
| JSON'da nested beklemek | Embedded alanlar düz promote (inline gibi). |
| İsim çakışması | Aynı isimli promoted alan/metod — açıkça nitele. |
| Derin embedding zinciri | Okunabilirlik düşer; sade tut. |

---

## 6. Mini Quiz

**S1:** Embedding ile isimli alan farkı nedir?

**S2:** `c.Ad` embedded `Kisi` için nasıl çalışır?

**S3:** Go'da class inheritance var mı?

**S4:** Embedded struct'ın metodlarına dışarıdan erişilebilir mi?

**S5:** Aynı isimli dış alan embedded alanı gölgelemez — nasıl erişilir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Embedded'de isim yok — alanlar/metodlar promote edilir; isimlide `x.Alan` gerekir.

**C2:** Promotion — `c.Kisi.Ad` ile eşdeğer.

**C3:** Hayır — composition (embedding) kullanılır.

**C4:** Evet — promote edilir (`c.Oku()` gibi).

**C5:** Embedded alana açık yol: `c.Base.Ad`.

</details>

---

## 7. Ödev

**Görev:** "Blog Veri Modeli"

1. `Timestamps` (CreatedAt, UpdatedAt string + json tag).
2. `Author` (Name, Email).
3. `BlogPost` — her ikisini embed et + Title, Body.
4. JSON marshal; tüm alanların düz JSON'da göründüğünü doğrula.
5. `BlogPost` üzerinden `CreatedAt` ve `Name`'e doğrudan eriş.

**Başarı kriteri:** İki embedding çalışıyor, JSON düz yapıda, promotion gösterilmişse ödev tamam.

---

## Sonraki Ders

→ [Ders 1.2.6 — Pointer (`*`) ve Adres Operatörü (`&`)](02-06-pointer-ve-adres-operatoru-basit-anlatim.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
