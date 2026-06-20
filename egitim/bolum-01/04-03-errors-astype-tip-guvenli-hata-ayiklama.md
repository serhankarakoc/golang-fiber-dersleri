# Ders 1.4.3 — `errors.AsType` — Tip Güvenli Hata Ayıklama

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.4.2 — Özyinelemeli generic tipler](04-02-ozyinelemeli-generic-tipler-kendi-kendine-referans-veren-constraint.md)

---

## 1. Bu Nedir?

Go 1.26, `errors` paketine **generic** `AsType` fonksiyonunu ekler:

```go
func AsType[E error](err error) (E, bool)
```

Hata zincirinde belirli bir **concrete hata tipini** güvenli şekilde çıkarır. Eski `errors.As`'ın modern, tip güvenli karşılığıdır.

```go
// Eski yol — errors.As
var pathErr *os.PathError
if errors.As(err, &pathErr) {
	fmt.Println(pathErr.Path)
}

// Go 1.26 — errors.AsType
if pathErr, ok := errors.AsType[*os.PathError](err); ok {
	fmt.Println(pathErr.Path)
}
```

Günlük hayattan örnek:

> **Hata zinciri** = iç içe zarflar.  
> **errors.AsType** = "içeride PathError var mı?" diye açıp doğrudan o zarfı almak.  
> Pointer-to-pointer dansına gerek yok.

```
err error  →  errors.AsType[*PathError](err)  →  (*PathError, true)
                                              →  (nil, false)
```

---

## 2. Neden Lazım?

API ve dosya işlemlerinde farklı hata tiplerine farklı yanıt verirsin:

- `*fs.PathError` → dosya yolu logla, 404 döndür
- `*net.DNSError` → DNS sorunu, retry öner
- `*AppError` → uygulama kodu ve HTTP status

Eski `errors.As` sorunları:

```go
var target *AppError  // değişken declaration şart
if errors.As(err, &target) { ... }  // pointer-to-pointer
```

`errors.AsType` avantajları:

- **Tip güvenli** — yanlış tip derleme hatası
- **Daha hızlı** — reflection yok
- **Okunaklı** — değişken `if` bloğunda kalır
- **Generic** — `[E error]` type parameter

---

## 3. Nasıl Yapılır?

### Standart kütüphane — os.PathError (resmi örnek)

```go
package main

import (
	"errors"
	"fmt"
	"io/fs"
	"os"
)

func main() {
	_, err := os.Open("var-olmayan-dosya.txt")
	if err != nil {
		if pathErr, ok := errors.AsType[*fs.PathError](err); ok {
			fmt.Printf("Dosya hatası — yol: %q, işlem: %s\n",
				pathErr.Path, pathErr.Op)
		} else {
			fmt.Println("Bilinmeyen hata:", err)
		}
	}
}
```

### Özel uygulama hatası — AppError

```go
package main

import (
	"errors"
	"fmt"
	"net/http"
)

type AppError struct {
	Code    int
	Message string
}

func (e *AppError) Error() string {
	return fmt.Sprintf("[%d] %s", e.Code, e.Message)
}

func kullaniciBul(id int) error {
	if id <= 0 {
		return &AppError{Code: 400, Message: "geçersiz kullanıcı id"}
	}
	return &AppError{Code: 404, Message: "kullanıcı bulunamadı"}
}

func handleError(err error) {
	if appErr, ok := errors.AsType[*AppError](err); ok {
		switch appErr.Code {
		case 404:
			fmt.Printf("HTTP %d: %s\n", http.StatusNotFound, appErr.Message)
		case 400:
			fmt.Printf("HTTP %d: %s\n", http.StatusBadRequest, appErr.Message)
		default:
			fmt.Printf("HTTP %d: %s\n", http.StatusInternalServerError, appErr.Message)
		}
		return
	}
	fmt.Println("Genel hata:", err)
}

func main() {
	handleError(kullaniciBul(-1))
	handleError(kullaniciBul(999))
}
```

### Sarılı (wrapped) hata zinciri

```go
package main

import (
	"errors"
	"fmt"
	"os"
)

func dosyaOku(path string) error {
	_, err := os.ReadFile(path)
	if err != nil {
		return fmt.Errorf("dosyaOku(%q): %w", path, err)
	}
	return nil
}

func main() {
	err := dosyaOku("/tmp/yok.txt")
	if err != nil {
		if pathErr, ok := errors.AsType[*os.PathError](err); ok {
			fmt.Printf("Altta yatan path hatası: %s → %s\n",
				pathErr.Op, pathErr.Path)
		} else {
			fmt.Println(err)
		}
	}
}
```

`%w` ile sarılmış hata — `AsType` zinciri gezer ve bulur.

### Çoklu hata tipi kontrolü

```go
func classify(err error) {
	if pathErr, ok := errors.AsType[*os.PathError](err); ok {
		fmt.Println("Dosya:", pathErr.Path)
		return
	}
	if appErr, ok := errors.AsType[*AppError](err); ok {
		fmt.Println("Uygulama kodu:", appErr.Code)
		return
	}
	fmt.Println("Sınıflandırılamadı:", err)
}
```

### errors.As vs errors.AsType karşılaştırması

| | `errors.As` | `errors.AsType` |
|---|-------------|-----------------|
| Sözdizimi | `var t *T; errors.As(err, &t)` | `t, ok := errors.AsType[*T](err)` |
| Tip güvenliği | Runtime | Compile-time |
| Performans | Reflection | Reflection yok (~3x hızlı) |
| Go sürümü | 1.13+ | 1.26+ |

### errors.Is vs errors.AsType

```go
// Sentinel hata — Is kullan
if errors.Is(err, os.ErrNotExist) { ... }

// Concrete tip — AsType kullan
if pathErr, ok := errors.AsType[*fs.PathError](err); ok { ... }
```

---

## 4. Dene

### Adım 1: PathError yakalama

`alistirmalar/ders-1-4-3` klasöründe `os.Open` örneğini çalıştır. Terminalde path ve op bilgisini gör.

### Adım 2: AppError handler

Yukarıdaki `AppError` kodunu çalıştır. `id=-1` için 400, `id=999` için 404 çıktısı al.

### Adım 3: Wrapped hata

`dosyaOku` fonksiyonunu `%w` ile sar. `AsType` alttaki `*os.PathError`'ı buluyor mu kontrol et.

### Adım 4: Eski As ile karşılaştır

Aynı işi `errors.As` ile yaz — kaç satır fark var? Not al.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `AsType` yerine sadece `err.Error()` string parse | Kırılgan; tip bilgisi kaybolur |
| Value tip ile pointer tip karıştırmak | `AsType[AppError]` vs `AsType[*AppError]` — Error() pointer receiver ise `*AppError` |
| Sentinel için AsType kullanmak | `os.ErrNotExist` → `errors.Is` |
| nil err'de AsType çağırmak | `(zero, false)` döner — panic olmaz ama gereksiz |
| Go 1.25'te AsType denemek | Go 1.26 özelliği |

---

## 6. Mini Quiz

**S1:** `errors.AsType[E error](err error) (E, bool)` ne döndürür?

**S2:** `errors.As` ile `errors.AsType` arasındaki temel fark nedir?

**S3:** `fmt.Errorf("...: %w", err)` sonrası `AsType` çalışır mı?

**S4:** `os.ErrNotExist` kontrolü için `AsType` mi `Is` mi?

**S5:** `*AppError` implement eden hata için type parameter ne olmalı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** E tipinde hata ve bool — bulunduysa `(deger, true)`, yoksa `(zero, false)`.

**C2:** AsType generic, compile-time tip güvenli, reflection kullanmaz; As pointer-to-pointer ister.

**C3:** Evet — `%w` sarma zinciri korur; AsType unwrap ederek arar.

**C4:** `errors.Is(err, os.ErrNotExist)` — sentinel karşılaştırma.

**C5:** `errors.AsType[*AppError](err)` — pointer tip.

</details>

---

## 7. Ödev

**Görev:** `ValidateUser(name string) error` fonksiyonu yaz:

- Boş isim → `&AppError{400, "isim boş olamaz"}`
- `"admin"` ismi → `&AppError{403, "ayrıcalıklı isim"}`
- Geçerli isim → `nil`

`HandleRequest(name string) (int, string)` fonksiyonu:

- `ValidateUser` hatasını `errors.AsType[*AppError]` ile yakala
- HTTP status kodu ve mesaj döndür
- Bilinmeyen hata → 500

**Başarı kriteri:** Üç senaryo (boş, admin, geçerli) doğru status döndürsün; `fmt.Errorf` ile sadece wrap et, asıl hata `AppError` olsun.

---

## Sonraki Ders

→ [Ders 1.4.4 — Generic fonksiyonlar: `func Map[T any](...)`](04-04-generic-fonksiyonlar-func-mapt-any.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
