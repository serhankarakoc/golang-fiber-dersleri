# Ders 1.7.13 — `net/url` — Query Parametreleri

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.7.12 — net/http](07-12-net-http-handler-servemux-client-request-response.md)

---

## 1. Bu Nedir?

`net/url` paketi **URL'leri parse etme, oluşturma ve query parametrelerini** yönetmeyi sağlar.

URL yapısı:

```
https://api.example.com:8080/users?page=2&limit=10#profil
└─┬─┘   └──────┬──────┘└┬┘└─┬┘ └───────┬────────┘ └──┬──┘
scheme      host      port path    query           fragment
```

Günlük hayattan örnek:

> URL = tam adres etiketi.  
> **Query parametreleri** = posta kodu, daire no, kat — ek bilgi: `?renk=mavi&beden=L`.

---

## 2. Neden Lazım?

| Senaryo | `net/url` |
|---------|-----------|
| API filtreleme `?q=go&page=2` | `Query()`, `Values` |
| OAuth redirect URL | `Parse`, `Build` |
| Güvenli URL encode | `QueryEscape`, `PathEscape` |
| Webhook callback URL | `url.URL` struct |
| Fiber `c.Query("page")` | Arka planda aynı mantık |

Query parametrelerini doğru encode/decode etmezsen boşluk, Türkçe karakter ve `&` sorun çıkarır.

---

## 3. Nasıl Yapılır?

### url.Parse — URL ayrıştırma

```go
package main

import (
	"fmt"
	"net/url"
)

func main() {
	ham := "https://api.example.com/users?page=2&limit=10&aktif=true"
	u, err := url.Parse(ham)
	if err != nil {
		panic(err)
	}

	fmt.Println("Scheme:", u.Scheme)   // https
	fmt.Println("Host:", u.Host)     // api.example.com
	fmt.Println("Path:", u.Path)     // /users
	fmt.Println("Query:", u.Query()) // map[parametre][]string
}
```

### Query parametreleri okuma

```go
package main

import (
	"fmt"
	"net/url"
)

func main() {
	u, _ := url.Parse("https://api.example.com/arama?q=go+fiber&page=2")

	q := u.Query()
	fmt.Println("Arama:", q.Get("q"))       // go fiber (+ decode edilmiş)
	fmt.Println("Sayfa:", q.Get("page"))    // 2
	fmt.Println("Limit:", q.Get("limit"))   // "" (yok)

	// Varsayılan değer
	limit := q.Get("limit")
	if limit == "" {
		limit = "20"
	}
	fmt.Println("Limit (varsayılan):", limit)
}
```

### url.Values — query oluşturma

```go
package main

import (
	"fmt"
	"net/url"
)

func main() {
	params := url.Values{}
	params.Set("q", "golang fiber")
	params.Set("page", "1")
	params.Set("limit", "25")
	params.Add("etiket", "api")
	params.Add("etiket", "rest") // aynı key, çoklu değer

	fmt.Println(params.Encode())
	// etiket=api&etiket=rest&limit=25&page=1&q=golang+fiber
}
```

### URL oluşturma

```go
package main

import (
	"fmt"
	"net/url"
)

func main() {
	base, _ := url.Parse("https://api.example.com/arama")
	params := url.Values{"q": {"go"}, "page": {"2"}}
	base.RawQuery = params.Encode()

	fmt.Println(base.String())
	// https://api.example.com/arama?page=2&q=go
}
```

### url.QueryEscape ve PathEscape

```go
package main

import (
	"fmt"
	"net/url"
)

func main() {
	// Query değeri için (boşluk → + veya %20)
	fmt.Println(url.QueryEscape("go fiber api"))
	// go+fiber+api

	// URL path segmenti için
	fmt.Println(url.PathEscape("dosya adı.pdf"))
	// dosya%20ad%C4%B1.pdf

	// Decode
	decoded, _ := url.QueryUnescape("go%20fiber")
	fmt.Println(decoded) // go fiber
}
```

### url.ResolveReference — göreli URL

```go
package main

import (
	"fmt"
	"net/url"
)

func main() {
	base, _ := url.Parse("https://api.example.com/v1/")
	ref, _ := url.Parse("users/42")
	tam := base.ResolveReference(ref)

	fmt.Println(tam.String()) // https://api.example.com/v1/users/42
}
```

### http.Request ile query

```go
package main

import (
	"fmt"
	"net/http"
)

func handler(w http.ResponseWriter, r *http.Request) {
	page := r.URL.Query().Get("page")
	q := r.URL.Query().Get("q")
	fmt.Fprintf(w, "Sayfa: %s, Arama: %s", page, q)
}
```

### Çoklu değerli parametre

```go
package main

import (
	"fmt"
	"net/url"
)

func main() {
	u, _ := url.Parse("https://api.example.com/urunler?renk=kirmizi&renk=mavi")
	renkler := u.Query()["renk"]
	fmt.Println(renkler) // [kirmizi mavi]
}
```

---

## 4. Dene

### Adım 1: Query builder

`alistirmalar/ders-1-7-13` klasöründe:

```go
package main

import (
	"fmt"
	"net/url"
)

func main() {
	base := "https://api.example.com/kullanicilar"
	params := url.Values{}
	params.Set("sayfa", "2")
	params.Set("limit", "10")
	params.Set("aktif", "true")

	tamURL := base + "?" + params.Encode()
	fmt.Println(tamURL)
}
```

### Adım 2: Parse ve oku

Yukarıdaki URL'i `url.Parse` ile aç, her parametreyi yazdır.

### Adım 3: Türkçe karakter testi

`q=ğüşıöç` parametresi encode/decode et — bozulmadığını doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Manuel `"?a=" + a + "&b=" + b` | `url.Values` + `Encode` kullan |
| `QueryEscape` ile path encode | Path için `PathEscape`, query için `QueryEscape` |
| `Get` ile çoklu değer almak | `Query()["key"]` slice döner |
| Encode edilmemiş boşluk/Türkçe | Her zaman `Encode` kullan |
| Fragment (`#`) ile query karıştırmak | Fragment sunucuya gitmez |

---

## 6. Mini Quiz

**S1:** `url.Parse` sonrası `u.Query()` ne döndürür?

**S2:** `url.Values.Set` ile `Add` arasındaki fark?

**S3:** `url.QueryEscape("a b")` sonucu nedir?

**S4:** `r.URL.Query().Get("yok")` ne döndürür?

**S5:** URL fragment (`#bolum`) sunucuya iletilir mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `url.Values` (`map[string][]string`).

**C2:** `Set` mevcut değeri değiştirir; `Add` aynı key'e yeni değer ekler.

**C3:** `a+b` (veya `a%20b` — implementasyona bağlı encode).

**C4:** Boş string `""`.

**C5:** Hayır — sadece tarayıcıda kullanılır.

</details>

---

## 7. Ödev

**Görev:** API arama URL oluşturucu:

- Fonksiyon: `AramaURL(base string, q string, page int, etiketler []string) string`
- `url.Values` ile parametreleri ekle
- `page` 0 veya negatifse ekleme
- `etiketler` için `Add` ile çoklu değer
- Dönen URL'i parse edip doğrula

**Başarı kriteri:** `AramaURL("https://api.test/search", "go fiber", 2, []string{"api","go"})` doğru encode edilmiş URL üretsin.

---

## Sonraki Ders

→ [Ders 1.7.14 — `html/template` ve XSS güvenli şablon](07-14-html-template-ve-text-template-xss-guvenli-sablon.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
