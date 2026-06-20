# Ders 1.7.14 — `html/template` ve `text/template` — XSS Güvenli Şablon

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.7.13 — net/url](07-13-net-url-query-parametreleri.md)

---

## 1. Bu Nedir?

Go'da şablon (template) motoru iki pakette:

- **`text/template`** — düz metin (e-posta, log, config)
- **`html/template`** — HTML çıktı; **otomatik XSS koruması**

Günlük hayattan örnek:

> Şablon = mektup şablonu: "Sayın {{.Ad}}, siparişiniz {{.No}}".  
> **html/template** = güvenlik görevlisi — zararlı script gelirse otomatik escape eder.

```
Kullanıcı girdisi: <script>alert('xss')</script>
text/template → olduğu gibi yazar (TEHLİKELİ HTML'de)
html/template → &lt;script&gt;... escape eder (GÜVENLİ)
```

---

## 2. Neden Lazım?

| Senaryo | Paket |
|---------|-------|
| HTML sayfa render | `html/template` |
| E-posta gövdesi | `text/template` |
| SSR (Server Side Rendering) | `html/template` |
| CLI çıktı formatı | `text/template` |
| Fiber HTML yanıtı | `html/template` + `c.Type("html")` |

Kullanıcı girdisini HTML'e `fmt.Sprintf` ile yazmak **XSS açığı** oluşturur. `html/template` bunu önler.

---

## 3. Nasıl Yapılır?

### text/template — temel kullanım

```go
package main

import (
	"os"
	"text/template"
)

func main() {
	tmpl := `Merhaba {{.Ad}}, bugün {{.Tarih}} tarihinde sisteme giriş yaptın.`
	t := template.Must(template.New("email").Parse(tmpl))

	t.Execute(os.Stdout, map[string]string{
		"Ad":    "Serhan",
		"Tarih": "2026-06-20",
	})
}
```

### html/template — XSS koruması

```go
package main

import (
	"fmt"
	"html/template"
	"os"
)

func main() {
	tmpl := `<p>Merhaba {{.Ad}}</p><p>Yorum: {{.Yorum}}</p>`
	t := template.Must(template.New("sayfa").Parse(tmpl))

	// Kötü niyetli girdi
	data := map[string]string{
		"Ad":    "Serhan",
		"Yorum": `<script>alert('xss')</script>`,
	}

	t.Execute(os.Stdout, data)
	// Çıktı: <p>Merhaba Serhan</p><p>Yorum: &lt;script&gt;alert(&#39;xss&#39;)&lt;/script&gt;</p>
}
```

Script çalışmaz — escape edildi.

### Struct ile template

```go
package main

import (
	"html/template"
	"os"
)

type Kullanici struct {
	Ad    string
	Email string
	Roller []string
}

func main() {
	tmpl := `
<h1>{{.Ad}}</h1>
<p>Email: {{.Email}}</p>
<ul>{{range .Roller}}<li>{{.}}</li>{{end}}</ul>`

	t := template.Must(template.New("profil").Parse(tmpl))
	t.Execute(os.Stdout, Kullanici{
		Ad: "Serhan", Email: "s@example.com",
		Roller: []string{"admin", "editor"},
	})
}
```

### Template dosyasından yükleme

```go
package main

import (
	"html/template"
	"os"
)

func main() {
	t := template.Must(template.ParseFiles("sablon.html"))
	t.Execute(os.Stdout, map[string]string{"Baslik": "Ana Sayfa"})
}
```

### template.FuncMap — özel fonksiyon

```go
package main

import (
	"html/template"
	"os"
	"strings"
)

func main() {
	funcMap := template.FuncMap{
		"buyuk": strings.ToUpper,
	}

	t := template.Must(template.New("").Funcs(funcMap).Parse(`{{buyuk .Ad}}`))
	t.Execute(os.Stdout, map[string]string{"Ad": "serhan"})
	// SERHAN
}
```

### Koşul ve döngü

```go
const tmpl = `
{{if .Aktif}}<span class="yesil">Aktif</span>{{else}}<span class="kirmizi">Pasif</span>{{end}}
{{range .Ogeler}}<li>{{.}}</li>{{end}}`
```

### Güvenli olmayan HTML — bilinçli kullanım

```go
// SADECE güvenilir içerik için:
// {{.Icerik}}     → escape edilir (varsayılan, güvenli)
// {{.Icerik | safeHTML}} → YOK — html/template bunu izin vermez
// template.HTML tipi → güvenilir olarak işaretlenir

import "html/template"

type Sayfa struct {
	Baslik string
	Icerik template.HTML // sadece güvenilir kaynaktan
}
```

`template.HTML` tipi "bu içerik güvenli" der — **kullanıcı girdisiyle asla kullanma**.

### http.Handler ile render

```go
package main

import (
	"html/template"
	"net/http"
)

var tpl = template.Must(template.ParseFiles("index.html"))

func handler(w http.ResponseWriter, r *http.Request) {
	tpl.Execute(w, map[string]string{"Ad": r.URL.Query().Get("ad")})
}
```

---

## 4. Dene

### Adım 1: XSS testi

`alistirmalar/ders-1-7-14` klasöründe:

```go
package main

import (
	"fmt"
	"html/template"
	"os"
	"text/template"
)

func main() {
	girdi := `<img src=x onerror=alert(1)>`

	fmt.Println("=== text/template (tehlikeli) ===")
	text/template.Must(text/template.New("").Parse("{{.}}")).Execute(os.Stdout, girdi)

	fmt.Println("\n=== html/template (güvenli) ===")
	html/template.Must(html/template.New("").Parse("{{.}}")).Execute(os.Stdout, girdi)
}
```

Farkı gözlemle.

### Adım 2: Kullanıcı listesi HTML

3 kullanıcılı tablo şablonu: `{{range .}}<tr><td>{{.Ad}}</td><td>{{.Email}}</td></tr>{{end}}`

### Adım 3: FuncMap ile tarih formatı

`"formatTarih"` fonksiyonu ekle, template'de kullan.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| HTML'de `text/template` kullanmak | XSS riski — `html/template` kullan |
| Kullanıcı girdisini `template.HTML`'e cast etmek | XSS açığı — asla yapma |
| Template syntax hatası | `template.Must` ile panic yakala |
| `Execute` hatasını yok saymak | Yazma hatası olabilir |
| Boş değerde template patlaması | `{{if .Alan}}` ile kontrol et |

---

## 6. Mini Quiz

**S1:** `html/template` ile `text/template` arasındaki temel fark?

**S2:** `{{.Ad}}` ifadesi ne yapar?

**S3:** Kullanıcı yorumunu HTML'e yazarken hangi paket?

**S4:** `template.Must` ne zaman panic yapar?

**S5:** `template.HTML` tipi ne anlama gelir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `html/template` bağlama göre otomatik escape eder; `text/template` etmez.

**C2:** Veri struct/map'inin `Ad` alanını yazar.

**C3:** `html/template` — otomatik escape.

**C4:** Parse sırasında syntax hatası varsa.

**C5:** İçerik güvenilir kabul edilir, escape edilmez — dikkatli kullan.

</details>

---

## 7. Ödev

**Görev:** Güvenli profil sayfası:

- `html/template` ile şablon oluştur
- Alanlar: Ad, Bio (kullanıcı girdisi), Roller (slice)
- Bio'ya `<script>alert(1)</script>` ver — escape edildiğini doğrula
- `FuncMap` ile `buyukHarf` fonksiyonu ekle
- HTTP handler ile tarayıcıda test et (veya stdout)

**Başarı kriteri:** Script çalışmaz, kaynak kodda escape karakterleri görünür.

---

## Sonraki Ders

→ [Ders 1.7.15 — `regexp` — düzenli ifadeler](07-15-regexp-duzenli-ifadeler.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
