# Ders 0.13 — Geliştirme Ortamı Kurulumu

🟢 **Seviye:** Başlangıç  
**Süre:** ~45 dakika  
**Ön koşul:** Ders 0.2 (Terminal / PowerShell)

---

## 1. Bu Nedir?

**Geliştirme ortamı**, Go kodu yazıp çalıştırmak için bilgisayarında kurduğun **araç setidir**.

Günlük hayat analojisi:

> Yemek yapmak için **ocak (Go derleyicisi)**, **bıçak seti (editör)**, **terazi (linter)**, **dijital termometre (debugger)** ve **otomatik karıştırıcı (hot reload)** lazım.  
> Malzemeler hazır değilse tarif (ders) ne kadar iyi olursa olsun yemek (program) çıkmaz.

Bu derste kuracağımız araçlar:

| Araç | Rol |
|------|-----|
| **Go 1.26.4** | Derleyici + `go` komutu |
| **VS Code** | Kod editörü |
| **Go extension** | VS Code ↔ Go köprüsü |
| **gopls** | Dil sunucusu (tamamlama, hata) |
| **dlv** | Debugger (breakpoint) |
| **air** | Hot reload (kaydet → otomatik yeniden başlat) |

---

## 2. Neden Lazım?

Ders 0.14'te ilk Go dosyanı yazacaksın. Kurulum eksikse:

- `go: command not found` → program çalışmaz
- Tamamlama yok → yavaş ve hatalı yazarsın
- Debugger yok → "neden çalışmıyor?" sorusu tahmine kalır
- Hot reload yok → her değişiklikte sunucuyu elle yeniden başlatırsın

**İyi ortam = iyi alışkanlık.** Profesyonel ekipler de aynı araçları kullanır; şimdi kur, sonraki 400+ derste tekrar kurulum derdi olmasın.

---

## 3. Nasıl Yapılır?

Tüm komutlar **Windows PowerShell** içindir. Yönetici olarak çalıştırmana gerek yok.

### Adım 1: Go 1.26.4 kurulumu

1. Tarayıcıda aç: [go.dev/dl](https://go.dev/dl/)
2. **Windows** için `go1.26.4.windows-amd64.msi` indir (64-bit Windows)
3. MSI'yi çalıştır → Next → varsayılan yolu kabul et (`C:\Program Files\Go`)
4. Kurulum bitince **tüm PowerShell pencerelerini kapat** ve yenisini aç

Doğrulama:

```powershell
go version
```

Beklenen:

```
go version go1.26.4 windows/amd64
```

`go1.26.x` (farklı patch) de çalışır; mümkünse `.4` olanı kur.

Ortam değişkenlerini kontrol:

```powershell
go env GOROOT GOPATH
```

| Değişken | Ne? |
|----------|-----|
| `GOROOT` | Go kurulum dizini (derleyici burada) |
| `GOPATH` | Eski workspace; modül modunda ikincil önemde |

Modül tabanlı projelerde (bizim eğitim) asıl önemli dosya proje kökündeki `go.mod`.

### Adım 2: VS Code kurulumu

1. [code.visualstudio.com](https://code.visualstudio.com/) → Windows installer indir
2. Kur; "Add to PATH" seçeneğini işaretle
3. VS Code'u aç

**Go eklentisi:**

1. Sol panel → Extensions (`Ctrl+Shift+X`)
2. Ara: `Go` — yayıncı: **Go Team at Google**
3. Install

İlk `.go` dosyası açtığında sağ altta "Install All" önerisi çıkabilir — **Evet** de. Bu `gopls`, `dlv` vb. kurar.

### Adım 3: Yardımcı araçları elle kur (önerilen)

VS Code otomatik kurabilir; terminalden de garantiye al:

```powershell
go install golang.org/x/tools/gopls@latest
go install github.com/go-delve/delve/cmd/dlv@latest
go install github.com/air-verse/air@latest
```

`go install` binary'leri `%USERPROFILE%\go\bin` altına koyar. Bu klasörün PATH'te olduğundan emin ol:

```powershell
go env GOPATH
# Çıktı örn: C:\Users\Pc\go
# Binary'ler: C:\Users\Pc\go\bin
```

PATH kontrolü:

```powershell
$env:Path -split ';' | Select-String 'go\\bin'
```

Görünmüyorsa PowerShell profiline ekle (bir kez):

```powershell
[Environment]::SetEnvironmentVariable(
    "Path",
    $env:Path + ";$([Environment]::GetFolderPath('UserProfile'))\go\bin",
    "User"
)
```

Terminali kapat-aç; sonra:

```powershell
gopls version
dlv version
air -v
```

### Araç özeti

| Araç | Komut | Ne için? |
|------|-------|----------|
| **gopls** | `gopls version` | Otomatik tamamlama, tanıya git, refactor |
| **dlv** | `dlv version` | Breakpoint, adım adım çalıştırma (F5 debug) |
| **air** | `air -v` | Dosya kaydedince `go run` otomatik tekrarlar |

### Adım 4: VS Code Go ayarları (opsiyonel ama faydalı)

`settings.json` (`Ctrl+,` → sağ üst `{}` ikonu):

```json
{
    "go.useLanguageServer": true,
    "go.formatTool": "goimports",
    "editor.formatOnSave": true,
    "[go]": {
        "editor.defaultFormatter": "golang.go"
    }
}
```

### Alternatif: GoLand

JetBrains **GoLand** ücretli ama güçlü bir IDE. Öğrenci lisansı varsa değerlendirilebilir. Bu eğitim **VS Code** ile anlatılır; GoLand kullanıyorsan adımlar benzer.

### Kurulum sonrası kontrol listesi

```powershell
go version          # go1.26.x
go env GOOS         # windows
gopls version       # hata vermemeli
dlv version         # hata vermemeli
air -v              # hata vermemeli
code --version      # VS Code kuruluysa
```

Hepsi yeşilse Ders 0.14'e hazırsın.

---

## 4. Dene

### Adım 1: Tek script ile doğrula

PowerShell'de sırayla çalıştır, çıktıları `kurulum-raporu.txt`'ye kopyala:

```powershell
go version
go env GOROOT GOPATH GOOS GOARCH
gopls version
dlv version
air -v
```

### Adım 2: VS Code testi

1. Masaüstünde `test-go` klasörü oluştur
2. VS Code ile aç: `code C:\Users\Pc\Desktop\test-go`
3. `hello.go` oluştur:

```go
package main

import "fmt"

func main() {
    fmt.Println("VS Code + Go hazir!")
}
```

4. Kaydet → sağ tık **Run Go File** veya terminalde `go run hello.go`
5. `fmt.Println` satırında tamamlama çıkıyor mu kontrol et

### Adım 3: PATH sorununu simüle et

```powershell
go env GOPATH
ls "$((go env GOPATH).Trim())\bin"
```

`gopls.exe`, `dlv.exe`, `air.exe` listede görünmeli.

### Adım 4: Kavram kartı

```
GOROOT = Go derleyicisinin kurulu olduğu yer
GOPATH/go/bin = go install ile kurulan araçlar
gopls = editörde akıllı yardım
dlv = breakpoint ile debug
air = kaydet-yenile
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Kurulumdan sonra `go` tanınmıyor | Terminali kapat-aç; MSI PATH ekler ama eski oturum görmez. |
| `go install` çalıştı ama `gopls` bulunamıyor | `%USERPROFILE%\go\bin` PATH'te değil; profil değişkenine ekle. |
| Eski Go sürümü kalıyor | `where.exe go` ile hangi binary çalışıyor bak; birden fazla kurulum karışabilir. |
| VS Code Go eklentisi yok | Tamamlama ve hata gösterimi çalışmaz; mutlaka kur. |
| GOPATH'e proje koyma alışkanlığı | Go 1.26'da modül modu (`go.mod`) standart; proje istediğin yerde olabilir. |
| air'i üretimde kullanma | air sadece **geliştirme** aracı; deploy'da derlenmiş binary gider. |
| Her şeyi yönetici PowerShell'de kurmak | Gerek yok; kullanıcı düzeyinde kurulum yeterli. |

---

## 6. Mini Quiz

Kendin cevapla, sonra aşağıya bak.

**S1:** `gopls` ne işe yarar?

**S2:** `dlv` ile ne yapabilirsin?

**S3:** `air` geliştirme sürecini nasıl hızlandırır?

**S4:** `GOROOT` ve `GOPATH` farkı nedir?

**S5:** Bu eğitimde hedef Go sürümü nedir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Go dil sunucusu; editörde tamamlama, tanılama, goto definition sağlar.

**C2:** Delve debugger; breakpoint koyup programı adım adım inceleyebilirsin.

**C3:** Kaynak dosya değişince sunucuyu/uygulamayı otomatik yeniden derleyip çalıştırır (hot reload).

**C4:** GOROOT Go kurulum dizini; GOPATH eski workspace ve `go install` binary hedefi (`go/bin`).

**C5:** Go 1.26.4.

</details>

---

## 7. Ödev

**Görev 1:** Tüm araçları kur ve `kurulum-raporu.txt` oluştur (`go version`, `gopls`, `dlv`, `air` çıktıları).

**Görev 2:** VS Code'da `hello.go` çalıştır; ekran görüntüsü al (terminal + editör görünsün).

**Görev 3:** Aşağıdaki tabloyu doldur:

| Araç | Kurulu mu? | Versiyon | Ne zaman kullanırım? |
|------|------------|----------|----------------------|
| Go | | | |
| gopls | | | |
| dlv | | | |
| air | | | |

**Başarı kriteri:** Yeni PowerShell açıp `go version` + `gopls version` hatasız çalışıyorsa ödev tamam.

---

## Sonraki Ders

→ [Ders 0.14 — İlk Go Dosyası: hello.go](14-ilk-go-dosyasi.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
