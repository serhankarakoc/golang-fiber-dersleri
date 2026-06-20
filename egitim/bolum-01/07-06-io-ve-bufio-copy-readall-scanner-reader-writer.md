# Ders 1.7.6 — `io` ve `bufio` — Copy, ReadAll, Scanner, Reader, Writer

🟡 **Seviye:** Orta  
**Süre:** ~45 dakika  
**Ön koşul:** [Ders 1.7.5 — path/filepath](07-05-path-filepath-platform-bagimsiz-yol-islemleri.md)

---

## 1. Bu Nedir?

**`io`** paketi veri akışının temel arayüzlerini tanımlar; **`bufio`** bu akışların üzerine **tampon (buffer)** koyarak satır satır veya parça parça okumayı kolaylaştırır.

```go
type Reader interface { Read(p []byte) (n int, err error) }
type Writer interface { Write(p []byte) (n int, err error) }
```

Günlük hayattan örnek:

> **io.Reader** = musluk — su (byte) akar.  
> **io.Writer** = drenaj — sen su gönderirsin.  
> **bufio.Scanner** = bardaktan bardak içmek — satır satır okursun, hepsini bir anda yutmazsın.

```
Dosya → io.Reader → io.Copy → io.Writer → Ekran
Dosya → bufio.Scanner → satır satır işle
```

---

## 2. Neden Lazım?

| Senaryo | Paket |
|---------|-------|
| Dosyadan ekrana kopyalama | `io.Copy` |
| HTTP body okuma | `io.ReadAll` |
| Log dosyası satır satır | `bufio.Scanner` |
| Büyük dosya (bellek dostu) | `bufio.Reader` |
| Yazma performansı | `bufio.Writer` |
| String'den okuma | `strings.NewReader` → `io.Reader` |

Fiber'da `c.Request().BodyStream()` bir `io.Reader` döndürür.

---

## 3. Nasıl Yapılır?

### io.Copy — Reader'dan Writer'a

```go
package main

import (
	"io"
	"os"
	"strings"
)

func main() {
	kaynak := strings.NewReader("Bu metin stdout'a gidecek\n")
	yazilan, err := io.Copy(os.Stdout, kaynak)
	if err != nil {
		panic(err)
	}
	_ = yazilan
}
```

### io.ReadAll — tümünü oku

```go
package main

import (
	"fmt"
	"io"
	"strings"
)

func main() {
	kaynak := strings.NewReader(`{"durum":"ok","port":3000}`)
	data, err := io.ReadAll(kaynak)
	if err != nil {
		panic(err)
	}
	fmt.Println(string(data))
}
```

Büyük dosyalarda bellek tüketir — streaming tercih et.

### io.ReadCloser ve defer Close

```go
package main

import (
	"io"
	"os"
)

func main() {
	f, err := os.Open("config.txt")
	if err != nil {
		return
	}
	defer f.Close() // io.ReadCloser

	data, _ := io.ReadAll(f)
	_ = data
}
```

### bufio.Scanner — satır satır okuma

```go
package main

import (
	"bufio"
	"fmt"
	"strings"
)

func main() {
	girdi := "satir1\nsatir2\nsatir3\n"
	scanner := bufio.NewScanner(strings.NewReader(girdi))

	satirNo := 0
	for scanner.Scan() {
		satirNo++
		fmt.Printf("%d: %s\n", satirNo, scanner.Text())
	}
	if err := scanner.Err(); err != nil {
		panic(err)
	}
}
```

### Scanner ile boşlukla ayrılmış kelimeler

```go
package main

import (
	"bufio"
	"fmt"
	"strings"
)

func main() {
	scanner := bufio.NewScanner(strings.NewReader("go fiber api"))
	scanner.Split(bufio.ScanWords)
	for scanner.Scan() {
		fmt.Println(scanner.Text())
	}
}
```

### bufio.Reader — Peek ve ReadString

```go
package main

import (
	"bufio"
	"fmt"
	"strings"
)

func main() {
	reader := bufio.NewReader(strings.NewReader("Merhaba Dünya\nİkinci satır\n"))

	// Delimiter'a kadar oku
	satir, err := reader.ReadString('\n')
	if err != nil {
		panic(err)
	}
	fmt.Print(satir)

	// İlk byte'a bak (ilerlemeden)
	b, _ := reader.Peek(3)
	fmt.Println("Peek:", string(b))
}
```

### bufio.Writer — tamponlu yazma

```go
package main

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	w := bufio.NewWriter(os.Stdout)
	w.WriteString("Satır 1\n")
	w.WriteString("Satır 2\n")
	w.Flush() // tamponu boşalt — unutma!
	fmt.Println("Yazıldı")
}
```

### io.LimitReader — boyut sınırı

```go
package main

import (
	"fmt"
	"io"
	"strings"
)

func main() {
	kaynak := strings.NewReader("çok uzun bir metin burada")
	sinirli := io.LimitReader(kaynak, 5)
	data, _ := io.ReadAll(sinirli)
	fmt.Println(string(data)) // çok
}
```

---

## 4. Dene

### Adım 1: String'den stdout'a kopyala

`alistirmalar/ders-1-7-6` klasöründe:

```go
package main

import (
	"fmt"
	"io"
	"os"
	"strings"
)

func main() {
	src := strings.NewReader("Go ile io ve bufio\n")
	n, err := io.Copy(os.Stdout, src)
	fmt.Printf("\n%d byte kopyalandı, hata: %v\n", n, err)
}
```

### Adım 2: Çok satırlı metin say

```go
metin := "bir\niki\nüç\n"
scanner := bufio.NewScanner(strings.NewReader(metin))
sayac := 0
for scanner.Scan() {
	sayac++
}
fmt.Println("Satır sayısı:", sayac)
```

### Adım 3: bufio.Writer ile dosyaya yaz

`bufio.NewWriter` + `Flush` ile 100 satırlık log dosyası oluştur.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `io.EOF`'u gerçek hata sanmak | EOF normal bitiş sinyali |
| `Read` sonucunda sadece `err` kontrolü | `n > 0` iken de `err == io.EOF` gelebilir |
| `bufio.Writer` Flush unutmak | Veri tamponda kalır, dosyaya yazılmaz |
| Büyük dosyada `ReadAll` | Bellek patlar; `Scanner` veya `Copy` kullan |
| `Scanner` varsayılan satır limiti | Çok uzun satırda hata; `Buffer` ile artır |

---

## 6. Mini Quiz

**S1:** `io.Copy(dst, src)` ne döndürür?

**S2:** `bufio.Scanner`'ın varsayılan `Split` fonksiyonu nedir?

**S3:** `bufio.Writer.Flush()` neden gerekli?

**S4:** `strings.NewReader("abc")` hangi arayüzü implement eder?

**S5:** `io.LimitReader` ne işe yarar?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Kopyalanan byte sayısı (`int64`) ve hata.

**C2:** `ScanLines` — `\n` ile satır ayırır.

**C3:** Tampondaki veriyi gerçek Writer'a yazar; Flush olmadan yazılmaz.

**C4:** `io.Reader`.

**C5:** Reader'dan en fazla N byte okunmasını sınırlar.

</details>

---

## 7. Ödev

**Görev:** Basit log analiz aracı:

- Çok satırlı string'de `bufio.Scanner` ile dön
- `ERROR` içeren satırları say
- `io.WriteString` veya `bufio.Writer` ile hata satırlarını ayrı buffer'a yaz
- Sonuç: toplam satır, hata sayısı, hata listesi

**Başarı kriteri:** 10 satırlık örnek logda doğru sayım.

---

## Sonraki Ders

→ [Ders 1.7.7 — `bytes` — Buffer, Peek (Go 1.26)](07-07-bytes-buffer-peek-go-1-26.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
