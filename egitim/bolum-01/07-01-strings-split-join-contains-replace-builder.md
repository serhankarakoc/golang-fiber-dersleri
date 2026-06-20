# Ders 1.7.1 — `strings` — Split, Join, Contains, Replace, Builder

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.6.13 — Go 1.26 goroutine leak profili](06-13-go-1-26-goroutine-leak-profili-goexperiment-goroutineleakprofile.md)

---

## 1. Bu Nedir?

`strings` paketi, Go'da **metin (string) işlemlerini** yapar. String'ler değiştirilemez (immutable) — her işlem yeni bir string üretir.

Günlük hayattan örnek:

> Bir cümleyi kelimelere ayırmak, kelimeleri birleştirmek, içinde "hata" geçiyor mu bakmak — bunların hepsi `strings` paketinin işi.  
> **Builder** ise uzun metinleri parça parça birleştirirken gereksiz kopyalamayı önleyen verimli bir inşaatçıdır.

```
"ali,veli,ayşe"  →  strings.Split  →  ["ali", "veli", "ayşe"]
["go", "fiber"]  →  strings.Join   →  "go,fiber"
"Merhaba Dünya"  →  strings.Contains → true/false
```

---

## 2. Neden Lazım?

Web API'lerinde string işlemleri her yerde:

| Senaryo | `strings` fonksiyonu |
|---------|---------------------|
| URL path parçalama | `Split`, `Trim` |
| CSV benzeri veri | `Split`, `Join` |
| Arama / filtre | `Contains`, `HasPrefix` |
| Kullanıcı girdisi temizleme | `TrimSpace`, `Replace` |
| HTML/JSON yanıtı oluşturma | `Builder` |
| E-posta doğrulama (basit) | `Contains`, `HasSuffix` |

Fiber handler'larında query parametreleri, header değerleri ve path segmentleri hep string olarak gelir.

---

## 3. Nasıl Yapılır?

### strings.Split — ayırma

```go
package main

import (
	"fmt"
	"strings"
)

func main() {
	etiketler := "go,fiber,api,rest"
	parcalar := strings.Split(etiketler, ",")
	fmt.Println(parcalar) // [go fiber api rest]

	// Boş parçaları da al
	bosluklu := "a,,b"
	fmt.Println(strings.Split(bosluklu, ",")) // [a  b]

	// En fazla n parça
	fmt.Println(strings.SplitN("a:b:c:d", ":", 2)) // [a b:c:d]
}
```

### strings.Join — birleştirme

```go
package main

import (
	"fmt"
	"strings"
)

func main() {
	kelimeler := []string{"Merhaba", "Go", "Dünyası"}
	cumle := strings.Join(kelimeler, " ")
	fmt.Println(cumle) // Merhaba Go Dünyası

	yol := strings.Join([]string{"api", "v1", "users"}, "/")
	fmt.Println(yol) // api/v1/users
}
```

### strings.Contains, HasPrefix, HasSuffix

```go
package main

import (
	"fmt"
	"strings"
)

func main() {
	url := "https://api.example.com/users"

	fmt.Println(strings.Contains(url, "api"))       // true
	fmt.Println(strings.HasPrefix(url, "https://")) // true
	fmt.Println(strings.HasSuffix(url, "/users"))   // true
	fmt.Println(strings.Contains(url, "admin"))     // false
}
```

### strings.Replace ve ReplaceAll

```go
package main

import (
	"fmt"
	"strings"
)

func main() {
	log := "ERROR: bağlantı hatası ERROR: timeout"

	// İlk eşleşmeyi değiştir
	fmt.Println(strings.Replace(log, "ERROR", "WARN", 1))

	// Tümünü değiştir
	fmt.Println(strings.ReplaceAll(log, "ERROR", "WARN"))

	// Büyük/küçük harf duyarsız
	fmt.Println(strings.EqualFold("Go", "go")) // true
}
```

### strings.Builder — verimli birleştirme

```go
package main

import (
	"fmt"
	"strings"
)

func main() {
	var b strings.Builder
	b.WriteString("Kullanıcı: ")
	b.WriteString("Serhan")
	b.WriteByte('\n')
	b.WriteString("Durum: aktif")

	fmt.Println(b.String())
	fmt.Println("Uzunluk:", b.Len())
}
```

`+` ile birleştirme kısa metinlerde sorun değil; döngüde veya çok parçada `Builder` çok daha verimli.

### strings.TrimSpace ve Trim

```go
package main

import (
	"fmt"
	"strings"
)

func main() {
	girdi := "  merhaba dünya  \n"
	fmt.Printf("%q\n", strings.TrimSpace(girdi)) // "merhaba dünya"

	// Belirli karakterleri kes
	fmt.Println(strings.Trim("...merhaba...", ".")) // merhaba
}
```

---

## 4. Dene

### Adım 1: E-posta domain çıkar

`alistirmalar/ders-1-7-1` klasöründe:

```go
package main

import (
	"fmt"
	"strings"
)

func main() {
	email := "serhan@example.com"
	parcalar := strings.Split(email, "@")
	if len(parcalar) == 2 {
		fmt.Println("Domain:", parcalar[1])
	}
}
```

### Adım 2: Slug oluştur

```go
baslik := "Go ile Fiber API Geliştirme"
slug := strings.ToLower(strings.ReplaceAll(baslik, " ", "-"))
fmt.Println(slug)
```

### Adım 3: Builder ile SQL benzeri sorgu

```go
var q strings.Builder
q.WriteString("SELECT * FROM users WHERE ")
q.WriteString("status = 'aktif'")
q.WriteString(" AND role = 'admin'")
fmt.Println(q.String())
```

Çalıştır: `go run main.go`

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `strings` ile string'i değiştirmeye çalışmak | String immutable; her fonksiyon yeni string döndürür |
| Döngüde `s = s + parca` | Bellek israfı; `strings.Builder` kullan |
| `Split(s, "")` ile karakter dizisi beklemek | Boş separator her UTF-8 kod noktasını ayırır; farklı davranır |
| `Contains` ile tam eşleşme sanmak | Alt string arar; `"go"` → `"golang"` içinde true |
| Türkçe karakterlerde `ToLower` yeterli sanmak | Unicode için `strings.ToLower` yeterli; özel kurallar için `golang.org/x/text` gerekebilir |

---

## 6. Mini Quiz

**S1:** `strings.Split("a:b:c", ":")` ne döndürür?

**S2:** `strings.Join` ile `strings.Split` arasındaki ilişki nedir?

**S3:** Döngüde 1000 kez string birleştirirken neden `Builder` tercih edilir?

**S4:** `strings.Contains("Merhaba", "mer")` sonucu nedir? Neden?

**S5:** `strings.ReplaceAll("aaa", "a", "b")` ne üretir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `[]string{"a", "b", "c"}`.

**C2:** `Join`, `Split`'in tersi — dilimleri ayırıcı ile birleştirir.

**C3:** `+` her seferinde yeni string kopyalar; `Builder` tek buffer'da büyür, O(n²) yerine O(n).

**C4:** `false` — `Contains` büyük/küçük harf duyarlıdır.

**C5:** `"bbb"`.

</details>

---

## 7. Ödev

**Görev:** Basit bir log satırı ayrıştırıcı yaz:

- Girdi: `"2026-06-20 ERROR kullanici=serhan mesaj=timeout"`
- `strings.Split` veya `strings.Fields` ile parçala
- `strings.Contains` ile seviye `ERROR` mu kontrol et
- `strings.Builder` ile `"[ERROR] timeout (kullanici: serhan)"` formatında çıktı üret

**Başarı kriteri:** Farklı 3 log satırı için doğru ayrıştırma ve formatlanmış çıktı.

---

## Sonraki Ders

→ [Ders 1.7.2 — `strconv` — string ↔ sayı dönüşümü](07-02-strconv-string-sayi-donusumu.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
