# Ders 0.14 — İlk Go Dosyası: hello.go

🟢 **Seviye:** Başlangıç  
**Süre:** ~35 dakika  
**Ön koşul:** Ders 0.13 (Go kurulu)

---

## 1. Bu Nedir?

**hello.go**, geleneksel olarak her programcının yazdığı **ilk programdır** — ekrana kısa bir mesaj basar.

Günlük hayat analojisi:

> Yeni telefon aldın; ilk iş **"Merhaba" yazıp birine göndermek** — çalıştığını anlarsın.  
> `hello.go` = Go dünyasına attığın ilk "Merhaba" mesajı.  
> Küçük görünür ama derleme, çalıştırma ve hata görme döngüsünü öğretir.

Bu eğitimde referans dosya:

```
alistirmalar/hello/hello.go
```

Proje kökünden tam yol: `C:\Users\Pc\Desktop\golang fiber\alistirmalar\hello\hello.go`

---

## 2. Neden Lazım?

Ders 0.1'de **derleyici** kavramını öğrendin. Ders 0.13'te araçları kurdun. Şimdi **fiilen**:

1. Go kaynak dosyası yazmayı
2. `go run` ile anında çalıştırmayı
3. `go build` ile `.exe` üretmeyi
4. Derleme hatasını okumayı

deneyimlemen lazım. Fiber, API, veritabanı — hepsi bu döngünün üzerine biner:

```
Yaz → Çalıştır → Hata varsa düzelt → Tekrar çalıştır
```

---

## 3. Nasıl Yapılır?

### Klasörü hazırla

PowerShell — proje köküne git:

```powershell
cd "C:\Users\Pc\Desktop\golang fiber"
mkdir -Force alistirmalar\hello
cd alistirmalar\hello
```

### Referans kod: hello.go

`alistirmalar/hello/hello.go` dosyasını oluştur (VS Code veya Not Defteri):

```go
// hello.go — ilk Go programı
// Eğitim: Go 1.26.4 + Fiber v3 — Serhan KARAKOÇ
package main

import "fmt"

func main() {
    fmt.Println("Merhaba, Go 1.26!")
    fmt.Println("Egitim: Serhan KARAKOC")
}
```

### Satır satır açıklama

| Parça | Anlam |
|-------|-------|
| `package main` | Çalıştırılabilir program; `main` paketi zorunlu |
| `import "fmt"` | Format / yazdırma standart paketi |
| `func main()` | Program giriş noktası — buradan başlar |
| `fmt.Println(...)` | Satır sonu ile ekrana yazar |

**Kurallar:**

- Çalıştırılabilir dosya → `package main` + `func main()`
- `main` fonksiyonu **küçük harf** (`Main` değil)
- Her Go dosyası bir `package` bildirimiyle başlar

### Yöntem 1: `go run` — derle ve hemen çalıştır

```powershell
go run hello.go
```

Beklenen çıktı:

```
Merhaba, Go 1.26!
Egitim: Serhan KARAKOC
```

`go run` arka planda:

```
hello.go  →  geçici derleme  →  çalıştır  →  geçici dosyayı sil
```

Geliştirme sırasında en çok bunu kullanırsın — hızlı geri bildirim.

### Yöntem 2: `go build` — kalıcı .exe üret

```powershell
go build -o hello.exe hello.go
.\hello.exe
```

| Komut | Ne yapar? | Ne zaman? |
|-------|-----------|-----------|
| `go run hello.go` | Geçici derle + çalıştır | Geliştirme, hızlı test |
| `go build -o hello.exe hello.go` | `hello.exe` oluşturur | Dağıtım, paylaşım |
| `go build .` | Klasör adıyla exe (Windows: klasör.exe) | Modül içi build |
| `go install` | `$GOPATH/bin` veya `GOBIN`'e koyar | CLI araçları (gopls, air) |

### `go run` vs `go build` — analoji

| | go run | go build |
|---|--------|----------|
| Analoji | Sıcak çay — hemen iç | Çay poşeti paketle — sonra demle |
| Diskte kalıcı exe | Hayır (geçici) | Evet (`hello.exe`) |
| Hız | Tek dosyada çok hızlı | İlk build biraz bekler |
| Deploy | Uygun değil | Sunucuya exe gönder |

### Birden fazla dosya

İleride `main.go` + `helper.go` olacak. O zaman:

```powershell
go run .
go build -o uygulama.exe .
```

Nokta (`.`) = bu klasördeki tüm `.go` dosyalarını derle.

### İlk hata deneyimi (bilerek)

`fmt.Println` satırını şöyle boz:

```go
fmt.PrintLn("Hata testi")
```

```powershell
go run hello.go
```

Derleyici büyük/küçük harf konusunda katıdır: `Println` doğru, `PrintLn` hata. Mesajı oku, düzelt, tekrar çalıştır — bu döngü günlük işin olacak.

---

## 4. Dene

### Adım 1: Referans dosyayı oluştur

`alistirmalar/hello/hello.go` dosyasını yukarıdaki kodla oluştur.

### Adım 2: go run

```powershell
cd "C:\Users\Pc\Desktop\golang fiber\alistirmalar\hello"
go run hello.go
```

Çıktıyı `notlarim.txt`'ye yapıştır.

### Adım 3: go build

```powershell
go build -o hello.exe hello.go
dir hello.exe
.\hello.exe
```

`hello.exe` boyutunu not al (birkaç MB — Go runtime dahil).

### Adım 4: Kişiselleştir

`hello.go`'yu düzenle — **adını** ve **bugünün tarihini** ekle:

```go
fmt.Println("Merhaba, ben Ali!")
fmt.Println("Tarih: 2026-06-20")
fmt.Println("Hedef: Fiber v3 ile API yazmak")
```

Tekrar `go run hello.go`.

### Adım 5: VS Code'dan çalıştır

VS Code'da `hello.go` aç → sağ üst **Run** veya `F5` (debug için dlv kullanılır — ileride).

### Adım 6: Kavram kartı

```
package main  = çalıştırılabilir program
func main()   = başlangıç noktası
go run        = hızlı dene
go build      = exe üret
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `package main` yazmamak | Çalıştırılabilir program olmaz; `go run` hata verir. |
| `func Main()` büyük M | Giriş `main` küçük harfle olmalı. |
| Dosyayı yanlış klasörde çalıştırmak | `go run` öncesinde `cd` ile `hello.go` klasörüne git. |
| `go run` ile exe arayıp bulamamak | `go run` kalıcı exe bırakmaz; exe için `go build` kullan. |
| Import kullanıp silmek | Kullanılmayan import derleme hatası; sil veya kullan. |
| Türkçe karakter path sorunu | Mümkünse proje yolunda boşluk/özel karaktere dikkat; bu projede tırnaklı `cd` kullan. |
| Her şeyi tek dosyada biriktirmek | hello.go küçük kalmalı; ileride `cmd/`, `internal/` ayıracağız. |

---

## 6. Mini Quiz

Kendin cevapla, sonra aşağıya bak.

**S1:** Çalıştırılabilir Go programı hangi package adını kullanır?

**S2:** `go run` ile `go build` arasındaki temel fark nedir?

**S3:** `fmt.Println` ne yapar?

**S4:** Program giriş noktası hangi fonksiyondur?

**S5:** Referans hello.go dosyası hangi klasördedir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `main`

**C2:** `go run` geçici derleyip çalıştırır; `go build` kalıcı `.exe` (veya binary) üretir.

**C3:** Argümanları satır sonu ile standart çıktıya (ekrana) yazar.

**C4:** `func main()` — `package main` içinde, küçük harf `main`.

**C5:** `alistirmalar/hello/hello.go`

</details>

---

## 7. Ödev

**Görev:** `hello.go`'yu şu bilgileri yazdıracak şekilde güncelle:

1. Adın soyadın
2. Bugünün tarihi
3. Bu eğitimden beklentin (1 cümle)
4. Kullandığın Go sürümü (`go version` çıktısından)

**Teknik şartlar:**

- `go run hello.go` hatasız çalışmalı
- `go build -o hello.exe hello.go` ile exe üretilmeli
- En az **4** adet `fmt.Println` satırı olsun

**Bonus:** `fmt.Printf` ile bir satırda `"Go surumu: %s\n", "go1.26.4"` formatlı yazdır.

**Başarı kriteri:** Başka klasördeyken tam yolu vererek programı çalıştırabiliyorsan (`go run` + doğru path) ödev tamam.

---

## Sonraki Ders

→ [Ders 0.15 — Proje İskeleti ve Klasör Yapısı](15-proje-iskeleti.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
