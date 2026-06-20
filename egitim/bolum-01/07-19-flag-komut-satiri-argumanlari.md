# Ders 1.7.19 — `flag` — Komut Satırı Argümanları

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.7.18 — embed](07-18-embed-dosyalari-binary-ye-gomme.md)

---

## 1. Bu Nedir?

`flag` paketi Go programlarına **komut satırı argümanları** (CLI flags) tanımlamayı sağlar.

```bash
./uygulama -port=8080 -debug -config=app.yaml
```

Günlük hayattan örnek:

> Program = otomat.  
> **Flag** = otomatın düğmeleri: `-port` hangi bardaktan, `-debug` ekstra log, `-config` hangi tarif.

```
os.Args     →  ham argümanlar ["./uygulama", "-port=8080"]
flag paketi →  parse + tip güvenli değişkenler
```

---

## 2. Neden Lazım?

| Senaryo | flag |
|---------|------|
| Sunucu portu | `-port=3000` |
| Debug modu | `-debug` |
| Config dosya yolu | `-config=app.yaml` |
| Verbose log | `-v` |
| CLI aracı | Alt komutlar + flag |

`os.Getenv` ortam değişkeni; `flag` komut satırı — ikisi birlikte kullanılır.

---

## 3. Nasıl Yapılır?

### Temel flag tanımlama

```go
package main

import (
	"flag"
	"fmt"
)

func main() {
	port := flag.Int("port", 3000, "dinleme portu")
	debug := flag.Bool("debug", false, "debug modu")
	host := flag.String("host", "localhost", "sunucu adresi")

	flag.Parse()

	fmt.Printf("http://%s:%d (debug=%v)\n", *host, *port, *debug)
}
```

Çalıştır:

```bash
go run main.go -port=8080 -debug
```

### flag.StringVar — mevcut değişkene bağlama

```go
package main

import (
	"flag"
	"fmt"
)

func main() {
	var config string
	var port int

	flag.StringVar(&config, "config", "config.yaml", "config dosyası")
	flag.IntVar(&port, "port", 3000, "port numarası")
	flag.Parse()

	fmt.Println("Config:", config, "Port:", port)
}
```

### Kısa flag isimleri

```go
package main

import (
	"flag"
	"fmt"
)

func main() {
	verbose := flag.Bool("v", false, "ayrıntılı çıktı")
	flag.Parse()

	if *verbose {
		fmt.Println("Ayrıntılı mod aktif")
	}
}
```

### flag.Parse ve os.Args

```go
package main

import (
	"flag"
	"fmt"
	"os"
)

func main() {
	flag.Parse()

	// Flag'ler parse edildikten sonra kalan argümanlar
	args := flag.Args()
	fmt.Println("Kalan argümanlar:", args)

	if flag.NArg() > 0 {
		fmt.Println("İlk argüman:", flag.Arg(0))
	}

	fmt.Println("Tüm os.Args:", os.Args)
}
```

```bash
go run main.go -port=8080 dosya1.txt dosya2.txt
# Kalan: [dosya1.txt dosya2.txt]
```

### flag.Usage — özel yardım mesajı

```go
package main

import (
	"flag"
	"fmt"
	"os"
)

func main() {
	flag.Usage = func() {
		fmt.Fprintf(os.Stderr, "Kullanım: %s [seçenekler] <dosya>\n", os.Args[0])
		fmt.Fprintln(os.Stderr, "Seçenekler:")
		flag.PrintDefaults()
	}

	port := flag.Int("port", 3000, "dinleme portu")
	flag.Parse()
	_ = port
}
```

```bash
go run main.go -h
```

### flag.Duration ve flag.Var

```go
package main

import (
	"flag"
	"fmt"
	"time"
)

func main() {
	timeout := flag.Duration("timeout", 30*time.Second, "istek timeout süresi")
	flag.Parse()

	fmt.Println("Timeout:", *timeout)
}
```

### Alt komut deseni (flag ile)

```go
package main

import (
	"flag"
	"fmt"
	"os"
)

func main() {
	if len(os.Args) < 2 {
		fmt.Println("Kullanım: uygulama <serve|migrate>")
		os.Exit(1)
	}

	switch os.Args[1] {
	case "serve":
		serveCmd := flag.NewFlagSet("serve", flag.ExitOnError)
		port := serveCmd.Int("port", 3000, "port")
		serveCmd.Parse(os.Args[2:])
		fmt.Printf("Sunucu :%d'de başlıyor\n", *port)

	case "migrate":
		fmt.Println("Migration çalışıyor...")

	default:
		fmt.Println("Bilinmeyen komut:", os.Args[1])
	}
}
```

---

## 4. Dene

### Adım 1: Sunucu flag'leri

`alistirmalar/ders-1-7-19` klasöründe:

```go
package main

import (
	"flag"
	"fmt"
)

func main() {
	port := flag.Int("port", 3000, "dinleme portu")
	env := flag.String("env", "development", "ortam (development/production)")
	flag.Parse()

	fmt.Printf("Ortam: %s, Port: %d\n", *env, *port)
}
```

Test:

```powershell
go run main.go -port=8080 -env=production
```

### Adım 2: -h yardım

`-h` ile Usage çıktısını gör.

### Adım 3: Kalan argümanlar

`go run main.go -port=3000 file1.txt` — `flag.Args()` ile dosya adını al.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `flag.Parse()` çağırmamak | Flag'ler parse edilmez, varsayılan kalır |
| `Parse` sonrası flag okumak | `Parse` öncesi pointer değerleri varsayılan |
| Her flag için `os.Args` parse | `flag` paketi kullan |
| `-port 8080` vs `-port=8080` | İkisi de çalışır; tek tire ile birleşik de olur |
| Bool flag'e `=false` vermek | `-debug=false` çalışır; sadece `-debug` = true |

---

## 6. Mini Quiz

**S1:** `flag.Int("port", 3000, "açıklama")` ne döndürür?

**S2:** `flag.Parse()` ne zaman çağrılmalı?

**S3:** `flag.Args()` ne döndürür?

**S4:** `-h` veya `-help` ne yapar?

**S5:** `flag` ile `os.Getenv` ne zaman hangisi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `*int` pointer — varsayılan 3000.

**C2:** Tüm flag tanımlarından sonra, değerler okunmadan önce.

**C3:** Parse sonrası kalan positional argümanlar.

**C4:** Usage fonksiyonunu çağırır ve çıkar (varsayılan: flag listesi).

**C5:** `flag` = CLI argümanı; `Getenv` = ortam değişkeni. İkisi farklı kaynak.

</details>

---

## 7. Ödev

**Görev:** CLI sunucu başlatıcı:

- `-port` (int, varsayılan 3000)
- `-host` (string, varsayılan "0.0.0.0")
- `-debug` (bool)
- `-config` (string, varsayılan "config.yaml")
- Özel `Usage` fonksiyonu
- Parse sonrası tüm değerleri özetle
- `debug=true` ise ek bilgi yazdır

**Başarı kriteri:** `-h` yardım, farklı flag kombinasyonları doğru parse edilsin.

---

## Sonraki Ders

→ [Ders 1.7.20 — `math/rand/v2` — rastgele sayı (Go 1.22+)](07-20-math-rand-v2-rastgele-sayi-go-1-22.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
