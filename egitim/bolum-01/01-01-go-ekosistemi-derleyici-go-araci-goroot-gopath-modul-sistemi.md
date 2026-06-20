# Ders 1.1.1 — Go Ekosistemi: GOROOT, GOPATH, go tool, Modül Sistemi

🟢 **Seviye:** Başlangıç  
**Süre:** ~25 dakika  
**Ön koşul:** [Ders 0.13 — Go Kurulumu](../bolum-00/13-go-kurulumu.md) (Go 1.26.4 kurulu olmalı)

---

## 1. Bu Nedir?

**Go ekosistemi**, Go dilini çalıştırmak ve projeler geliştirmek için gereken tüm araçların, klasörlerin ve kuralların bütünüdür.

Günlük hayattan örnek:

> Bir mutfak düşün. **GOROOT** = mutfağın kendisi (ocak, fırın, bıçak seti — Go'nun kurulu olduğu yer).  
> **GOPATH** = eski usul depo (2018 öncesi tüm malzemeleri buraya koyardın).  
> **Modül sistemi** = modern market alışverişi (her proje kendi `go.mod` listesiyle bağımsız alışveriş yapar).  
> **go tool** = baş aşçı; derleme, test, formatlama gibi işleri yönetir.

```
GOROOT     →  Go kurulumu (derleyici, standart kütüphane)
GOPATH     →  Eski proje/depo alanı (hâlâ bazı cache'ler burada)
Modül      →  Proje kimliği + bağımlılık listesi (go.mod)
go komutu    →  Hepsini yöneten ana arac
```

### Temel kavramlar

| Kavram | Ne işe yarar? |
|--------|---------------|
| **GOROOT** | Go'nun kurulu olduğu dizin. Derleyici (`go`), standart kütüphane burada. |
| **GOPATH** | Eski `$GOPATH/src` düzeni. Modüllerle artık proje konumu serbest. |
| **GOMODCACHE** | İndirilen modüllerin cache'lendiği yer (`go env GOMODCACHE`). |
| **go tool** | `go build`, `go test`, `go fmt` gibi alt komutların toplamı. |
| **Modül sistemi** | Her projenin `go.mod` dosyasıyla kimlik ve bağımlılık yönetimi. |

---

## 2. Neden Lazım?

Go ile Fiber API yazarken şunları bilmen gerekir:

- **Derleyici nerede?** → `GOROOT` — `go version` çalışmıyorsa PATH veya kurulum sorunu var.
- **Bağımlılıklar nereye iniyor?** → `GOMODCACHE` — disk dolduğunda temizlik buradan yapılır.
- **Proje neden her yerde açılabiliyor?** → Modül sistemi sayesinde `$GOPATH/src/github.com/...` zorunluluğu kalktı.

2018 öncesi Go geliştiricileri projelerini `GOPATH/src` altına koymak zorundaydı. Bugün `Desktop/projelerim/api` gibi istediğin yere koyabilirsin — yeter ki klasörde `go.mod` olsun.

---

## 3. Nasıl Yapılır?

### go env — Ortam değişkenlerini gör

PowerShell'de şunları çalıştır:

```powershell
go env GOROOT
go env GOPATH
go env GOMODCACHE
go env GOVERSION
```

Örnek çıktı (seninkiler farklı olabilir):

```
C:\Program Files\Go
C:\Users\Pc\go
C:\Users\Pc\go\pkg\mod
go1.26.4
```

Tüm değişkenleri JSON olarak almak için:

```powershell
go env -json
```

Belirli bir değişkeni ayarlamak (geçici, sadece o terminal oturumu):

```powershell
$env:GOOS = "linux"      # hedef işletim sistemi
$env:GOARCH = "amd64"    # hedef mimari
go env GOOS GOARCH
```

Kalıcı ayar için `go env -w` kullanılır:

```powershell
go env -w GOPROXY=https://proxy.golang.org,direct
go env GOPROXY
```

### go tool — Alt araçlar

`go` komutu aslında birçok aracın kapısıdır:

```powershell
go tool list          # kullanılabilir araçları listeler
go tool compile -V    # derleyici sürümü
go tool dist list     # desteklenen GOOS/GOARCH çiftleri
```

### Modül sistemi — Proje kimliği

Bir proje klasöründe:

```powershell
go mod init github.com/serhankarakoc/ilk-projem
```

Bu komut `go.mod` dosyası oluşturur:

```
module github.com/serhankarakoc/ilk-projem

go 1.26
```

Modül yolu, projenin **kimlik kartı**dır. GitHub'a push etmesen bile `example.com/egitim/ders01` gibi benzersiz bir isim ver.

### GOROOT vs GOPATH vs Modül — Karşılaştırma

| | GOROOT | GOPATH | Modül (go.mod) |
|---|---|---|---|
| Ne tutar? | Go kurulumu | Eski src/bin/pkg | Proje + bağımlılıklar |
| Değiştirilir mi? | Hayır (kurulum yolu) | Nadiren | Her proje için evet |
| 2026'da zorunlu mu? | Evet | Hayır (cache için kullanılır) | Evet |

### Go kodunda ortam bilgisini okuma

Go programı çalışırken kendi ortamını okuyabilir:

```go
package main

import (
	"fmt"
	"runtime"
)

func main() {
	fmt.Println("Go sürümü:", runtime.Version())
	fmt.Println("İşletim sistemi:", runtime.GOOS)
	fmt.Println("Mimari:", runtime.GOARCH)
	fmt.Println("CPU sayısı:", runtime.NumCPU())
}
```

Çalıştır:

```powershell
go run main.go
```

Çıktı örneği:

```
Go sürümü: go1.26.4
İşletim sistemi: windows
Mimari: amd64
CPU sayısı: 8
```

---

## 4. Dene

### Adım 1: Ortam envanterini çıkar

PowerShell'de şu komutları sırayla çalıştır ve çıktıları bir not defterine kopyala:

```powershell
go version
go env GOROOT GOPATH GOMODCACHE GOVERSION GOPROXY
```

### Adım 2: Modül cache'ini keşfet

```powershell
go env GOMODCACHE
explorer (go env GOMODCACHE)
```

Klasörde indirilmiş modül sürümlerini görürsün. Henüz `go get` yapmadıysan boş veya az dosya olabilir — sorun değil.

### Adım 3: Mini proje oluştur

```powershell
mkdir C:\Users\Pc\Desktop\go-ekosistem-dersi
cd C:\Users\Pc\Desktop\go-ekosistem-dersi
go mod init egitim/ders-1-1-1
```

`runtime` örneğini `main.go` olarak kaydet ve `go run .` ile çalıştır.

### Adım 4: Kavram eşleştirmesi

Şu soruları kendin cevapla:

- `GOROOT` senin bilgisayarında hangi yol?
- `GOPATH` ile `GOMODCACHE` aynı şey mi?
- Modül sistemi olmasaydı projeyi nereye koymak zorunda kalırdın?

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| "GOPATH ayarlamadan Go çalışmaz" | Go 1.16+ modül modunda varsayılan olarak çalışır. GOPATH otomatik atanır. |
| "Projeyi mutlaka GOPATH/src altına koymalıyım" | Modül sistemiyle proje konumu serbesttir. |
| "GOROOT'u elle değiştireyim" | GOROOT'u değiştirmeyin; Go kurulumu bozulur. PATH'e `GOROOT/bin` eklenmesi yeterli. |
| "go mod init yapmadan kod yazabilirim" | GO111MODULE=on (varsayılan) ile modül dışı proje desteklenmez; `go mod init` şart. |
| "go env -w ile her şeyi değiştirebilirim" | Sadece belirli değişkenler yazılabilir (GOPROXY, GOFLAGS vb.). GOROOT yazılamaz. |

---

## 6. Mini Quiz

Kendin cevapla, sonra aşağıya bak.

**S1:** GOROOT neyi temsil eder?

**S2:** Modül sistemi gelmeden önce Go projeleri nereye konurdu?

**S3:** `go env GOMODCACHE` komutu ne döndürür?

**S4:** `go mod init example.com/proje` ne oluşturur?

**S5:** `runtime.GOOS` program çalışırken ne bilgisini verir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Go derleyicisinin ve standart kütüphanenin kurulu olduğu kök dizin.

**C2:** `$GOPATH/src/<modül-yolu>/` altına.

**C3:** İndirilen üçüncü parti modüllerin disk üzerindeki cache dizini.

**C4:** Proje kökünde `go.mod` dosyası; içinde `module example.com/proje` satırı.

**C5:** Programın çalıştığı işletim sistemini (ör. `windows`, `linux`, `darwin`).

</details>

---

## 7. Ödev

**Görev:** "Go Ortam Raporu" adlı bir metin dosyası oluştur.

1. Bilgisayarında şu komutların çıktısını kaydet:
   - `go version`
   - `go env GOROOT GOPATH GOMODCACHE GOVERSION GOPROXY GO111MODULE`
2. Her değişkeni **kendi cümlelerinle** açıkla (kopyala-yapıştır değil).
3. `runtime` paketini kullanan mini bir `main.go` yaz; çıktısını rapora ekle.
4. GOROOT, GOPATH ve modül sisteminin farkını 3 maddelik özet yaz.

**Başarı kriteri:** Bir arkadaşına "Go projemi neden istediğim klasöre koyabiliyorum?" sorusunu 1 dakikada anlatabiliyorsan ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.2 — go mod init, go.mod, go.sum, go get, go tidy](01-02-go-mod-init-go-mod-go-sum-go-get-go-tidy.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
