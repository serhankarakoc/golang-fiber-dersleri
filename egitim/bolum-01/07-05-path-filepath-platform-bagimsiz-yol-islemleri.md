# Ders 1.7.5 — `path/filepath` — Platform Bağımsız Yol İşlemleri

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.7.4 — os](07-04-os-dosya-ortam-degiskeni-getenv-exit.md)

---

## 1. Bu Nedir?

`path/filepath` paketi **dosya yollarını** işletim sistemine uygun şekilde birleştirir, ayırır ve temizler. Windows `\`, Linux/macOS `/` kullanır — `filepath` bu farkı senin yerine halleder.

Günlük hayattan örnek:

> Adres yazarken "İstanbul/Kadıköy/Moda" dersin — `/` veya `\` hangi ülkedeysen değişir.  
> `filepath.Join` = GPS navigasyon: hangi OS'taysan doğru ayırıcıyı koyar.

```
filepath.Join("data", "logs", "app.log")
  Windows → data\logs\app.log
  Linux   → data/logs/app.log
```

> **Not:** URL path'leri için `path` paketi; dosya sistemi için `filepath` kullan.

---

## 2. Neden Lazım?

| Senaryo | Fonksiyon |
|---------|-----------|
| Config dosya yolu | `Join` |
| Upload klasörü | `Join`, `MkdirAll` |
| Dosya adı çıkarma | `Base` |
| Uzantı kontrolü | `Ext` |
| Göreli → mutlak yol | `Abs` |
| Temizleme | `Clean` |

`os.Open(filepath.Join("config", "app.yaml"))` — Windows'ta da Linux'ta da çalışır.

---

## 3. Nasıl Yapılır?

### filepath.Join — güvenli birleştirme

```go
package main

import (
	"fmt"
	"path/filepath"
)

func main() {
	yol := filepath.Join("proje", "config", "settings.json")
	fmt.Println(yol)

	// Fazla slash'ları temizler
	fmt.Println(filepath.Join("data/", "/logs", "app.log"))
}
```

`+` veya manuel `\`/`/` birleştirme **yapma** — `Join` kullan.

### filepath.Base, Dir, Ext

```go
package main

import (
	"fmt"
	"path/filepath"
)

func main() {
	tamYol := filepath.Join("data", "uploads", "rapor.pdf")

	fmt.Println(filepath.Base(tamYol))  // rapor.pdf
	fmt.Println(filepath.Dir(tamYol))   // data/uploads
	fmt.Println(filepath.Ext(tamYol))   // .pdf
}
```

### filepath.Clean — yolu sadeleştir

```go
package main

import (
	"fmt"
	"path/filepath"
)

func main() {
	karmasik := "data/../config/./app.yaml"
	temiz := filepath.Clean(karmasik)
	fmt.Println(temiz) // config/app.yaml

	// .. ile üst dizine çıkma
	yol := filepath.Clean("data/logs/../../config.json")
	fmt.Println(yol) // config.json
}
```

### filepath.Abs — mutlak yol

```go
package main

import (
	"fmt"
	"path/filepath"
)

func main() {
	abs, err := filepath.Abs("config/app.yaml")
	if err != nil {
		panic(err)
	}
	fmt.Println(abs) // C:\Users\...\config\app.yaml
}
```

### filepath.Split ve filepath.IsAbs

```go
package main

import (
	"fmt"
	"path/filepath"
)

func main() {
	dizin, dosya := filepath.Split("data/logs/app.log")
	fmt.Printf("Dizin: %q, Dosya: %q\n", dizin, dosya)

	fmt.Println(filepath.IsAbs("C:\\Windows")) // Windows: true
	fmt.Println(filepath.IsAbs("data/logs"))   // false
}
```

### filepath.Walk — dizin gezme

```go
package main

import (
	"fmt"
	"os"
	"path/filepath"
)

func main() {
	filepath.Walk(".", func(yol string, bilgi os.FileInfo, err error) error {
		if err != nil {
			return err
		}
		if !bilgi.IsDir() {
			fmt.Println(yol, bilgi.Size(), "byte")
		}
		return nil
	})
}
```

### filepath.Glob — desen eşleştirme

```go
package main

import (
	"fmt"
	"path/filepath"
)

func main() {
	eslesen, err := filepath.Glob("*.go")
	if err != nil {
		panic(err)
	}
	for _, f := range eslesen {
		fmt.Println(f)
	}
}
```

---

## 4. Dene

### Adım 1: Cross-platform config yolu

`alistirmalar/ders-1-7-5` klasöründe:

```go
package main

import (
	"fmt"
	"os"
	"path/filepath"
)

func main() {
	configYolu := filepath.Join("config", "app.yaml")
	fmt.Println("Config:", configYolu)

	// Dizin yoksa oluştur
	dir := filepath.Dir(configYolu)
	os.MkdirAll(dir, 0755)
}
```

### Adım 2: Dosya adı ve uzantı kontrolü

```go
dosya := "rapor.2026.pdf"
ext := filepath.Ext(dosya)
if ext != ".pdf" {
	fmt.Println("Sadece PDF kabul edilir")
}
fmt.Println("Dosya adı:", filepath.Base(dosya))
```

### Adım 3: Walk ile boyut toplama

Mevcut dizindeki `.go` dosyalarının toplam boyutunu `filepath.Walk` ile hesapla.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| URL için `filepath` kullanmak | URL → `path`; dosya → `filepath` |
| Manuel `"dir" + "/" + "file"` | `filepath.Join` kullan |
| `Clean` sonrası güvenlik kontrolü yapmamak | Kullanıcı girdisinde `..` ile path traversal riski |
| `Base` ile dizin almaya çalışmak | `Dir` kullan |
| Windows'ta `/` her zaman çalışır sanmak | Çoğu durumda çalışır ama `filepath` garanti eder |

---

## 6. Mini Quiz

**S1:** `filepath.Join("a", "b", "c")` Linux'ta ne üretir?

**S2:** `filepath.Ext("archive.tar.gz")` ne döndürür?

**S3:** `filepath.Clean("a/../b")` sonucu nedir?

**S4:** URL path `/api/v1/users` için hangi paket?

**S5:** `filepath.Walk` ne yapar?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `a/b/c`.

**C2:** `.gz` — sadece son uzantı.

**C3:** `b`.

**C4:** `path` (veya string işlemi); `filepath` dosya sistemi içindir.

**C5:** Dizin ağacını recursive gezer, her dosya/dizin için callback çağırır.

</details>

---

## 7. Ödev

**Görev:** Güvenli dosya yolu oluşturucu yaz:

- `baseDir` ve kullanıcıdan gelen `dosyaAdi` al
- `filepath.Join(baseDir, dosyaAdi)` ile birleştir
- `filepath.Clean` sonrası sonuç hâlâ `baseDir` altında mı kontrol et (`strings.HasPrefix` + `filepath.Separator`)
- `..` içeren girdide "geçersiz yol" hatası ver

**Başarı kriteri:** `../../../etc/passwd` girdisi reddedilsin.

---

## Sonraki Ders

→ [Ders 1.7.6 — `io` ve `bufio` — Copy, ReadAll, Scanner](07-06-io-ve-bufio-copy-readall-scanner-reader-writer.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
