# Ders 1.7.18 — `embed` — Dosyaları Binary'ye Gömme

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.7.17 — maps ve slices](07-17-maps-ve-slices-paketleri-go-1-21.md)

---

## 1. Bu Nedir?

`embed` paketi (Go 1.16+) derleme zamanında dosyaları **Go binary'sine gömer**. Dağıtımda ayrı config, template veya statik dosya taşımana gerek kalmaz.

```go
//go:embed sablon.html
var sablon string

//go:embed static/*
var staticFiles embed.FS
```

Günlük hayattan örnek:

> Normalde program = boş çanta, dosyalar = ayrı poşetler.  
> **embed** = dosyaları çantanın içine dikmek — tek parça olarak taşırsın.

```
Derleme  →  go:embed  →  dosya binary içinde
Çalışma  →  embed.FS  →  dosyayı aç (diskte yok)
```

---

## 2. Neden Lazım?

| Senaryo | embed |
|---------|-------|
| HTML template | `//go:embed templates/*` |
| Statik dosya (CSS, JS) | `embed.FS` + `http.FileServer` |
| Varsayılan config | `config.yaml` gömme |
| SQL migration dosyaları | Derleme zamanında sabit |
| Tek binary deploy | Docker'da sadece `.exe` |

Fiber uygulamasında `embed.FS` ile statik dosyaları serve edebilirsin.

---

## 3. Nasıl Yapılır?

### Tek dosya — string veya []byte

```go
package main

import (
	_ "embed"
	"fmt"
)

//go:embed mesaj.txt
var mesaj string

//go:embed logo.png
var logo []byte

func main() {
	fmt.Println(mesaj)
	fmt.Printf("Logo boyutu: %d byte\n", len(logo))
}
```

`mesaj.txt` ve `logo.png` kaynak dosyaları proje dizininde olmalı.

### embed.FS — dosya sistemi

```go
package main

import (
	"embed"
	"fmt"
	"io/fs"
)

//go:embed templates/*
var sablonlar embed.FS

func main() {
	veri, err := sablonlar.ReadFile("templates/index.html")
	if err != nil {
		panic(err)
	}
	fmt.Println(string(veri))
}
```

### Alt dizin prefix'i

```go
package main

import (
	"embed"
	"io/fs"
)

//go:embed all:static
var static embed.FS

func main() {
	// static/ prefix'i kaldır
	sub, _ := fs.Sub(static, "static")
	_ = sub
}
```

`all:` öneki gizli dosyaları ve `_` ile başlayanları da dahil eder.

### http.FileServer ile statik serve

```go
package main

import (
	"embed"
	"io/fs"
	"net/http"
)

//go:embed static/*
var staticFiles embed.FS

func main() {
	fsys, _ := fs.Sub(staticFiles, "static")
	http.Handle("/", http.FileServer(http.FS(fsys)))
	http.ListenAndServe(":8080", nil)
}
```

### html/template ile embed

```go
package main

import (
	"embed"
	"html/template"
	"os"
)

//go:embed templates/*.html
var sablonFS embed.FS

func main() {
	tpl := template.Must(template.ParseFS(sablonFS, "templates/*.html"))
	tpl.ExecuteTemplate(os.Stdout, "index.html", map[string]string{
		"Baslik": "Gömülü Şablon",
	})
}
```

### embed.FS ile dizin listeleme

```go
package main

import (
	"embed"
	"fmt"
	"io/fs"
)

//go:embed configs/*
var configs embed.FS

func main() {
	fs.WalkDir(configs, "configs", func(path string, d fs.DirEntry, err error) error {
		if !d.IsDir() {
			fmt.Println(path)
		}
		return nil
	})
}
```

### Kurallar

```
✅ //go:embed hemen üst satırda, değişkenin hemen üstünde
✅ Sadece package-level değişkenler
✅ Göreli yol (go.mod dizinine göre)
❌ embed içindeki dosyayı runtime'da değiştiremezsin
❌ Parent dizin (..) kullanılamaz
```

---

## 4. Dene

### Adım 1: Basit gömme

`alistirmalar/ders-1-7-18` klasöründe `versiyon.txt` oluştur:

```
1.0.0
```

```go
package main

import (
	_ "embed"
	"fmt"
)

//go:embed versiyon.txt
var versiyon string

func main() {
	fmt.Println("Uygulama versiyonu:", versiyon)
}
```

### Adım 2: embed.FS ile çoklu dosya

`templates/hello.html` ve `templates/goodbye.html` göm, `ReadFile` ile oku.

### Adım 3: HTTP statik server

`static/style.css` göm, `http.FileServer` ile `:8080`'de serve et.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `//go:embed` ile değişken arasına boş satır | Direkt üst satırda olmalı |
| Dosya yolunu yanlış yazmak | Derleme hatası — dosya bulunamadı |
| `embed.FS` path'inde prefix unutmak | `templates/index.html` tam yol gerekir |
| Gömülü dosyayı runtime'da güncellemek | İmkansız — yeniden derle gerekir |
| Büyük dosyaları gömmek | Binary şişer; büyük asset'ler CDN'de tut |

---

## 6. Mini Quiz

**S1:** `embed` hangi Go sürümünde eklendi?

**S2:** `//go:embed` direktifi hangi değişken türleriyle çalışır?

**S3:** Gömülü dosya runtime'da değiştirilebilir mi?

**S4:** `embed.FS` ile `os.Open` farkı?

**S5:** `all:` prefix'i ne işe yarar?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Go 1.16.

**C2:** `string`, `[]byte`, `embed.FS`.

**C3:** Hayır — derleme zamanında sabitlenir.

**C4:** `embed.FS` bellekte/binary'de; `os.Open` disk dosyası.

**C5:** Gizli ve `_` ile başlayan dosyaları da dahil eder.

</details>

---

## 7. Ödev

**Görev:** Gömülü config + template uygulaması:

- `config.json` göm (`//go:embed`)
- `templates/` altında `layout.html` göm (`embed.FS`)
- Config'i `json.Unmarshal` ile parse et
- Template'i `ParseFS` ile yükle ve stdout'a render et
- Binary'yi derle, config dosyasını sil — hâlâ çalıştığını doğrula

**Başarı kriteri:** Dış dosya olmadan `go build` + çalıştırma başarılı.

---

## Sonraki Ders

→ [Ders 1.7.19 — `flag` — komut satırı argümanları](07-19-flag-komut-satiri-argumanlari.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
