# Ders 1.1.2 — go mod init, go.mod, go.sum, go get, go tidy

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** [Ders 1.1.1 — Go Ekosistemi](01-01-go-ekosistemi-derleyici-go-araci-goroot-gopath-modul-sistemi.md)

---

## 1. Bu Nedir?

**Go modül dosyaları**, projenin kimliğini ve kullandığı dış paketlerin (bağımlılıkların) kaydını tutar.

Günlük hayattan örnek:

> Bir yemek tarifi kitabı düşün.  
> **go.mod** = kitabın kapağı + "bu tarifler için şu malzemeler lazım" listesi.  
> **go.sum** = market fişi — hangi malzemeyi hangi markadan, hangi partiden aldığının kriptografik kanıtı.  
> **go get** = markete gidip yeni malzeme getirmek.  
> **go tidy** = dolabı düzenlemek — kullanılmayan malzemeyi çıkar, eksik olanı ekle.

```
go mod init   →  Yeni tarif defteri aç
go.mod        →  Proje adı + bağımlılık listesi
go.sum        →  Güvenlik kontrol fişi
go get        →  Paket ekle/güncelle
go tidy       →  Listeyi gerçek kodla senkronize et
```

---

## 2. Neden Lazım?

Fiber API projesi yazarken `github.com/gofiber/fiber/v3` gibi dış paketler kullanacaksın. Bu paketler:

- `go.mod`'a **hangi sürüm** gerektiğini yazar,
- `go.sum`'a **indirilen dosyanın hash'ini** kaydeder (supply chain güvenliği),
- `go tidy` ile **kullanılmayan bağımlılıkları temizler**.

Modül dosyaları olmadan `go build` çalışmaz. Takım çalışmasında herkes aynı sürümleri kullanır — "bende çalışıyor" sorunu azalır.

---

## 3. Nasıl Yapılır?

### go mod init — Projeyi başlat

```powershell
mkdir C:\Users\Pc\Desktop\modul-dersi
cd C:\Users\Pc\Desktop\modul-dersi
go mod init github.com/serhankarakoc/modul-dersi
```

Oluşan `go.mod`:

```
module github.com/serhankarakoc/modul-dersi

go 1.26
```

### go get — Bağımlılık ekle

Önce basit bir program yaz:

```go
package main

import (
	"fmt"

	"golang.org/x/text/cases"
	"golang.org/x/text/language"
)

func main() {
	caser := cases.Title(language.Turkish)
	fmt.Println(caser.String("istanbul büyükşehir"))
}
```

Henüz `go get` yapmadan `go run .` dersen Go otomatik indirir. Elle eklemek için:

```powershell
go get golang.org/x/text@v0.22.0
```

`go.mod` güncellenir:

```
module github.com/serhankarakoc/modul-dersi

go 1.26

require golang.org/x/text v0.22.0
```

`go.sum` dosyası da oluşur — içinde `h1:` ile başlayan hash satırları vardır:

```
golang.org/x/text v0.22.0 h1:abc123...
golang.org/x/text v0.22.0/go.mod h1:def456...
```

### go get — Sürüm seçenekleri

```powershell
go get golang.org/x/text@latest     # en son sürüm
go get golang.org/x/text@v0.21.0    # belirli sürüm
go get -u golang.org/x/text         # minor/patch güncelle
go get -u=patch ./...               # sadece patch güncelle
```

### go tidy — Temizlik ve senkronizasyon

Koddan bir import'u silersen `go.mod`'da gereksiz satır kalabilir. `go tidy` bunu düzeltir:

```powershell
go mod tidy
```

Ne yapar?

1. Kaynak kodundaki tüm `import`'ları tarar.
2. Eksik bağımlılığı `go.mod`'a ekler.
3. Kullanılmayan bağımlılığı `go.mod`'dan çıkarır.
4. `go.sum`'ı günceller.

### go mod verify — Bütünlük kontrolü

```powershell
go mod verify
```

Çıktı `all modules verified` ise cache'deki modüller bozulmamış demektir.

### go mod graph — Bağımlılık ağacı

```powershell
go mod graph | Select-Object -First 10
```

Hangi paketin hangi pakete bağlı olduğunu gösterir — debug için faydalı.

### go mod why — Neden bu bağımlılık var?

```powershell
go mod why golang.org/x/text/language
```

Cevap: hangi import zinciri bu paketi projene soktu.

---

## 4. Dene

### Adım 1: Sıfırdan proje

```powershell
mkdir C:\Users\Pc\Desktop\mod-tidy-alistirma
cd C:\Users\Pc\Desktop\mod-tidy-alistirma
go mod init alistirma/mod-tidy
```

### Adım 2: İki bağımlılıklı kod yaz

`main.go`:

```go
package main

import (
	"fmt"
	"strings"

	"golang.org/x/text/cases"
	"golang.org/x/text/language"
)

func main() {
	s := "  merhaba modül dünyası  "
	fmt.Println("Trim:", strings.TrimSpace(s))
	fmt.Println("Başlık:", cases.Title(language.Turkish).String(strings.TrimSpace(s)))
}
```

```powershell
go mod tidy
go run .
```

### Adım 3: Import sil, tidy çalıştır

`strings` import'unu ve kullanımını sil. `go mod tidy` çalıştır. `go.mod`'da `strings` zaten standart kütüphane olduğu için değişiklik olmaz — ama `golang.org/x/text` hâlâ durmalı.

Sonra `golang.org/x/text` import'unu da sil, sadece `fmt.Println("test")` bırak. `go mod tidy` sonrası `require` bloğu kaybolmalı.

### Adım 4: go.sum farkını gözlemle

```powershell
git init
git add go.mod go.sum main.go
git diff go.sum
```

`go.sum`'ı versiyon kontrolüne eklemeyi alışkanlık haline getir.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `go.sum`'ı `.gitignore`'a eklemek | `go.sum` commit edilmeli; güvenlik bütünlüğü için gerekli. |
| `go.mod`'u elle düzenleyip `go tidy` çalıştırmamak | Elle düzenleme sonrası mutlaka `go mod tidy` veya `go build` ile doğrula. |
| `go get` ile `@latest` kullanıp test etmemek | Major sürüm atlama kırılmaya yol açabilir; CI'da sabit sürüm tercih et. |
| Modül adını `mod init` sonrası değiştirmek | Mümkün ama import yolları değişir; baştan doğru isim ver. |
| Vendor kullanmadan offline build beklemek | Offline için `go mod vendor` + `go build -mod=vendor` gerekir. |

---

## 6. Mini Quiz

**S1:** `go.mod` ile `go.sum` arasındaki fark nedir?

**S2:** `go mod tidy` hangi iki işi yapar?

**S3:** `go get github.com/gofiber/fiber/v3@v3.0.0` ne yapar?

**S4:** `go.sum` dosyasını git'e commit etmeli miyiz? Neden?

**S5:** Koddan bir import sildiğinde hangi komutu çalıştırmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `go.mod` proje modül yolunu ve gerekli bağımlılık sürümlerini listeler; `go.sum` indirilen modüllerin kriptografik hash'lerini tutar.

**C2:** Eksik bağımlılıkları ekler, kullanılmayan bağımlılıkları kaldırır.

**C3:** Fiber v3 paketinin 3.0.0 sürümünü indirir ve `go.mod`'a yazar.

**C4:** Evet. Takımın ve CI'ın aynı bütünlük kontrolünü yapması için.

**C5:** `go mod tidy`

</details>

---

## 7. Ödev

**Görev:** Mini "Bağımlılık Laboratuvarı" projesi oluştur.

1. `go mod init github.com/<kullanici-adin>/bagimlilik-lab`
2. `golang.org/x/text` paketini kullanan bir program yaz (Türkçe büyük/küçük harf dönüşümü yeterli).
3. `go mod tidy` çalıştır; `go.mod` ve `go.sum` içeriğini incele.
4. Bir import'u bilerek sil, `go mod tidy` öncesi/sonrası `go.mod` farkını not al.
5. `go mod why` ile bağımlılık zincirini raporla.

**Başarı kriteri:** `go mod verify` başarılı ve program Türkçe karakterli çıktı üretiyorsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.3 — go run, go build, go install, go clean farkları](01-03-go-run-go-build-go-install-go-clean-farklari.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
