# Ders 1.7.7 — `bytes` — Buffer, Peek (Go 1.26)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.7.6 — io ve bufio](07-06-io-ve-bufio-copy-readall-scanner-reader-writer.md)

---

## 1. Bu Nedir?

`bytes` paketi `strings` paketinin **byte dilimleri (`[]byte`)** için karşılığıdır. `bytes.Buffer` hem `io.Reader` hem `io.Writer` — bellekte veri biriktirmek için ideal.

Go 1.26 ile gelen **`Buffer.Peek(n)`** metodu, buffer'dan okuma pozisyonunu **ilerletmeden** sonraki n byte'a bakmanı sağlar.

Günlük hayattan örnek:

> **Buffer** = boş bir kutu; içine byte koyarsın, sonra okursun.  
> **Peek** = kutunun içine bakmadan kapağı aralayıp "sıradaki ne?" demek — henüz almıyorsun.

```
Write → Buffer → Read / Peek → protokol ayrıştırma
[]byte karşılaştırma, birleştirme, arama
```

---

## 2. Neden Lazım?

| Senaryo | `bytes` kullanımı |
|---------|------------------|
| HTTP header ayrıştırma | `Buffer`, `Peek` |
| JSON/XML ön kontrol | `HasPrefix`, `Peek` |
| Bellekte yanıt oluşturma | `Buffer` (Reader+Writer) |
| Binary protokol | `[]byte` işlemleri |
| `strings` yerine sıfır kopya | `[]byte` doğrudan |

`bytes.Buffer` testlerde ve middleware'lerde sahte HTTP yanıtı oluşturmak için sık kullanılır.

---

## 3. Nasıl Yapılır?

### bytes.Buffer — yaz ve oku

```go
package main

import (
	"bytes"
	"fmt"
)

func main() {
	var buf bytes.Buffer

	buf.WriteString("Merhaba ")
	buf.WriteString("Go!")
	buf.WriteByte('\n')

	fmt.Println(buf.String()) // Merhaba Go!
	fmt.Println("Uzunluk:", buf.Len())
}
```

### Buffer hem Reader hem Writer

```go
package main

import (
	"bytes"
	"fmt"
	"io"
)

func main() {
	var buf bytes.Buffer
	buf.WriteString("Fiber API yanıtı\n")

	// io.Copy ile oku
	data, _ := io.ReadAll(&buf)
	fmt.Print(string(data))
}
```

### bytes.Buffer.Peek — Go 1.26

```go
package main

import (
	"bytes"
	"fmt"
	"io"
)

func main() {
	buf := bytes.NewBufferString("HTTP/1.1 200 OK\r\nContent-Type: json")

	// Pozisyon ilerlemeden bak
	onEk, err := buf.Peek(4)
	if err != nil && err != io.EOF {
		panic(err)
	}
	fmt.Println("İlk 4 byte:", string(onEk)) // HTTP

	// Peek sonrası pozisyon değişmedi
	fmt.Println("Kalan uzunluk:", buf.Len()) // tüm string

	// Şimdi gerçekten oku
	satir, _ := buf.ReadString('\n')
	fmt.Println("Okunan:", satir)
}
```

**Dikkat:** `Peek` döndürdüğü dilim buffer'a alias — sonraki Read/Write'a kadar geçerli.

### bytes.Compare, Equal, HasPrefix

```go
package main

import (
	"bytes"
	"fmt"
)

func main() {
	a := []byte("GET /api/users")
	b := []byte("GET /api/posts")

	fmt.Println(bytes.HasPrefix(a, []byte("GET")))  // true
	fmt.Println(bytes.Equal(a, b))                   // false
	fmt.Println(bytes.Compare(a, b))                 // -1 (a < b alfabetik)
}
```

### bytes.Split ve bytes.Join

```go
package main

import (
	"bytes"
	"fmt"
)

func main() {
	veri := []byte("go,fiber,api")
	parcalar := bytes.Split(veri, []byte(","))
	fmt.Println(parcalar)

	birlesik := bytes.Join(parcalar, []byte("|"))
	fmt.Println(string(birlesik)) // go|fiber|api
}
```

### bytes.NewReader

```go
package main

import (
	"bytes"
	"fmt"
	"io"
)

func main() {
	veri := []byte("sabit byte verisi")
	reader := bytes.NewReader(veri)

	buf := make([]byte, 5)
	reader.Read(buf)
	fmt.Println(string(buf)) // sabit
}
```

### bytes.TrimSpace ve ReplaceAll

```go
package main

import (
	"bytes"
	"fmt"
)

func main() {
	girdi := []byte("  merhaba  \n")
	fmt.Printf("%q\n", bytes.TrimSpace(girdi))

	log := []byte("ERROR: timeout ERROR: fail")
	fmt.Println(string(bytes.ReplaceAll(log, []byte("ERROR"), []byte("WARN"))))
}
```

---

## 4. Dene

### Adım 1: Peek ile protokol kontrolü

`alistirmalar/ders-1-7-7` klasöründe:

```go
package main

import (
	"bytes"
	"fmt"
	"io"
)

func main() {
	buf := bytes.NewBufferString("JSON:{\"durum\":\"ok\"}")

	onEk, _ := buf.Peek(5)
	if bytes.Equal(onEk, []byte("JSON:")) {
		fmt.Println("JSON formatı tespit edildi")
		buf.Read([]byte("JSON:")) // prefix'i tüket
	}
	kalan, _ := io.ReadAll(buf)
	fmt.Println("Gövde:", string(kalan))
}
```

### Adım 2: Buffer ile HTTP yanıt simülasyonu

```go
var resp bytes.Buffer
resp.WriteString("HTTP/1.1 200 OK\r\n")
resp.WriteString("Content-Type: application/json\r\n\r\n")
resp.WriteString(`{"mesaj":"merhaba"}`)
fmt.Println(resp.String())
```

### Adım 3: Peek vs Read farkı

Aynı buffer'da önce `Peek(3)`, sonra `Read(3)` — `Peek` pozisyonu değiştirmez, `Read` değiştirir. `Len()` ile doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `Peek` dilimini saklayıp sonra kullanmak | Sonraki Read/Write'tan sonra geçersiz |
| `Peek` sonucunu değiştirmek | Buffer içeriğini etkiler — dikkatli ol |
| `Buffer` ve `[]byte` karıştırmak | `String()` kopya döndürür; `Bytes()` alias |
| `bytes` ile `strings` arasında gereksiz dönüşüm | Hot path'te `[]byte` ile kal |
| `Peek` yetersiz byte'da hata sanmak | `io.EOF` ile birlikte mevcut byte'lar döner |

---

## 6. Mini Quiz

**S1:** `bytes.Buffer` hangi iki `io` arayüzünü implement eder?

**S2:** Go 1.26'da `Peek(5)` buffer'da 3 byte varsa ne döner?

**S3:** `bytes.Equal(a, nil)` güvenli mi?

**S4:** `bytes.NewBufferString` ile `var buf bytes.Buffer; buf.WriteString` farkı?

**S5:** `Peek` sonrası `Len()` değişir mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `io.Reader` ve `io.Writer`.

**C2:** 3 byte + `io.EOF`.

**C3:** Evet — `nil` ile boş slice eşit sayılır, panic olmaz.

**C4:** `NewBufferString` mevcut içerikle başlar; boş `Buffer` sıfırdan büyür.

**C5:** Hayır — okuma pozisyonu ilerlemez.

</details>

---

## 7. Ödev

**Görev:** Basit protokol ayrıştırıcı:

- Buffer'a `"CMD:SET:port=3000\nCMD:GET:status\n"` yaz
- `Peek(4)` ile `"CMD:"` kontrol et
- `ReadString('\n')` ile satır al
- `bytes.Split` ile `:` ayır
- Her komutu ayrı işle ve yazdır

**Başarı kriteri:** İki komut doğru ayrıştırılsın, `Peek` pozisyonu doğrulansın.

---

## Sonraki Ders

→ [Ders 1.7.8 — `encoding/json` — marshal, unmarshal, struct tags](07-08-encoding-json-marshal-unmarshal-struct-tags-omitempty.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
