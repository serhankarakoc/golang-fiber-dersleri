# Ders 1.2.6 — Pointer (`*`) ve Adres Operatörü (`&`) — Basit Anlatım

🟢 **Seviye:** Başlangıç  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.2.5 — Struct Embedding](02-05-struct-embedding-ic-ice-yapilar.md)

---

## 1. Bu Nedir?

**Pointer (işaretçi)**, bir değerin **bellek adresini** tutan değişkendir.

- **`&`** — adres operatörü: değişkenin adresini al
- **`*`** — dereference: pointer'ın gösterdiği değeri oku/yaz

```go
x := 42
p := &x   // p *int — x'in adresi
fmt.Println(*p) // 42
*p = 100
fmt.Println(x)  // 100
```

Günlük hayattan örnek:

> Ev adresi düşün.  
> **Değer** = evin kendisi (içindeki eşya).  
> **Pointer** = evin adresi yazılı kağıt.  
> Adresle gidince (`*p`) evin içini değiştirebilirsin — kağıdı değiştirmek yetmez, eve gitmen gerekir.

---

## 2. Neden Lazım?

- Fonksiyonda değeri **değiştirmek** (struct büyükse kopyalamamak)
- `nil` kontrolü — "var mı yok mu"
- JSON Unmarshal, database scan — `&struct` gerekir
- Fiber handler'da request body parse: `c.BodyParser(&user)`

Go'da pointer'lar **güvenli** — aritmetik yok (C gibi pointer kaydırma yok).

---

## 3. Nasıl Yapılır?

### Temel pointer

```go
package main

import "fmt"

func main() {
	x := 10
	p := &x

	fmt.Println("x:", x)
	fmt.Println("p (adres):", p)
	fmt.Println("*p:", *p)

	*p = 20
	fmt.Println("x güncellendi:", x)
}
```

### Fonksiyona pointer geçirme

```go
package main

import "fmt"

func arttir(n *int) {
	*n++
}

func main() {
	sayi := 5
	arttir(&sayi)
	fmt.Println(sayi) // 6
}
```

### Değer vs pointer — struct

```go
package main

import "fmt"

type Kullanici struct {
	Ad string
}

func degistirDeger(u Kullanici) {
	u.Ad = "Değişti (kopya)"
}

func degistirPointer(u *Kullanici) {
	u.Ad = "Değişti (orijinal)"
}

func main() {
	k := Kullanici{Ad: "Ali"}
	degistirDeger(k)
	fmt.Println(k.Ad) // Ali

	degistirPointer(&k)
	fmt.Println(k.Ad) // Değişti (orijinal)
}
```

### nil pointer

```go
package main

import "fmt"

func main() {
	var p *int
	fmt.Println(p == nil) // true

	// fmt.Println(*p) // panic: nil pointer dereference

	p = new(int)
	*p = 42
	fmt.Println(*p)
}
```

### new ile pointer

```go
package main

import "fmt"

func main() {
	p := new(int) // *int, zero value 0
	fmt.Println(*p) // 0
	*p = 99
}
```

### Pointer alan

```go
package main

import "fmt"

type Config struct {
	Port *int // nil = varsayılan kullan
}

func main() {
	port := 8080
	cfg := Config{Port: &port}
	fmt.Println(*cfg.Port)
}
```

---

## 4. Dene

### Adım 1: Swap fonksiyonu

```go
func swap(a, b *int) {
	*a, *b = *b, *a
}
```

### Adım 2: nil kontrolü

```go
func yaz(p *int) {
	if p == nil {
		fmt.Println("nil pointer")
		return
	}
	fmt.Println(*p)
}
```

### Adım 3: Struct pointer literal

```go
u := &Kullanici{Ad: "Ayşe"} // & ile pointer struct
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| nil pointer dereference | Kullanmadan `if p != nil` kontrol et. |
| Pointer olmadan değişiklik beklemek | Değer kopyalanır; `*T` veya pointer receiver gerekir. |
| Gereksiz pointer her yerde | Küçük primitive'lerde değer yeterli; büyük struct'ta pointer. |
| `&` sabit üzerinde | `&42` geçersiz — sadece değişken adresi alınır. |
| Pointer pointer karışıklığı | `**int` nadir; okunabilirliğe dikkat. |

---

## 6. Mini Quiz

**S1:** `&x` ne döndürür?

**S2:** `*p` ne yapar?

**S3:** nil pointer okunursa ne olur?

**S4:** Struct fonksiyona değerle gidince kopyalanır mı?

**S5:** `new(int)` ne döndürür?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `x`'in bellek adresi (`*int` tipinde pointer).

**C2:** `p`'nin gösterdiği adresteki değeri okur veya yazar (dereference).

**C3:** Panic (nil pointer dereference).

**C4:** Evet — value semantics.

**C5:** Zero value'lu `*int` pointer (`0` adresindeki değer).

</details>

---

## 7. Ödev

**Görev:** "Pointer ile Profil Güncelleme"

1. `Profil` struct: Ad, Yas, Aktif.
2. `Guncelle(p *Profil, ad string, yas int)` — orijinali değiştirsin.
3. `Kopyala(p *Profil) Profil` — değer kopyası dönsün (pointer almasın veya içeri kopyalasın).
4. nil pointer ile `Guncelle` çağır — panic'i önleyen guard ekle.

**Başarı kriteri:** Pointer ile güncelleme çalışıyor, nil guard var, değer vs pointer farkı gösterilmişse ödev tamam.

---

## Sonraki Ders

→ [Ders 1.2.7 — new() ve make() Farkı](02-07-new-ve-make-farki.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
