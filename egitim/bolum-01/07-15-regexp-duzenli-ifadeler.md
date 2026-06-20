# Ders 1.7.15 — `regexp` — Düzenli İfadeler

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.7.14 — html/template](07-14-html-template-ve-text-template-xss-guvenli-sablon.md)

---

## 1. Bu Nedir?

`regexp` paketi **düzenli ifadeler (regular expressions)** ile metin arama, eşleştirme ve değiştirme yapar. Go **RE2** motorunu kullanır — hızlı ve güvenli, ama bazı gelişmiş özellikler (backreference, lookahead) yoktur.

Günlük hayattan örnek:

> Regex = akıllı arama filtresi.  
> "İçinde @ olan ve .com ile biten" = e-posta benzeri desen.  
> `^[a-z]+@\w+\.com$` = kural kitabı.

```
\d+       → bir veya daha fazla rakam
[a-zA-Z]+ → harf dizisi
^...$     → baştan sona tam eşleşme
(...)     → yakalama grubu
```

---

## 2. Neden Lazım?

| Senaryo | Regex |
|---------|-------|
| E-posta / telefon doğrulama | `MatchString` |
| Log satırı ayrıştırma | `FindStringSubmatch` |
| URL/path temizleme | `ReplaceAllString` |
| Dosya adı filtresi | `Match`, `Compile` |
| Input sanitization | `MustCompile` + validate |

Basit kontrollerde `strings` yeterli; karmaşık desenlerde `regexp` devreye girer.

---

## 3. Nasıl Yapılır?

### regexp.MatchString — hızlı kontrol

```go
package main

import (
	"fmt"
	"regexp"
)

func main() {
	email := "serhan@example.com"
	pattern := `@`

	eslesme, _ := regexp.MatchString(pattern, email)
	fmt.Println("Email formatı (@ var):", eslesme) // true
}
```

### regexp.Compile ve MustCompile

```go
package main

import (
	"fmt"
	"regexp"
)

func main() {
	// Hata döndürür
	re, err := regexp.Compile(`^\d{3}-\d{4}$`)
	if err != nil {
		panic(err)
	}
	fmt.Println(re.MatchString("555-1234")) // true

	// Hata varsa panic — sabit pattern için
	telefon := regexp.MustCompile(`^\+90\d{10}$`)
	fmt.Println(telefon.MatchString("+905551234567")) // true
}
```

### FindString ve FindAllString

```go
package main

import (
	"fmt"
	"regexp"
)

func main() {
	log := "2026-06-20 ERROR kullanici=serhan ip=192.168.1.1"
	re := regexp.MustCompile(`\d{4}-\d{2}-\d{2}`)

	fmt.Println(re.FindString(log))              // 2026-06-20
	fmt.Println(re.FindAllString(log, -1))     // tüm eşleşmeler
}
```

### Submatch — yakalama grupları

```go
package main

import (
	"fmt"
	"regexp"
)

func main() {
	log := "ip=192.168.1.1 port=8080"
	re := regexp.MustCompile(`ip=(\d+\.\d+\.\d+\.\d+) port=(\d+)`)

	sonuc := re.FindStringSubmatch(log)
	// [0]=tam, [1]=ip, [2]=port
	fmt.Println("IP:", sonuc[1])   // 192.168.1.1
	fmt.Println("Port:", sonuc[2]) // 8080
}
```

### ReplaceAllString

```go
package main

import (
	"fmt"
	"regexp"
)

func main() {
	metin := "Telefon: 0555-123-4567 ve 0555-987-6543"
	re := regexp.MustCompile(`\d{4}-\d{3}-\d{4}`)

	temiz := re.ReplaceAllString(metin, "[GİZLİ]")
	fmt.Println(temiz)
}
```

### ReplaceAllStringFunc — dinamik değiştirme

```go
package main

import (
	"fmt"
	"regexp"
	"strings"
)

func main() {
	re := regexp.MustCompile(`\b\w+\b`)
	sonuc := re.ReplaceAllStringFunc("merhaba dünya", strings.ToUpper)
	fmt.Println(sonuc) // MERHABA DÜNYA
}
```

### Split ve FindAllStringSubmatch

```go
package main

import (
	"fmt"
	"regexp"
)

func main() {
	csv := "ali,veli,ayşe"
	parcalar := regexp.MustCompile(`,`).Split(csv, -1)
	fmt.Println(parcalar)

	loglar := []string{
		"ERROR timeout",
		"INFO ok",
		"ERROR fail",
	}
	re := regexp.MustCompile(`^(ERROR|INFO) (.+)$`)
	for _, log := range loglar {
		if m := re.FindStringSubmatch(log); m != nil {
			fmt.Printf("[%s] %s\n", m[1], m[2])
		}
	}
}
```

### E-posta doğrulama (basit)

```go
package main

import (
	"fmt"
	"regexp"
)

var emailRe = regexp.MustCompile(`^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$`)

func emailGecerli(email string) bool {
	return emailRe.MatchString(email)
}

func main() {
	fmt.Println(emailGecerli("serhan@example.com")) // true
	fmt.Println(emailGecerli("gecersiz"))            // false
}
```

---

## 4. Dene

### Adım 1: Log ayrıştırıcı

`alistirmalar/ders-1-7-15` klasöründe:

```go
package main

import (
	"fmt"
	"regexp"
)

func main() {
	log := "2026-06-20T14:30:00 ERROR db=postgres mesaj=connection timeout"
	re := regexp.MustCompile(`^(\S+)\s+(ERROR|INFO|WARN)\s+db=(\S+)\s+mesaj=(.+)$`)

	m := re.FindStringSubmatch(log)
	if m != nil {
		fmt.Printf("Zaman: %s\nSeviye: %s\nDB: %s\nMesaj: %s\n", m[1], m[2], m[3], m[4])
	}
}
```

### Adım 2: Hassas veri maskeleme

Kredi kartı benzeri `\d{4}-\d{4}-\d{4}-\d{4}` desenini `[MASKELİ]` ile değiştir.

### Adım 3: Slug doğrulama

`^[a-z0-9]+(-[a-z0-9]+)*$` ile URL slug formatını kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Her şey için regex | Basit işlerde `strings` daha okunabilir |
| Compile'i döngüde çağırmak | `MustCompile`'ı paket seviyesinde bir kez yap |
| RE2'de lookahead kullanmak | Go desteklemez; alternatif mantık yaz |
| `.*` ile açgözlü eşleşme | RE2 açgözlü değil ama yine de dikkatli ol |
| Türkçe karakterlerde `\w` | `\w` = `[0-9A-Za-z_]` — Türkçe harf dahil değil |

---

## 6. Mini Quiz

**S1:** Go hangi regex motorunu kullanır?

**S2:** `FindStringSubmatch` ne döndürür?

**S3:** `regexp.MustCompile` ne zaman panic yapar?

**S4:** `\d+` ne ile eşleşir?

**S5:** `ReplaceAllString` orijinal string'i değiştirir mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** RE2 — hızlı, güvenli, lookahead/backreference yok.

**C2:** `[]string` — [0] tam eşleşme, [1..n] yakalama grupları.

**C3:** Geçersiz regex pattern'de.

**C4:** Bir veya daha fazla rakam.

**C5:** Hayır — yeni string döndürür (string immutable).

</details>

---

## 7. Ödev

**Görev:** Log analiz regex aracı:

- Çok satırlı log string'i
- Regex ile ERROR satırlarını bul (`FindAllStringSubmatch`)
- Her ERROR'dan `zaman`, `mesaj` çıkar
- IP adreslerini `ReplaceAllString` ile maskele
- Sonuçları yazdır

**Başarı kriteri:** 5 satırlık örnek logda doğru ERROR sayısı ve maskeleme.

---

## Sonraki Ders

→ [Ders 1.7.16 — `sort` ve `slices` — modern sıralama](07-16-sort-slices-paketi-ile-modern-siralama.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
