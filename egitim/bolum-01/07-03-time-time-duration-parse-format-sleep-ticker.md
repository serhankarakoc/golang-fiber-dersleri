# Ders 1.7.3 — `time` — Time, Duration, Parse, Format, Sleep, Ticker

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.7.2 — strconv](07-02-strconv-string-sayi-donusumu.md)

---

## 1. Bu Nedir?

`time` paketi Go'da **zaman ve süre** işlemlerini yönetir. İki temel tip:

- **`time.Time`** — belirli bir an (2026-06-20 14:30:00)
- **`time.Duration`** — süre aralığı (5 saniye, 2 saat)

Günlük hayattan örnek:

> **Time** = takvimdeki bir nokta (doğum günün).  
> **Duration** = iki nokta arası mesafe (doğum gününe 30 gün kaldı).  
> **Sleep** = alarm kurup beklemek. **Ticker** = her 5 dakikada bir çalan tekrarlayan alarm.

```
time.Now()           →  şu an
time.Parse(layout)   →  string → Time
t.Format(layout)     →  Time → string
time.Sleep(d)        →  bekle
time.NewTicker(d)    →  periyodik sinyal
```

---

## 2. Neden Lazım?

| Senaryo | `time` kullanımı |
|---------|-----------------|
| JWT süre sonu | `time.Now().Add(24 * time.Hour)` |
| API rate limit | `Sleep`, `Ticker` |
| Log zaman damgası | `Format("2006-01-02 15:04:05")` |
| Veritabanı kayıt tarihi | `Parse`, `Time` |
| Context timeout | `time.After`, `Duration` |
| Cache TTL | `Since`, `Until` |

Fiber middleware'lerinde istek süresi ölçümü `time.Since(baslangic)` ile yapılır.

---

## 3. Nasıl Yapılır?

### time.Now ve time.Since

```go
package main

import (
	"fmt"
	"time"
)

func main() {
	baslangic := time.Now()
	time.Sleep(100 * time.Millisecond)
	gecen := time.Since(baslangic)
	fmt.Printf("Geçen süre: %v\n", gecen)
}
```

### time.Duration sabitleri

```go
package main

import (
	"fmt"
	"time"
)

func main() {
	fmt.Println(time.Second)        // 1s
	fmt.Println(5 * time.Minute)    // 5m0s
	fmt.Println(2*time.Hour + 30*time.Minute) // 2h30m0s

	// String'den duration
	d, err := time.ParseDuration("1h30m")
	if err != nil {
		panic(err)
	}
	fmt.Println(d) // 1h30m0s
}
```

### time.Format — referans zamanı

Go'da format **sabit referans tarih** kullanır: `Mon Jan 2 15:04:05 MST 2006`

```go
package main

import (
	"fmt"
	"time"
)

func main() {
	simdi := time.Now()

	fmt.Println(simdi.Format("2006-01-02"))           // 2026-06-20
	fmt.Println(simdi.Format("15:04:05"))               // 14:30:00
	fmt.Println(simdi.Format("02.01.2006 15:04"))     // 20.06.2026 14:30
	fmt.Println(simdi.Format(time.RFC3339))           // ISO 8601
}
```

**Kural:** Layout'taki rakamlar referans tarihtir — `01` ay, `02` gün, `2006` yıl.

### time.Parse — string'den Time

```go
package main

import (
	"fmt"
	"time"
)

func main() {
	metin := "2026-06-20T14:30:00Z"
	t, err := time.Parse(time.RFC3339, metin)
	if err != nil {
		panic(err)
	}
	fmt.Println(t)
	fmt.Println(t.Location()) // UTC

	// Türkiye saati
	tr, _ := time.LoadLocation("Europe/Istanbul")
	yerel := t.In(tr)
	fmt.Println(yerel.Format("15:04 MST"))
}
```

### time.Add ve time.Sub

```go
package main

import (
	"fmt"
	"time"
)

func main() {
	kayit := time.Date(2026, 6, 20, 10, 0, 0, 0, time.UTC)
	sonKullanma := kayit.Add(30 * 24 * time.Hour)
	fmt.Println("Son kullanma:", sonKullanma.Format("2006-01-02"))

	kalan := time.Until(sonKullanma)
	fmt.Printf("Kalan: %.0f gün\n", kalan.Hours()/24)
}
```

### time.Sleep

```go
package main

import (
	"fmt"
	"time"
)

func main() {
	fmt.Println("Başladı")
	time.Sleep(2 * time.Second)
	fmt.Println("2 saniye sonra")
}
```

### time.NewTicker — periyodik işlem

```go
package main

import (
	"fmt"
	"time"
)

func main() {
	ticker := time.NewTicker(500 * time.Millisecond)
	defer ticker.Stop()

	sayac := 0
	for t := range ticker.C {
		sayac++
		fmt.Println("Tick:", t.Format("15:04:05.000"))
		if sayac >= 3 {
			break
		}
	}
}
```

### time.After — tek seferlik gecikme (channel)

```go
package main

import (
	"fmt"
	"time"
)

func main() {
	select {
	case <-time.After(1 * time.Second):
		fmt.Println("1 saniye doldu")
	}
}
```

---

## 4. Dene

### Adım 1: İstek süresi ölçümü

`alistirmalar/ders-1-7-3` klasöründe:

```go
package main

import (
	"fmt"
	"time"
)

func yavasIslem() {
	time.Sleep(150 * time.Millisecond)
}

func main() {
	basla := time.Now()
	yavasIslem()
	fmt.Printf("İşlem süresi: %v\n", time.Since(basla))
}
```

### Adım 2: Tarih parse ve format

```go
girdi := "20/06/2026"
t, err := time.Parse("02/01/2006", girdi)
if err != nil {
	panic(err)
}
fmt.Println(t.Format("2006-01-02")) // ISO format
```

### Adım 3: Ticker ile heartbeat

3 kez "sunucu canlı" yazdıran ticker yaz; sonra `Stop()` çağır.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Format layout'u karıştırmak | `01-02-2006` değil `2006-01-02` — referans tarihi ezberle |
| `time.Parse` ile timezone yok saymak | `Z` UTC; yerel için `LoadLocation` + `In` |
| Ticker'ı `Stop()` etmemek | Goroutine sızıntısı; `defer ticker.Stop()` |
| `Duration` ile `Time` karıştırmak | `Add` Time alır; `Sleep` Duration alır |
| Nanosaniye ile millisaniye karıştıklığı | `time.Millisecond` = 1e6 nanosaniye |

---

## 6. Mini Quiz

**S1:** Go format referans tarihi nedir?

**S2:** `time.ParseDuration("1.5s")` geçerli mi?

**S3:** `time.Since(t)` ne döndürür?

**S4:** `time.NewTicker` ile `time.After` arasındaki fark nedir?

**S5:** `time.Now().Add(-24 * time.Hour)` ne anlama gelir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `Mon Jan 2 15:04:05 MST 2006` (veya `01/02 03:04:05PM '06 -0700`).

**C2:** Evet — `1.5s` = 1500ms.

**C3:** `t` anından şimdiye kadar geçen `Duration`.

**C4:** Ticker tekrarlayan sinyal; After tek seferlik channel.

**C5:** 24 saat önceki zaman.

</details>

---

## 7. Ödev

**Görev:** Basit oturum süresi kontrolü:

- `olusturma` zamanı `time.Now()` ile kaydet
- `time.Since(olusturma) > 30*time.Minute` ise "oturum süresi doldu" yaz
- Aksi halde kalan dakikayı hesapla ve göster

**Başarı kriteri:** `Sleep` ile simüle edilmiş 31 dakikalık oturumda süre doldu mesajı.

---

## Sonraki Ders

→ [Ders 1.7.4 — `os` — dosya, ortam değişkeni, Getenv, Exit](07-04-os-dosya-ortam-degiskeni-getenv-exit.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
