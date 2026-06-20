# Ders 1.1.6 — Yorum Satırları, gofmt, goimports

🟢 **Seviye:** Başlangıç  
**Süre:** ~25 dakika  
**Ön koşul:** [Ders 1.1.5 — Exported vs Unexported](01-05-disa-aktarilan-exported-vs-ic-unexported-isimler-buyuk-kucuk-harf-kurali.md)

---

## 1. Bu Nedir?

Go kodunu okunabilir ve tutarlı tutmak için üç araç kullanırsın: **yorumlar**, **gofmt**, **goimports**.

Günlük hayattan örnek:

> Bir dergi editörü düşün.  
> **Yorum** = kenar notu ("bu paragraf neden var?").  
> **gofmt** = yazım kuralları editörü (noktalama, girinti, satır uzunluğu).  
> **goimports** = kaynakça editörü (kullanılmayan referansı sil, eksik kaynağı ekle).

```
// yorum       →  İnsan (ve go doc) için açıklama
gofmt           →  Kod biçimini standartlaştırır
goimports       →  import satırlarını düzenler + gofmt uygular
```

### Yorum türleri

```go
// Tek satır yorum — en yaygın

/*
 Çok satırlı yorum
 Genelde uzun açıklama veya geçici kod kapatma için
*/
```

---

## 2. Neden Lazım?

Takım projesinde herkesin kodu **aynı formatta** olursa diff'ler temiz kalır, code review kolaylaşır. Go topluluğunda **gofmt tartışması yoktur** — `gofmt -w .` çalıştırırsın.

`go doc` exported fonksiyonların **hemen üstündeki** yorumu okur — Fiber handler'larını dokümante ederken bu kalıbı kullanırsın.

İsimlendirme kuralları (Go convention):
- Paket adı: kısa, küçük harf, tek kelime (`handler`, `auth`)
- Exported: `MixedCaps` veya `MixedCaps` (`GetUser`, `HTTPClient`)
- Unexported: `mixedCaps` (`getUser`, `parseBody`)
- Kısaltma: `URL`, `ID`, `HTTP` (tamamı büyük veya tamamı küçük: `urlParsers` değil `URLParsers`)

---

## 3. Nasıl Yapılır?

### Örnek dosya — biçimsiz kod

`main.go` (bilerek kötü yazılmış):

```go
package main
import "fmt"
import "strings"
func main(){
mesaj:="  Merhaba GO Dünyası  "
temiz:=strings.TrimSpace(mesaj)
fmt.Println(temiz)
}
```

### gofmt — biçimlendir

```powershell
gofmt -d main.go    # farkı göster (dry-run)
gofmt -w main.go    # dosyayı düzelt
```

Sonuç:

```go
package main

import "fmt"
import "strings"

func main() {
	mesaj := "  Merhaba GO Dünyası  "
	temiz := strings.TrimSpace(mesaj)
	fmt.Println(temiz)
}
```

Tüm proje için:

```powershell
gofmt -w .
```

### goimports — import düzenle

`goimports` ayrı kurulur:

```powershell
go install golang.org/x/tools/cmd/goimports@latest
```

Kullanım:

```powershell
goimports -w main.go
```

Ne yapar?
1. Kullanılmayan import'u siler.
2. Eksik import'u ekler (paket adından tahmin eder).
3. Import'ları gruplar: standart kütüphane → boş satır → harici.
4. `gofmt` uygular.

Örnek — `strings` kullanımını sil:

```go
package main

import (
	"fmt"
	"strings"
)

func main() {
	fmt.Println("Sadece fmt")
}
```

`goimports -w main.go` sonrası `strings` import'u kaybolur.

### Godoc yorumu — exported fonksiyon

`mathutil/topla.go`:

```go
package mathutil

// Topla, a ve b tamsayılarının toplamını döndürür.
// Sıfır veya negatif değerlerde de aritmetik toplama uygulanır.
func Topla(a, b int) int {
	return a + b
}
```

Terminalde:

```powershell
go doc mathutil.Topla
```

### İsimlendirme örnekleri

```go
// İyi
type UserRepository struct{}
func (r *UserRepository) FindByID(id int) (*User, error)

// Kötü
type user_repository struct{}      // Go stili değil
func (r *user_repository) find_by_id() {}  // snake_case kullanma
```

---

## 4. Dene

### Adım 1: Bilerek dağınık kod yaz

```go
package main
import "fmt"
import "os"
func main(){fmt.Println(os.Getenv("PATH")[:20])}
```

### Adım 2: gofmt uygula

```powershell
gofmt -w main.go
type main.go
```

### Adım 3: goimports dene

Yeni import ekle ama kullanma:

```go
import (
	"fmt"
	"time"
)
```

```powershell
goimports -w main.go
```

`time` silinmiş olmalı.

### Adım 4: Editor entegrasyonu

VS Code / Cursor'da **Format on Save** + **goimports** organizasyonu aç. Kaydettiğinde otomatik düzenlenir.

### Adım 5: go vet (bonus)

```powershell
go vet ./...
```

Biçimden farklı olarak mantık hatalarını arar (bu dersin odağı değil ama alışkanlık olarak çalıştır).

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| gofmt'i "isteğe bağlı" sanmak | Go projelerinde gofmt zorunlu sayılır; CI'da kontrol edilir. |
| Her satıra yorum yazmak | `i++ // i'yi artır` gereksiz; kod kendini anlatmalı. |
| Exported fonksiyona yorum yazmamak | `go doc` ve IDE tooltip boş kalır. |
| snake_case isimlendirme | Go'da `MixedCaps` / `mixedCaps` kullan. |
| goimports kurulu değilken import'u elle yönetmek | `go install golang.org/x/tools/cmd/goimports@latest` kur. |

---

## 6. Mini Quiz

**S1:** `gofmt -w .` ne yapar?

**S2:** goimports, gofmt'ten farklı olarak ekstra ne yapar?

**S3:** `go doc` hangi yorumları okur?

**S4:** Exported değişken/fonksiyon isimlendirme kuralı nedir?

**S5:** Kullanılmayan import bırakırsan ne olur?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Mevcut dizindeki Go dosyalarını Go standart biçimine göre yeniden yazar.

**C2:** Import ekleme/silme ve import gruplama.

**C3:** Exported ismin hemen üstündeki yorum satırlarını.

**C4:** `MixedCaps` — ilk harf büyük (exported olduğu için).

**C5:** Derleme hatası: `imported and not used`.

</details>

---

## 7. Ödev

**Görev:** "Biçim ve Dokümantasyon" paketi.

1. Bilerek kötü biçimlendirilmiş 2 dosyalı mini proje oluştur.
2. `gofmt -w .` ve `goimports -w .` uygula; önce/sonra diff'i kaydet.
3. En az 2 exported fonksiyona godoc yorumu yaz; `go doc` çıktısını ekle.
4. İsimlendirme tablosu yap: 5 iyi isim, 5 kötü isim + açıklama.

**Başarı kriteri:** `go vet ./...` temiz ve tüm exported fonksiyonlarda doc yorumu varsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.7 — Değişkenler: var, :=, const, iota](01-07-degiskenler-var-sabitler-const-iota.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
