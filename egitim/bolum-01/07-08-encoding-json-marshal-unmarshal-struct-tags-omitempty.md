# Ders 1.7.8 — `encoding/json` — Marshal, Unmarshal, Struct Tags, omitempty

🟡 **Seviye:** Orta  
**Süre:** ~45 dakika  
**Ön koşul:** [Ders 1.7.7 — bytes](07-07-bytes-buffer-peek-go-1-26.md)

---

## 1. Bu Nedir?

`encoding/json` paketi Go struct'larını **JSON** formatına çevirir ve JSON'u struct'a geri yükler.

- **`json.Marshal`** — struct → `[]byte` (JSON)
- **`json.Unmarshal`** — `[]byte` (JSON) → struct

**Struct tag'leri** alan adlarını ve davranışı kontrol eder:

```go
type Kullanici struct {
    Ad  string `json:"ad"`
    Yas int    `json:"yas,omitempty"`
}
```

Günlük hayattan örnek:

> Struct = dolu bir form.  
> Marshal = formu fotoğraflayıp JSON mektup olarak göndermek.  
> Unmarshal = gelen mektuptan formu yeniden doldurmak.

---

## 2. Neden Lazım?

| Senaryo | JSON işlemi |
|---------|-------------|
| REST API yanıtı | `Marshal` |
| İstek gövdesi parse | `Unmarshal` |
| Config dosyası | `Decode` / `Unmarshal` |
| Veritabanı JSON kolonu | Her ikisi |
| Fiber `c.JSON()` | Arka planda marshal |

API geliştirmede JSON en yaygın veri formatıdır.

---

## 3. Nasıl Yapılır?

### Temel Marshal ve Unmarshal

```go
package main

import (
	"encoding/json"
	"fmt"
)

type Kullanici struct {
	Ad    string `json:"ad"`
	Email string `json:"email"`
	Yas   int    `json:"yas"`
}

func main() {
	k := Kullanici{Ad: "Serhan", Email: "serhan@example.com", Yas: 30}

	// Struct → JSON
	data, err := json.Marshal(k)
	if err != nil {
		panic(err)
	}
	fmt.Println(string(data))
	// {"ad":"Serhan","email":"serhan@example.com","yas":30}

	// JSON → Struct
	var k2 Kullanici
	json.Unmarshal(data, &k2)
	fmt.Println(k2.Ad)
}
```

### omitempty — boş alanları atla

```go
package main

import (
	"encoding/json"
	"fmt"
)

type Urun struct {
	Ad       string  `json:"ad"`
	Fiyat    float64 `json:"fiyat,omitempty"`
	Aciklama string  `json:"aciklama,omitempty"`
}

func main() {
	u := Urun{Ad: "Kitap"} // Fiyat ve Aciklama sıfır değer
	data, _ := json.Marshal(u)
	fmt.Println(string(data)) // {"ad":"Kitap"}
}
```

`omitempty`: sıfır değer (`""`, `0`, `false`, `nil`) ise JSON'a yazılmaz.

### json:"-" — alanı gizle

```go
type Kullanici struct {
	Ad       string `json:"ad"`
	Sifre    string `json:"-"`           // JSON'a hiç yazılmaz
	IcNotlar string `json:"-"`
}
```

### json.RawMessage — ham JSON parçası

```go
package main

import (
	"encoding/json"
	"fmt"
)

type Event struct {
	Tip  string          `json:"tip"`
	Data json.RawMessage `json:"data"`
}

func main() {
	ham := `{"tip":"kullanici","data":{"ad":"Ali","yas":25}}`
	var e Event
	json.Unmarshal([]byte(ham), &e)

	var kullanici map[string]any
	json.Unmarshal(e.Data, &kullanici)
	fmt.Println(kullanici["ad"])
}
```

### json.NewEncoder ve NewDecoder — streaming

```go
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"strings"
)

func main() {
	// Encoder → Writer'a yazar
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	enc.Encode(map[string]string{"durum": "ok"})

	// Decoder → Reader'dan okur
	girdi := strings.NewReader(`{"mesaj":"merhaba"}`)
	var sonuc map[string]string
	json.NewDecoder(girdi).Decode(&sonuc)
	fmt.Println(sonuc["mesaj"])
}
```

### Bilinmeyen alanlar ve map[string]any

```go
package main

import (
	"encoding/json"
	"fmt"
)

func main() {
	ham := `{"ad":"Go","surum":1.26,"aktif":true}`
	var esnek map[string]any
	json.Unmarshal([]byte(ham), &esnek)
	fmt.Println(esnek["ad"], esnek["surum"])
}
```

### MarshalIndent — okunabilir JSON

```go
package main

import (
	"encoding/json"
	"fmt"
)

func main() {
	data, _ := json.MarshalIndent(
		map[string]int{"a": 1, "b": 2},
		"", "  ",
	)
	fmt.Println(string(data))
}
```

### Unmarshal kuralları — dikkat

```go
// JSON'da fazla alan → Go'da yok sayılır (varsayılan)
// JSON'da eksik alan → Go'da sıfır değer
// Tip uyumsuzluğu → hata döner
// Unmarshal'a POINTER ver: &hedef
```

---

## 4. Dene

### Adım 1: Kullanıcı API yanıtı

`alistirmalar/ders-1-7-8` klasöründe:

```go
package main

import (
	"encoding/json"
	"fmt"
)

type Yanit struct {
	Durum string    `json:"durum"`
	Veri  []Kullanici `json:"veri,omitempty"`
}

type Kullanici struct {
	ID   int    `json:"id"`
	Ad   string `json:"ad"`
	Role string `json:"role,omitempty"`
}

func main() {
	y := Yanit{
		Durum: "ok",
		Veri:  []Kullanici{{ID: 1, Ad: "Serhan"}},
	}
	data, _ := json.MarshalIndent(y, "", "  ")
	fmt.Println(string(data))
}
```

### Adım 2: İstek gövdesi parse

```go
istek := `{"ad":"Yeni Kullanıcı","email":"test@test.com"}`
var k Kullanici
if err := json.Unmarshal([]byte(istek), &k); err != nil {
	fmt.Println("Geçersiz JSON:", err)
}
```

### Adım 3: omitempty testi

`Yas: 0` ve `Role: ""` ile marshal et — bu alanlar JSON'da görünmemeli.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `Unmarshal(data, hedef)` pointer olmadan | `Unmarshal(data, &hedef)` olmalı |
| Export edilmeyen alan (`kucuk`) | JSON'a yazılmaz — büyük harfle başlat |
| `omitempty` ile `0` değerini göndermek istemek | `0` atlanır; pointer veya özel tip kullan |
| `float64` ↔ `json.Number` karışıklığı | Büyük sayılarda `json.Decoder.UseNumber()` |
| Hata kontrolü yapmamak | `Marshal`/`Unmarshal` hata dönebilir |

---

## 6. Mini Quiz

**S1:** `json.Marshal` ne döndürür?

**S2:** `json:"ad,omitempty"` ne zaman alanı atlar?

**S3:** `json:"-"` tag'i ne yapar?

**S4:** JSON'da `"yas": "otuz"` string gelirse `Yas int` alanına ne olur?

**S5:** `json.NewEncoder(w).Encode(v)` sonuna newline ekler mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `[]byte` JSON verisi ve `error`.

**C2:** Alan sıfır değerinde (`""`, `0`, `false`, `nil` slice/map/pointer).

**C3:** Alanı JSON serileştirmeden tamamen hariç tutar.

**C4:** `Unmarshal` tip uyumsuzluğu hatası verir.

**C5:** Evet — her `Encode` sonuna `\n` ekler.

</details>

---

## 7. Ödev

**Görev:** Ürün kataloğu JSON API'si simülasyonu:

- `Urun` struct: `ID`, `Ad`, `Fiyat`, `Stok`, `Kategori` (omitempty)
- 3 ürünlük slice oluştur, `MarshalIndent` ile yazdır
- JSON string'i `Unmarshal` ile geri yükle
- `Sifre` veya dahili alan ekle (`json:"-"`) — çıktıda görünmediğini doğrula

**Başarı kriteri:** Round-trip (marshal → unmarshal) veri kaybı olmadan çalışsın.

---

## Sonraki Ders

→ [Ders 1.7.9 — `encoding/xml` ve `encoding/csv`](07-09-encoding-xml-encoding-csv.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
