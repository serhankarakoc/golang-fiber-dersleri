# Ders 1.7.9 — `encoding/xml` ve `encoding/csv`

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.7.8 — encoding/json](07-08-encoding-json-marshal-unmarshal-struct-tags-omitempty.md)

---

## 1. Bu Nedir?

Go standart kütüphanesinde JSON dışında iki yaygın veri formatı daha var:

- **`encoding/xml`** — XML serileştirme/ayrıştırma
- **`encoding/csv`** — virgülle ayrılmış değerler (Excel, veri aktarımı)

Günlük hayattan örnek:

> **XML** = iç içe etiketli evrak (`<kullanici><ad>Ali</ad></kullanici>`).  
> **CSV** = Excel tablosu — her satır kayıt, virgül sütun ayırıcı.

```
Struct + xml tag  →  Marshal  →  <kullanici ad="Ali"/>
CSV dosyası       →  csv.Reader  →  [][]string
```

---

## 2. Neden Lazım?

| Senaryo | Paket |
|---------|-------|
| Eski enterprise API (SOAP, XML) | `encoding/xml` |
| Banka / devlet entegrasyonu | XML |
| Excel'den toplu veri import | `encoding/csv` |
| Rapor export | CSV |
| RSS/Atom feed | XML |
| Config (eski sistemler) | XML |

Modern API'lerde JSON ağır basar; ama legacy sistemlerle çalışırken XML/CSV kaçınılmaz.

---

## 3. Nasıl Yapılır?

### encoding/xml — Marshal ve Unmarshal

```go
package main

import (
	"encoding/xml"
	"fmt"
)

type Kullanici struct {
	XMLName xml.Name `xml:"kullanici"`
	Ad      string   `xml:"ad"`
	Email   string   `xml:"email"`
	ID      int      `xml:"id,attr"` // attribute olarak
}

func main() {
	k := Kullanici{Ad: "Serhan", Email: "s@example.com", ID: 42}

	data, err := xml.MarshalIndent(k, "", "  ")
	if err != nil {
		panic(err)
	}
	fmt.Println(string(data))
	/*
	<kullanici id="42">
	  <ad>Serhan</ad>
	  <email>s@example.com</email>
	</kullanici>
	*/
}
```

### XML Unmarshal

```go
package main

import (
	"encoding/xml"
	"fmt"
)

type Yanit struct {
	XMLName xml.Name `xml:"yanit"`
	Durum   string   `xml:"durum"`
	Sayi    int      `xml:"sayi"`
}

func main() {
	ham := `<yanit><durum>ok</durum><sayi>100</sayi></yanit>`
	var y Yanit
	xml.Unmarshal([]byte(ham), &y)
	fmt.Println(y.Durum, y.Sayi)
}
```

### xml:",chardata" ve xml:",innerxml"

```go
type Not struct {
	Baslik string `xml:"baslik"`
	Icerik string `xml:",chardata"`
}
```

### encoding/csv — Reader

```go
package main

import (
	"encoding/csv"
	"fmt"
	"strings"
)

func main() {
	veri := "ad,email,yas\nSerhan,s@example.com,30\nAli,a@example.com,25\n"
	reader := csv.NewReader(strings.NewReader(veri))

	// İlk satır: başlık
	baslik, _ := reader.Read()
	fmt.Println("Sütunlar:", baslik)

	// Kalan satırlar
	kayitlar, _ := reader.ReadAll()
	for _, satir := range kayitlar {
		fmt.Printf("%s — %s (%s yaş)\n", satir[0], satir[1], satir[2])
	}
}
```

### csv.Writer — CSV oluşturma

```go
package main

import (
	"encoding/csv"
	"fmt"
	"os"
)

func main() {
	w := csv.NewWriter(os.Stdout)
	defer w.Flush()

	w.Write([]string{"id", "ad", "durum"})
	w.Write([]string{"1", "Serhan", "aktif"})
	w.Write([]string{"2", "Ali", "pasif"})
}
```

### csv.Reader ayarları

```go
reader := csv.NewReader(file)
reader.Comma = ';'           // Avrupa formatı
reader.LazyQuotes = true     // esnek tırnak
reader.FieldsPerRecord = -1  // değişken sütun sayısı
```

### csv ile dosya okuma/yazma

```go
package main

import (
	"encoding/csv"
	"os"
)

func main() {
	f, _ := os.Create("kullanicilar.csv")
	defer f.Close()

	w := csv.NewWriter(f)
	w.Write([]string{"ad", "email"})
	w.Write([]string{"Serhan", "s@example.com"})
	w.Flush()

	os.Remove("kullanicilar.csv")
}
```

---

## 4. Dene

### Adım 1: XML kullanıcı listesi

`alistirmalar/ders-1-7-9` klasöründe:

```go
package main

import (
	"encoding/xml"
	"fmt"
)

type Liste struct {
	XMLName    xml.Name    `xml:"kullanicilar"`
	Kullanicilar []Kullanici `xml:"kullanici"`
}

type Kullanici struct {
	Ad string `xml:"ad"`
}

func main() {
	l := Liste{Kullanicilar: []Kullanici{{Ad: "Serhan"}, {Ad: "Ali"}}}
	data, _ := xml.MarshalIndent(l, "", "  ")
	fmt.Println(string(data))
}
```

### Adım 2: CSV import simülasyonu

String'den CSV oku, her satırı struct'a dönüştür.

### Adım 3: CSV → XML dönüştürücü

CSV'den okunan kayıtları XML `Liste` struct'ına marshal et.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| XML'de `XMLName` unutmak | Root element adı belirsiz olabilir |
| CSV'de virgül içeren alan | Tırnak içine alınmalı; `csv.Reader` halleder |
| `csv.Writer.Flush` unutmak | Veri dosyaya yazılmaz |
| XML attribute vs element karıştırmak | `xml:"id,attr"` attribute; `xml:"id"` element |
| UTF-8 BOM'lu CSV | İlk sütun adında görünmez karakter; trim et |

---

## 6. Mini Quiz

**S1:** `xml:"id,attr"` ne anlama gelir?

**S2:** `csv.Reader.ReadAll()` ne döndürür?

**S3:** Avrupa CSV'de ayırıcı `;` ise ne yaparsın?

**S4:** XML `Unmarshal`'da fazla alan ne olur?

**S5:** `csv.Writer` kullanımında son adım nedir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `id` XML attribute olarak serileştirilir: `<etiket id="42">`.

**C2:** `[][]string` — her iç slice bir satır.

**C3:** `reader.Comma = ';'` ayarla.

**C4:** Go struct'ında karşılığı yoksa yok sayılır.

**C5:** `Flush()` — tamponu Writer'a/dosyaya yaz.

</details>

---

## 7. Ödev

**Görev:** Ürün CSV import aracı:

- CSV: `id,ad,fiyat,stok`
- 5 ürün satırı string olarak ver
- `csv.Reader` ile oku, her satırı struct'a çevir
- Stok 0 olanları XML `<tukenen-urunler>` listesine marshal et
- Diğerlerini normal `<urunler>` listesine yaz

**Başarı kriteri:** İki ayrı XML çıktısı doğru ürünlerle oluşsun.

---

## Sonraki Ders

→ [Ders 1.7.10 — `log` ve `log/slog` — yapılandırılmış loglama](07-10-log-ve-log-slog-yapilandirilmis-loglama-handler-level.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
