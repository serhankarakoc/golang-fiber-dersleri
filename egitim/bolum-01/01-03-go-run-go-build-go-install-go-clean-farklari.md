# Ders 1.1.3 — go run, go build, go install, go clean Farkları

🟢 **Seviye:** Başlangıç  
**Süre:** ~25 dakika  
**Ön koşul:** [Ders 1.1.2 — go mod init, go.mod, go.sum](01-02-go-mod-init-go-mod-go-sum-go-get-go-tidy.md)

---

## 1. Bu Nedir?

Go kaynak kodunu çalıştırmanın **dört farklı yolu** vardır. Hepsi aynı derleyiciyi kullanır ama **ne zaman, nereye, ne ürettikleri** farklıdır.

Günlük hayattan örnek:

> Yemek yapmayı düşün.  
> **go run** = Mutfakta hızlıca pişir, tabağa koy, ye, bulaşık bırakma derdi yok (geçici).  
> **go build** = Yemeği paketle, buzdolabına koy (.exe dosyası); istediğin zaman ısıt.  
> **go install** = Yemeği fabrikada üret, market rafına koy ($GOPATH/bin); her yerden eriş.  
> **go clean** = Tezgahı ve artıkları temizle (cache, eski binary).

```
go run      →  Derle + çalıştır + sil (geliştirme)
go build    →  Mevcut klasöre binary üret
go install  →  $GOPATH/bin veya $GOBIN'e binary koy
go clean    →  Derleme artıklarını temizle
```

---

## 2. Neden Lazım?

Geliştirme sırasında `go run` ile hızlı test edersin. Production'a çıkarken `go build` ile tek bir `.exe` (veya Linux binary) alırsın — Docker imajına koyarsın.

CLI aracı yazıyorsan `go install` ile sisteme global komut kurarsın. `go clean` ise disk şiştiğinde veya garip derleme hatalarında cache'i sıfırlamak için.

Fiber API projesinde genelde:
- Geliştirme: `go run cmd/api/main.go` veya `go run .`
- Deploy: `go build -o api.exe ./cmd/api`

---

## 3. Nasıl Yapılır?

### Hazırlık — örnek proje

```powershell
mkdir C:\Users\Pc\Desktop\build-dersi
cd C:\Users\Pc\Desktop\build-dersi
go mod init egitim/build-dersi
```

`main.go`:

```go
package main

import (
	"flag"
	"fmt"
	"os"
)

func main() {
	versiyon := flag.String("v", "1.0", "program sürümü")
	flag.Parse()

	fmt.Printf("Merhaba! Sürüm: %s\n", *versiyon)
	fmt.Printf("PID: %d\n", os.Getpid())
}
```

### go run — Hızlı deneme

```powershell
go run .
go run . -v 2.0
go run main.go -v beta
```

**Ne olur?** Go kaynağı geçici bir yere derler, çalıştırır, binary'yi genelde silmez ama senin klasörüne bırakmaz.

Birden fazla dosya:

```powershell
go run .
```

Tüm paketteki `.go` dosyalarını birlikte derler.

### go build — Binary üret

```powershell
go build -o merhaba.exe .
.\merhaba.exe
.\merhaba.exe -v 3.0
```

**Ne olur?** Mevcut dizinde `merhaba.exe` oluşur. `-o` vermezsen Windows'ta klasör adıyla aynı isimde `.exe` üretir (`build-dersi.exe`).

Cross-compile (Linux için derle, Windows'tan):

```powershell
$env:GOOS = "linux"
$env:GOARCH = "amd64"
go build -o merhaba-linux .
Remove-Item Env:GOOS, Env:GOARCH
```

### go install — Global binary

Önce modül yolunu anlamlı yap:

```powershell
go mod edit -module github.com/serhankarakoc/merhaba-cli
```

Sonra:

```powershell
go install .
```

Binary `$GOPATH/bin` veya `$GOBIN` altına gider:

```powershell
go env GOBIN
# boşsa:
go env GOPATH
# → C:\Users\Pc\go\bin\merhaba-cli.exe (modül adının son segmenti)
```

PATH'te `$GOPATH\bin` varsa terminalden doğrudan çalıştırırsın:

```powershell
merhaba-cli -v kurulu
```

### go clean — Temizlik

```powershell
go clean              # mevcut paketin derleme cache'ini temizler
go clean -cache       # tüm build cache (dikkat: sonraki build yavaşlar)
go clean -modcache    # indirilen modül cache'i (çok agresif)
go clean -i           # install edilmiş binary'yi de siler
```

Build sonrası oluşan dosyalar:

```powershell
go build -o test.exe .
dir test.exe
go clean
# test.exe silinmez! go clean sadece cache temizler
Remove-Item test.exe  # binary'yi elle sil
```

### Karşılaştırma tablosu

| Komut | Binary nerede? | Tipik kullanım |
|-------|----------------|----------------|
| `go run` | Geçici (genelde görünmez) | Geliştirme, hızlı test |
| `go build` | Belirttiğin `-o` yolu | Deploy, Docker, dağıtım |
| `go install` | `$GOBIN` veya `$GOPATH/bin` | CLI araçları |
| `go clean` | — | Cache/mod temizliği |

### Build bayrakları (sık kullanılan)

```powershell
go build -ldflags="-s -w" -o app.exe .    # küçük binary (debug sembolleri kes)
go build -tags dev -o app.exe .           # build tag ile koşullu derleme
go build -race -o app.exe .               # race detector (test için)
```

---

## 4. Dene

### Adım 1: Üç komutu karşılaştır

Aynı `main.go` ile sırayla:

```powershell
Measure-Command { go run . }
Measure-Command { go build -o d1.exe . ; .\d1.exe }
Measure-Command { go build -o d2.exe . ; .\d2.exe }
```

İkinci `go build` genelde daha hızlı — cache devreye girer.

### Adım 2: go install dene

```powershell
go install .
where.exe merhaba-cli   # veya modül adının son segmenti
```

Bulamazsan PATH'e `%USERPROFILE%\go\bin` ekle.

### Adım 3: Cross-compile

Linux binary üret, `file` benzeri kontrol için:

```powershell
$env:GOOS="linux"; $env:GOARCH="amd64"; go build -o app-linux .
Get-Item app-linux | Select-Object Name, Length
Remove-Item Env:GOOS, Env:GOARCH
```

### Adım 4: go clean -cache

```powershell
go clean -cache
go build -o d3.exe .
```

İlk build cache temizlendikten sonra biraz daha uzun sürer.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Production'da `go run` kullanmak | `go run` her seferinde derler; sunucuda `go build` binary'si çalıştırılır. |
| `go build` sonrası `.exe`'yi git'e commit etmek | Binary commit edilmez; CI/CD derler. |
| `go install` ile modül adını umursamamak | Binary adı modül yolunun **son segmenti**dir; anlamlı isim ver. |
| `go clean`'in `.exe`'yi sileceğini sanmak | `go clean` build cache temizler; `-o` ile oluşturduğun dosyayı silmez. |
| `go run` ile birden fazla main paketi | Aynı klasörde tek `package main` olmalı; yoksa hangi dosya belirsiz. |

---

## 6. Mini Quiz

**S1:** Geliştirme sırasında en hızlı deneme yöntemi hangisi?

**S2:** Docker imajına koyacağın binary hangi komutla üretilir?

**S3:** `go install` binary'yi nereye koyar?

**S4:** `go clean -cache` ne yapar, ne yapmaz?

**S5:** Windows'ta Linux sunucusu için binary nasıl üretilir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `go run`

**C2:** `go build` (genelde `-o` ile hedef dosya adı verilir)

**C3:** `$GOBIN` tanımlıysa oraya, değilse `$GOPATH/bin`

**C4:** Tüm derleme cache'ini temizler; oluşturulmuş `.exe` dosyalarını otomatik silmez.

**C5:** `GOOS=linux GOARCH=amd64 go build -o app .`

</details>

---

## 7. Ödev

**Görev:** "Build Matrisi" tablosu oluştur.

1. Flag destekli mini CLI yaz (`-v` ve `-isim` flag'leri).
2. Aynı kod için şu komutları çalıştır, çıktıyı ve süreyi kaydet:
   - `go run . -v 1.0 -isim Test`
   - `go build -o cli.exe .` → `.\cli.exe ...`
   - `go install .` → PATH'ten çalıştır
3. `GOOS=linux` ile cross-compile binary üret; dosya boyutunu not al.
4. Hangi senaryoda hangi komutu kullanacağını 4 maddede özetle.

**Başarı kriteri:** Üç farklı yöntemle aynı çıktıyı alabiliyorsan ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.4 — Paketler, import, main paketi](01-04-paketler-import-main-paketi-package-isimlendirme.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
