# Ders 1.1.4 — Paketler, import, main Paketi

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** [Ders 1.1.3 — go run, go build, go install](01-03-go-run-go-build-go-install-go-clean-farklari.md)

---

## 1. Bu Nedir?

Go'da **her `.go` dosyası bir pakete aittir**. Paket, birlikte çalışan kod parçalarının adlandırılmış grubudur.

Günlük hayattan örnek:

> Bir apartman düşün.  
> **Paket** = daire (mutfak, yatak odası, banyo — her biri farklı işlev).  
> **import** = komşu daireye ziyarete gitmek ("mutfaktan tencere al").  
> **main paketi** = apartmanın giriş kapısı — program buradan başlar.  
> **package adı** = dairenin tabelası (`kitchen`, `bedroom`).

```
package main     →  Çalıştırılabilir program (main() fonksiyonu şart)
package utils    →  Kütüphane paketi (main() olmaz)
import "fmt"     →  fmt paketindeki fonksiyonları kullan
```

### Paket kuralları (kısa)

- Aynı klasördeki tüm `.go` dosyaları **aynı package** satırına sahip olmalı.
- `package main` + `func main()` = çalıştırılabilir program.
- Paket adı genelde **klasör adıyla aynı** (küçük harf, tek kelime tercih).
- Import yolu = modül yolu + alt klasör: `github.com/user/proje/internal/auth`

---

## 2. Neden Lazım?

Fiber projesi tek dosyadan ibaret değildir. Tipik yapı:

```
cmd/api/main.go          → package main (giriş)
internal/handler/user.go → package handler
internal/service/user.go → package service
```

Paketler kodu **mantıksal parçalara** böler. `import` ile sadece ihtiyacın olanı kullanırsın. `main` paketi programın başlangıç noktasıdır — sunucuyu burada ayağa kaldırırsın.

---

## 3. Nasıl Yapılır?

### Proje yapısı oluştur

```powershell
mkdir C:\Users\Pc\Desktop\paket-dersi
cd C:\Users\Pc\Desktop\paket-dersi
go mod init egitim/paket-dersi
mkdir mathutil
```

### Kütüphane paketi — mathutil/topla.go

```go
package mathutil

// Topla iki tamsayıyı toplar.
func Topla(a, b int) int {
	return a + b
}

// Carp iki tamsayıyı çarpar.
func Carp(a, b int) int {
	return a * b
}
```

### main paketi — main.go

```go
package main

import (
	"fmt"

	"egitim/paket-dersi/mathutil"
)

func main() {
	toplam := mathutil.Topla(10, 25)
	urun := mathutil.Carp(4, 7)

	fmt.Printf("Toplam: %d\n", toplam)
	fmt.Printf("Çarpım: %d\n", urun)
}
```

Çalıştır:

```powershell
go run .
```

Çıktı:

```
Toplam: 35
Çarpım: 28
```

### Import alias (takma ad)

Uzun paket adları için:

```go
import (
	m "egitim/paket-dersi/mathutil"
)

func main() {
	fmt.Println(m.Topla(1, 2))
}
```

### Nokta import — sadece init() için

```go
import _ "net/http/pprof"  // yan etki: pprof endpoint kaydı
```

Bu derste detaya girmiyoruz; sadece böyle bir sözdizimi olduğunu bil.

### Standart kütüphane import

```go
import (
	"fmt"
	"strings"
	"time"
)
```

Go kurulumuyla gelir; `go get` gerekmez.

### Harici paket import

```go
import "github.com/gofiber/fiber/v3"
```

Modül cache'den veya indirilerek gelir; `go.mod`'a yazılır.

### Aynı pakette birden fazla dosya

`mathutil/ortalama.go` ekle:

```go
package mathutil

func Ortalama(degerler ...int) float64 {
	if len(degerler) == 0 {
		return 0
	}
	toplam := 0
	for _, v := range degerler {
		toplam += v
	}
	return float64(toplam) / float64(len(degerler))
}
```

`main.go`'da import değişmeden kullan:

```go
fmt.Println(mathutil.Ortalama(10, 20, 30)) // 20
```

Go aynı paketteki **tüm dosyaları** birleştirir.

### package vs klasör adı farklı olabilir (ama yapma)

```go
// dosya: mathutil/hesap.go
package calculator  // klasör mathutil, paket calculator
```

Import yolu klasöre göre: `egitim/paket-dersi/mathutil`  
Kullanım: `mathutil.Topla` değil, `calculator.Topla` — kafa karıştırır. **Klasör adı = paket adı** kuralına uy.

---

## 4. Dene

### Adım 1: İki paketli proje kur

Yukarıdaki `mathutil` + `main` yapısını oluştur. `go run .` ile test et.

### Adım 2: Yeni fonksiyon ekle

`mathutil` paketine `Fark(a, b int) int` ekle (büyükten küçüğü çıkar). `main`'den çağır.

### Adım 3: Yanlış paket adı dene

Bir dosyada `package mathutil2` yaz. `go build` hatasını oku:

```
found packages mathutil and mathutil2 in ...
```

Hatayı düzelt.

### Adım 4: Import döngüsü fark et

`mathutil` içinden `main` paketini import etmeye çalış — Go buna izin vermez. Bağımlılık yönü: `main` → `mathutil`, tersi olmaz.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Her dosyada farklı `package` adı | Aynı klasör = aynı paket adı zorunlu. |
| Kütüphane paketinde `func main()` | Sadece `package main`'de `main()` olur. |
| Import yolunu klasör yerine paket adıyla yazmak | Import **modül yolu/klasör**; paket adı değil. |
| Kullanılmayan import bırakmak | Derleme hatası: `imported and not used`. Sil veya `_` kullan. |
| `main` paketini başka yerden import etmek | `main` import edilemez; executable pakettir. |

---

## 6. Mini Quiz

**S1:** Çalıştırılabilir Go programı hangi paket adını kullanır?

**S2:** `import "egitim/paket-dersi/mathutil"` satırında yol neye göre belirlenir?

**S3:** Aynı paketteki iki `.go` dosyası birbirinin fonksiyonlarını görebilir mi?

**S4:** `package main` olmayan bir pakette `main()` fonksiyonu olursa ne olur?

**S5:** Kullanılmayan import neden derleme hatası verir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `package main` (ve `func main()` gerekli).

**C2:** `go.mod` içindeki modül yolu + alt klasör yoluna göre.

**C3:** Evet; aynı paket tek bir birim gibi derlenir.

**C4:** `go build`/`go run` executable üretemez; `main` redeclared veya unused main hatası alınabilir.

**C5:** Go, gereksiz bağımlılığı ve ölü kodu erken yakalamak için zorunlu kılar.

</details>

---

## 7. Ödev

**Görev:** Mini "Hesap Makinesi" paket yapısı.

1. `go mod init github.com/<adın>/hesap`
2. `calc/` paketi: `Topla`, `Cikar`, `Carp`, `Bol` (bölme: sıfıra bölme kontrolü, hata döndür).
3. `main.go`: kullanıcıdan iki sayı al (şimdilik sabit değer de olur), dört işlemi yazdır.
4. `calc/` paketini en az **iki ayrı `.go` dosyasına** böl (ör. aritmetik + yardımcı).
5. Proje ağacını çiz ve hangi paketin kimi import ettiğini belirt.

**Başarı kriteri:** `go run .` hatasız çalışıyor ve en az iki dosyalı `calc` paketi varsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.5 — Exported vs Unexported — Büyük/Küçük Harf Kuralı](01-05-disa-aktarilan-exported-vs-ic-unexported-isimler-buyuk-kucuk-harf-kurali.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
