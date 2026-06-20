# Ders 1.3.2 — Arayüz (`interface`) — Go'nun Örtük (Implicit) Arayüz Modeli

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.3.1 — Metodlar: value vs pointer receiver](03-01-metodlar-value-receiver-vs-pointer-receiver-ne-zaman-hangisi.md)

---

## 1. Bu Nedir?

**Arayüz (interface)**, bir tipin hangi metodları uygulaması gerektiğini tanımlayan **sözleşmedir**.

```go
type Sekil interface {
	Alan() float64
	Cevre() float64
}
```

Go'da arayüz **örtüktür (implicit)**: Bir tip "Ben Sekil'im" demez. Gerekli metodları yazarsa otomatik olarak `Sekil` arayüzünü karşılar.

```go
type Daire struct {
	Yaricap float64
}

func (d Daire) Alan() float64 {
	return 3.14159 * d.Yaricap * d.Yaricap
}

func (d Daire) Cevre() float64 {
	return 2 * 3.14159 * d.Yaricap
}

// Daire hiçbir yerde "implements Sekil" yazmaz — ama Sekil'dir
```

Günlük hayattan örnek:

> **Arayüz** = priz standardı (Type-C, 220V).  
> **Struct** = fişi takılan cihaz (telefon, laptop).  
> Cihaz "Type-C uyumluyum" sertifikası taşımak zorunda değil — fişi uyuyorsa çalışır.

```
Sekil interface  →  "Alan() ve Cevre() metodun olsun"
Daire struct       →  metodları yazdı → otomatik Sekil
```

---

## 2. Neden Lazım?

Arayüzler **polimorfizm** sağlar — farklı tipler aynı fonksiyona geçebilir:

```go
func Yazdir(s Sekil) {
	fmt.Printf("Alan: %.2f\n", s.Alan())
}
```

Bu sayede:

- Test yazarken gerçek veritabanı yerine **mock** kullanırsın
- Fiber handler'ları bağımlılık enjekte edersin (`UserStore` interface)
- `io.Reader` gibi standart arayüzlerle kod birbirine bağlanır

Go felsefesi: **"Küçük arayüzler, büyük etki."** Tek metodlu arayüzler yaygındır (`io.Reader`, `fmt.Stringer`).

---

## 3. Nasıl Yapılır?

### Temel arayüz tanımı

```go
package main

import "fmt"

type Hayvan interface {
	Ses() string
}

type Kopek struct{}
type Kedi struct{}

func (Kopek) Ses() string { return "Hav hav" }
func (Kedi) Ses() string  { return "Miyav" }

func Konus(h Hayvan) {
	fmt.Println(h.Ses())
}

func main() {
	Konus(Kopek{})
	Konus(Kedi{})
}
```

### Pointer vs value receiver — arayüz uyumu

Metod pointer receiver ile tanımlıysa, sadece **pointer** arayüzü karşılar:

```go
type Degistirilebilir interface {
	Arttir()
}

type Sayac struct{ Deger int }

func (s *Sayac) Arttir() { s.Deger++ }

func main() {
	var d Degistirilebilir
	// d = Sayac{}     // HATA — value arayüzü karşılamaz
	d = &Sayac{}       // OK
	d.Arttir()
}
```

### Boş arayüz — bir sonraki derste detay

`interface{}` veya `any` her tipi tutar. Şimdilik bil: en geniş arayüzdür.

### Gerçek dünya: depolama soyutlaması

```go
type UserRepository interface {
	FindByID(id int) (User, error)
	Save(u User) error
}

type PostgresRepo struct { /* db bağlantısı */ }
type MemoryRepo struct { users map[int]User }

func (p *PostgresRepo) FindByID(id int) (User, error) { /* ... */ }
func (p *PostgresRepo) Save(u User) error               { /* ... */ }

func (m *MemoryRepo) FindByID(id int) (User, error) { /* ... */ }
func (m *MemoryRepo) Save(u User) error               { /* ... */ }

// Handler hangi implementasyonu kullandığını bilmez
func GetUser(repo UserRepository, id int) {
	user, err := repo.FindByID(id)
	// ...
}
```

### nil arayüz tuzağı

```go
var s Sekil           // nil — tip bilgisi yok
var d *Daire = nil
var s2 Sekil = d      // s2 != nil görünür ama içindeki pointer nil!
// s2.Alan() → panic
```

Arayüz nil olabilir; içindeki concrete değer de nil olabilir. İkisi farklı şey.

---

## 4. Dene

### Adım 1: Bildirim sistemi

`alistirmalar/ders-1-3-2` klasöründe:

```go
package main

import "fmt"

type Notifier interface {
	Notify(mesaj string) error
}

type EmailNotifier struct{ Adres string }
type SMSNotifier struct{ Telefon string }

func (e EmailNotifier) Notify(mesaj string) error {
	fmt.Printf("E-posta → %s: %s\n", e.Adres, mesaj)
	return nil
}

func (s SMSNotifier) Notify(mesaj string) error {
	fmt.Printf("SMS → %s: %s\n", s.Telefon, mesaj)
	return nil
}

func Gonder(n Notifier, mesaj string) {
	n.Notify(mesaj)
}

func main() {
	Gonder(EmailNotifier{"ali@test.com"}, "Hoş geldin!")
	Gonder(SMSNotifier{"05551234567"}, "Kod: 1234")
}
```

### Adım 2: Yeni tip ekle

`PushNotifier` struct'ı ekle, `Notifier` arayüzünü karşılasın. `main`'e bir satır ekle — arayüz tanımına dokunmana gerek yok.

### Adım 3: nil kontrolü

```go
var n Notifier
fmt.Println(n == nil) // true
```

Boş arayüz değişkenini `Gonder`'a geçirirsen ne olur? Dene ve not al.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Java/C# gibi `implements` anahtar kelimesi aramak | Go'da yok; metodları yazman yeterli |
| Dev arayüzler tanımlamak (10+ metod) | Küçük arayüzler birleşir; tek sorumluluk |
| Value/pointer receiver karışıklığı | Pointer metod → sadece `*T` arayüzü karşılar |
| nil arayüz ile nil pointer karıştırmak | `(Sekil)(*Daire)(nil)` nil değildir ama panik yapabilir |
| Arayüzü concrete tipe bağımlı yazmak | Tüketici tarafında tanımla: "ihtiyacım olan metodlar" |

---

## 6. Mini Quiz

**S1:** Go'da bir tip arayüzü nasıl "implement eder"?

**S2:** `func (s *Sayac) Arttir()` varsa `Sayac{}` değeri `Degistirilebilir` arayüzüne atanabilir mi?

**S3:** Arayüz neden test ve mock için güçlüdür?

**S4:** `var s Sekil = nil` ile `var d *Daire; var s Sekil = d` arasındaki fark nedir?

**S5:** "Accept interfaces, return structs" ne anlama gelir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Gerekli metodları tanımlayarak — açık bildirim gerekmez (implicit).

**C2:** Hayır. Pointer receiver metodları sadece `*Sayac` karşılar; `&Sayac{}` gerekir.

**C3:** Fonksiyon arayüz bekler; testte sahte implementasyon geçebilirsin, gerçek DB gerekmez.

**C4:** İlki tamamen nil arayüz. İkincisinde arayüz nil değildir (tip `*Daire`) ama iç değer nil pointer'dır.

**C5:** Fonksiyon parametrelerinde arayüz kabul et (esneklik), dönüşte concrete struct ver (netlik).

</details>

---

## 7. Ödev

**Görev:** `Logger` arayüzü tanımla:

```go
type Logger interface {
	Log(seviye, mesaj string)
}
```

`ConsoleLogger` ve `FileLogger` implement et. `RunService(l Logger)` fonksiyonu her iki logger ile çalışsın.

**Başarı kriteri:** Üçüncü bir `NoOpLogger` (hiçbir şey yapmayan) ekle; test ortamında sessiz log için kullanılabildiğini göster.

---

## Sonraki Ders

→ [Ders 1.3.3 — Boş arayüz: `any` / `interface{}`](03-03-bos-arayuz-any-interface.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
