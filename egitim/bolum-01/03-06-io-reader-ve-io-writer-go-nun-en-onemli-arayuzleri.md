# Ders 1.3.6 — `io.Reader` ve `io.Writer` — Go'nun En Önemli Arayüzleri

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.3.5 — Tip switch](03-05-tip-switch-switch-v-x-type.md)

---

## 1. Bu Nedir?

Go'nun I/O (girdi/çıktı) dünyası iki küçük arayüze dayanır:

```go
// io paketi
type Reader interface {
	Read(p []byte) (n int, err error)
}

type Writer interface {
	Write(p []byte) (n int, err error)
}
```

**Reader** = veri **okur** (dosya, ağ, string, buffer).  
**Writer** = veri **yazar** (dosya, HTTP yanıt, ekran, buffer).

Günlük hayattan örnek:

> **Reader** = musluk — su (byte) akar, sen kabı doldurursun.  
> **Writer** = drenaj — sen suyu (byte) gönderirsin, o taşır.  
> Musluk ve drenajın markası fark etmez; bağlantı standarttır.

```
io.Reader  →  Read([]byte)  →  dosya, net.Conn, strings.Reader
io.Writer  →  Write([]byte) →  os.Stdout, http.ResponseWriter, bytes.Buffer
io.Copy    →  Reader → Writer  →  veri aktarımı
```

---

## 2. Neden Lazım?

Neredeyse **her I/O işlemi** bu arayüzleri kullanır:

| Kaynak/Hedef | Reader/Writer implementasyonu |
|--------------|----------------------------|
| Dosya okuma | `os.File` (Read + Write) |
| HTTP istek gövdesi | `http.Request.Body` → `io.Reader` |
| HTTP yanıt | `http.ResponseWriter` → `io.Writer` |
| Fiber handler | `c.Request().BodyStream()` |
| String'den okuma | `strings.NewReader(s)` |
| Bellek buffer | `bytes.Buffer` |
| Sıkıştırma | `gzip.Reader`, `gzip.Writer` |
| JSON encode | `json.NewEncoder(w)` — `w` Writer olmalı |

Tek `io.Copy(dst, src)` ile dosyadan ağa, string'den dosyaya kopyalarsın — concrete tip önemli değil.

---

## 3. Nasıl Yapılır?

### io.Reader — temel okuma

```go
package main

import (
	"fmt"
	"io"
	"strings"
)

func main() {
	kaynak := strings.NewReader("Merhaba Go!")
	buf := make([]byte, 4)

	n, err := kaynak.Read(buf)
	fmt.Printf("Okunan: %q (%d byte)\n", buf[:n], n)

	n, err = kaynak.Read(buf)
	fmt.Printf("Devam: %q\n", buf[:n])
	// err == io.EOF → normal bitiş
	_ = err
}
```

### io.Writer — temel yazma

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	metin := "Fiber API\n"
	n, err := os.Stdout.Write([]byte(metin))
	fmt.Printf("\n%d byte yazıldı, hata: %v\n", n, err)
}
```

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
	written, err := io.Copy(os.Stdout, kaynak)
	fmt.Printf("\nToplam %d byte kopyalandı\n", written)
	_ = err
}
```

### bytes.Buffer — hem Reader hem Writer

```go
package main

import (
	"bytes"
	"io"
	"os"
)

func main() {
	var buf bytes.Buffer

	buf.WriteString("Satır 1\n")
	buf.WriteString("Satır 2\n")

	io.Copy(os.Stdout, &buf)
}
```

### Kendi Reader'ını yaz

```go
type SayacReader struct {
	kalan int
}

func (s *SayacReader) Read(p []byte) (int, error) {
	if s.kalan <= 0 {
		return 0, io.EOF
	}
	p[0] = 'X'
	s.kalan--
	return 1, nil
}

// Kullanım
r := &SayacReader{kalan: 3}
io.Copy(os.Stdout, r) // XXX
```

### HTTP handler örneği

```go
func handler(w http.ResponseWriter, r *http.Request) {
	// r.Body → io.Reader
	// w      → io.Writer
	body, _ := io.ReadAll(r.Body)
	w.Write([]byte("Aldım: " + string(body)))
}
```

Fiber'da benzer mantık: request body okuma, response yazma.

### io.EOF — hata değil, bitiş sinyali

```go
n, err := reader.Read(buf)
if err == io.EOF {
	// Normal — veri bitti
}
if err != nil && err != io.EOF {
	// Gerçek hata
}
```

---

## 4. Dene

### Adım 1: String'den stdout'a

`alistirmalar/ders-1-3-6` klasöründe:

```go
package main

import (
	"fmt"
	"io"
	"os"
	"strings"
)

func main() {
	src := strings.NewReader("Go ile io.Reader/Writer\n")
	n, err := io.Copy(os.Stdout, src)
	fmt.Printf("Kopyalanan: %d byte, hata: %v\n", n, err)
}
```

### Adım 2: Kendi Writer'ın

```go
type BuyukHarfWriter struct {
	hedef io.Writer
}

func (b *BuyukHarfWriter) Write(p []byte) (int, error) {
	upper := bytes.ToUpper(p)
	return b.hedef.Write(upper)
}
```

`BuyukHarfWriter`'ı `os.Stdout`'a sarmala, küçük harf yaz — büyük harf çıksın.

### Adım 3: io.ReadAll

```go
data, err := io.ReadAll(strings.NewReader("tamamını oku"))
fmt.Println(string(data))
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `Read` sonucunda sadece `err` kontrolü | `n` byte okundu; `err == io.EOF` ile birlikte veri gelebilir |
| `io.EOF`'u gerçek hata sanmak | EOF normal bitiş; işleme devam et |
| Body'yi kapatmamak | `r.Body.Close()` — kaynak sızıntısı |
| Buffer boyutunu yanlış kullanmak | `Read` her seferinde en fazla `len(p)` byte okur |
| Reader/Writer yerine concrete tip zorlamak | Arayüz kabul et — test ve esneklik için |

---

## 6. Mini Quiz

**S1:** `io.Reader` kaç metod tanımlar? Adı nedir?

**S2:** `io.Copy(dst, src)` ne yapar?

**S3:** `strings.NewReader("abc")` ne döndürür?

**S4:** HTTP handler'da `r.Body` hangi arayüzdür?

**S5:** `Read` `io.EOF` döndürdüğünde bu her zaman hata mıdır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Tek metod: `Read(p []byte) (n int, err error)`.

**C2:** `src` Reader'dan okuyup `dst` Writer'a yazar; kopyalanan byte sayısını döndürür.

**C3:** `io.Reader` implement eden bir değer — string'den okuma yapılabilir.

**C4:** `io.Reader` — istek gövdesini okumak için.

**C5:** Hayır — veri akışının normal sonu; son okumada veri + EOF birlikte gelebilir.

</details>

---

## 7. Ödev

**Görev:** `TeeReader` benzeri basit bir yapı yaz:

- `Read` çağrıldığında okunan byte'ları hem orijinal hedefe hem bir `bytes.Buffer`'a yaz
- `io.Copy` ile bir string kaynağını hem ekrana hem buffer'a kopyala
- Sonunda buffer içeriğini doğrula

**Başarı kriteri:** Ekran çıktısı ile buffer içeriği birebir aynı olsun.

---

## Sonraki Ders

→ [Ders 1.3.7 — `Stringer` arayüzü ve `fmt.Stringer`](03-07-stringer-arayuzu-ve-fmt-stringer.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
