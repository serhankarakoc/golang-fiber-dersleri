# Ders 1.3.7 — `Stringer` Arayüzü ve `fmt.Stringer`

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.3.6 — io.Reader ve io.Writer](03-06-io-reader-ve-io-writer-go-nun-en-onemli-arayuzleri.md)

---

## 1. Bu Nedir?

**Stringer**, bir tipin kendini metin olarak nasıl göstereceğini tanımlayan arayüzdür:

```go
type Stringer interface {
	String() string
}
```

`fmt` paketi bir değeri yazdırırken önce `String()` metodunu arar:

```go
type Kullanici struct {
	Ad  string
	Yas int
}

func (u Kullanici) String() string {
	return fmt.Sprintf("%s (%d yaş)", u.Ad, u.Yas)
}

func main() {
	u := Kullanici{Ad: "Ali", Yas: 30}
	fmt.Println(u) // Ali (30 yaş) — struct alanları değil!
}
```

Günlük hayattan örnek:

> **Stringer** = kimlik kartının ön yüzü.  
> Resmi formatta ad, soyad, doğum yılı — tek bakışta anlarsın.  
> `fmt.Println` kartın arka yüzündeki ham veriyi değil, ön yüzü gösterir.

```
fmt.Println(x)  →  x Stringer ise  →  x.String() çağrılır
                →  değilse         →  %+v / varsayılan format
```

---

## 2. Neden Lazım?

- **Log mesajları** okunaklı olsun (`slog`, `log.Printf`)
- **Debug** çıktısı anlamlı olsun
- **API yanıtı** veya CLI tablosu düzenli görünsün
- Struct'ın iç yapısını gizle, sadece gerekli bilgiyi göster

Go standart kütüphanesinde birçok tip `Stringer` implement eder: `time.Time`, `net.IP`, `big.Int`...

Fiber log'larında custom tiplerin okunaklı görünmesi için `String()` yazmak yaygındır.

---

## 3. Nasıl Yapılır?

### Temel Stringer

```go
package main

import "fmt"

type Para struct {
	Tutar    int64  // kuruş cinsinden
	ParaBirimi string
}

func (p Para) String() string {
	lira := p.Tutar / 100
	kurus := p.Tutar % 100
	return fmt.Sprintf("%d,%02d %s", lira, kurus, p.ParaBirimi)
}

func main() {
	fiyat := Para{Tutar: 25999, ParaBirimi: "TRY"}
	fmt.Println("Fiyat:", fiyat) // Fiyat: 259,99 TRY
}
```

### Stringer olmadan vs ile

```go
type Nokta struct{ X, Y int }

// Stringer YOK
func main() {
	fmt.Println(Nokta{3, 4}) // {3 4}
}

// Stringer VAR
func (n Nokta) String() string {
	return fmt.Sprintf("(%d, %d)", n.X, n.Y)
}
// fmt.Println(Nokta{3, 4}) // (3, 4)
```

### Pointer receiver ile Stringer

```go
type Liste struct {
	elemanlar []string
}

func (l *Liste) String() string {
	if l == nil {
		return "<nil liste>"
	}
	return fmt.Sprintf("[%s]", strings.Join(l.elemanlar, ", "))
}
```

nil güvenliği için pointer receiver + nil kontrolü iyi pratik.

### fmt.Sprintf("%v") vs Stringer

```go
u := Kullanici{Ad: "Ayşe", Yas: 25}
fmt.Printf("%v\n", u)   // Stringer varsa String() kullanır
fmt.Printf("%+v\n", u) // struct alanları — Stringer'ı atlar
fmt.Printf("%#v\n", u) // Go sözdizimi
```

### Dikkat: sonsuz döngü

```go
// YANLIŞ — String içinde fmt.Println(p) → tekrar String() çağırır → stack overflow
func (p Para) String() string {
	return fmt.Sprintf("%s", p) // OK — Sprintf Stringer'ı bir kez kullanır
}
```

`String()` içinde kendini `%v` ile yazdırırken dikkatli ol.

### Enum benzeri tip

```go
type Durum int

const (
	Beklemede Durum = iota
	Aktif
	Tamamlandi
)

func (d Durum) String() string {
	switch d {
	case Beklemede:
		return "beklemede"
	case Aktif:
		return "aktif"
	case Tamamlandi:
		return "tamamlandı"
	default:
		return fmt.Sprintf("Durum(%d)", d)
	}
}
```

Log'da `Durum(2)` yerine `tamamlandı` görürsün.

---

## 4. Dene

### Adım 1: Sipariş Stringer'ı

`alistirmalar/ders-1-3-7` klasöründe:

```go
package main

import "fmt"

type Siparis struct {
	ID     int
	Urun   string
	Adet   int
	Durum  string
}

func (s Siparis) String() string {
	return fmt.Sprintf("Sipariş #%d: %dx %s [%s]", s.ID, s.Adet, s.Urun, s.Durum)
}

func main() {
	siparisler := []Siparis{
		{1, "Klavye", 2, "kargoda"},
		{2, "Monitör", 1, "hazırlanıyor"},
	}
	for _, s := range siparisler {
		fmt.Println(s)
	}
}
```

### Adım 2: Stringer'ı kaldır

`String()` metodunu sil, tekrar çalıştır — çıktı nasıl değişiyor?

### Adım 3: %v vs %+v

```go
s := Siparis{1, "Klavye", 2, "kargoda"}
fmt.Printf("%v\n", s)
fmt.Printf("%+v\n", s)
```

Farkı not al.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `String()` içinde `fmt.Println(x)` kullanmak | Sonsuz özyineleme — `Sprintf` kullan |
| Pointer vs value receiver tutarsızlığı | `*T` Stringer ise `T` değeri otomatik çalışmayabilir |
| nil pointer'da panic | `String()` başında `if t == nil { return "..." }` |
| `%+v` ile Stringer beklemek | `%+v` struct alanlarını gösterir, Stringer'ı atlar |
| Gereksiz karmaşık String() | Okunaklı, kısa tut; debug için `%#v` yeterli olabilir |

---

## 6. Mini Quiz

**S1:** `fmt.Stringer` arayüzü hangi metodu gerektirir?

**S2:** `fmt.Println(myStruct)` çağrıldığında Go ne yapar?

**S3:** `%v` ile `%+v` arasındaki fark nedir (Stringer açısından)?

**S4:** `String()` metodunda neden `fmt.Println(p)` tehlikelidir?

**S5:** Enum benzeri tiplerde `String()` neden faydalıdır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `String() string` — tek metod.

**C2:** Tip `Stringer` implement ediyorsa `String()` çağırır; yoksa varsayılan format kullanır.

**C3:** `%v` Stringer kullanır; `%+v` struct alan adlarını gösterir, Stringer'ı bypass eder.

**C4:** `Println` tekrar `String()` çağırır → sonsuz döngü → stack overflow.

**C5:** Sayısal sabit yerine `"aktif"`, `"beklemede"` gibi okunaklı metin log'da görünür.

</details>

---

## 7. Ödev

**Görev:** `HTTPStatus` tipi oluştur (int tabanlı):

```go
type HTTPStatus int

const (
	StatusOK HTTPStatus = 200
	StatusNotFound HTTPStatus = 404
	StatusInternalError HTTPStatus = 500
)
```

- `String()` → `"200 OK"`, `"404 Not Found"`, `"500 Internal Server Error"`
- Bilinmeyen kod → `"HTTPStatus(418)"` gibi
- `main`'de slice'ı `fmt.Println` ile yazdır

**Başarı kriteri:** Log çıktısında sayı değil anlamlı metin görünsün.

---

## Sonraki Ders

→ [Ders 1.4.1 — `new(expr)` — ifade ile pointer oluşturma (Go 1.26)](04-01-new-expr-ifade-ile-pointer-olusturma-go-1-26.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
