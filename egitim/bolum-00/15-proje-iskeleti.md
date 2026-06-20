# Ders 0.15 — Proje İskeleti ve Klasör Yapısı

🟢 **Seviye:** Başlangıç  
**Süre:** ~40 dakika  
**Ön koşul:** Ders 0.14

---

## 1. Bu Nedir?

**Proje iskeleti**, kod dosyalarını **belirli klasörlere** yerleştirme düzenidir. Tek `main.go` dosyasıyla başlarsın; proje büyüyünce **mutfak dağınık** olur — proje iskeleti her şeyin yerini bilir.

Günlük hayat analojisi:

> Büyük bir restoran:
> - **cmd/** = müşterinin kapısı (sipariş alınan giriş — `main`)
> - **internal/** = sadece bu restoranın mutfağı (dışarıdan erişilmez)
> - **pkg/** = franchise'e satılan hazır soslar (başkaları kullanabilir)
> - **config/** = menü fiyat listesi ve çalışma saatleri
>
> Dağınık çekmece = 6 ay sonra "bu fonksiyon nerede?" kabusu.

Bu dersle **TaskFlow API** ve tüm eğitim projesi için temel yapıyı kuruyoruz.

---

## 2. Neden Lazım?

Ders 0.14'te tek dosyalı `hello.go` yazdın. Gerçek API'de:

- HTTP handler'lar
- İş kuralları (service)
- Veritabanı sorguları (repository)
- Yapılandırma (config)
- Migration dosyaları

hepsi bir arada olursa **bakım imkânsız** hale gelir.

| Dağınık proje | İskeletli proje |
|---------------|-----------------|
| 3000 satır `main.go` | `cmd/api/main.go` 50 satır |
| Herkes her yere import | `internal` dışarı kapalı |
| Test yazmak zor | Katman katman test |
| Yeni geliştirici kaybolur | Klasör adı = sorumluluk |

Go topluluğunun yaygın düzeni (**Standard Go Project Layout** ilhamlı) bu eğitimde temel alınır.

---

## 3. Nasıl Yapılır?

### Hedef klasör yapısı

```
golang-fiber/
├── cmd/
│   └── api/
│       └── main.go          # Uygulama giriş noktası (ileride)
├── internal/                # Dışa kapalı — sadece bu modül
│   ├── handler/             # HTTP katmanı (Fiber route'lar)
│   ├── service/             # İş kuralları
│   └── repository/          # Veritabanı erişimi
├── pkg/                     # Başka projelerin import edebileceği paketler
├── config/                  # Yapılandırma dosyaları / struct
├── migrations/              # SQL migration (ileride)
├── alistirmalar/            # Ders alıştırmaları (hello.go vb.)
├── go.mod                   # Modül tanımı
├── go.sum                   # Bağımlılık checksum (ileride oluşur)
└── README.md
```

### Klasör anlamları

| Klasör | Ne konur? | Kim erişir? |
|--------|-----------|-------------|
| `cmd/` | `main` paketleri; `main.go` giriş | Çalıştırılabilir binary |
| `internal/` | Handler, service, repo | **Sadece** bu modül (`go mod` path) |
| `pkg/` | Paylaşılabilir yardımcılar | Dış projeler import edebilir |
| `config/` | `.env` örnekleri, config struct | Uygulama başlangıcı |
| `migrations/` | `001_init.sql` gibi dosyalar | Migration aracı |

**`internal` sihri:** Go derleyicisi, `internal` dışından yapılan import'u **reddeder**. Yanlışlıkla iç kodu dışarı açamazsın.

### Adım 1: Proje köküne git

```powershell
cd "C:\Users\Pc\Desktop\golang fiber"
```

### Adım 2: Go modülünü başlat

```powershell
go mod init github.com/serhankarakoc/golang-fiber
```

Bu komut `go.mod` dosyası oluşturur:

```go
module github.com/serhankarakoc/golang-fiber

go 1.26.4
```

| Kavram | Anlam |
|--------|-------|
| `module` satırı | Projenin benzersiz adı (import path) |
| `go 1.26.4` | Minimum Go toolchain sürümü |

Kendi GitHub kullanıcı adın farklıysa path'i değiştir:

```powershell
go mod init github.com/KULLANICI_ADIN/golang-fiber
```

**Önemli:** Modül path'i gerçek GitHub repo olmak zorunda değil; yerel geliştirme için isim standardı.

### Adım 3: Klasörleri oluştur

```powershell
mkdir cmd\api, internal\handler, internal\service, internal\repository, pkg, config, migrations
```

PowerShell eski sürümde hata verirse tek tek:

```powershell
New-Item -ItemType Directory -Force -Path cmd\api, internal\handler, internal\service, internal\repository, pkg, config, migrations
```

### Adım 4: Placeholder main.go (opsiyonel)

`cmd/api/main.go` — ileride Fiber burada başlayacak:

```go
// cmd/api/main.go — giriş noktası (şimdilik iskelet)
package main

import "fmt"

func main() {
    fmt.Println("TaskFlow API iskeleti hazir — Fiber Bolum 2'de gelecek")
}
```

Çalıştırma:

```powershell
go run ./cmd/api
```

Modül kökünden `./cmd/api` paket yolunu belirtir — `go.mod` sayesinde import'lar çözülür.

### Katmanlı mimari önizleme

İleride istek akışı:

```
HTTP isteği
    ↓
handler/     ← Fiber route, JSON bind, status code
    ↓
service/     ← İş kuralları, validasyon
    ↓
repository/  ← SQL sorguları
    ↓
PostgreSQL
```

Şimdilik boş klasörler yeterli — Bölüm 4'te dolduracağız.

### go.mod ve go.sum

| Dosya | Ne zaman? |
|-------|-----------|
| `go.mod` | `go mod init` ile oluşur |
| `go.sum` | `go get` / build sonrası bağımlılık checksum |

`go.sum`'ı elle düzenleme; Git'e commit edilir (bütünlük için).

### Yapıyı doğrula

```powershell
go mod verify
tree /F cmd internal
```

`go mod verify` modül bütünlüğünü kontrol eder (bağımlılık yoksa hızlı geçer).

---

## 4. Dene

### Adım 1: Modül oluştur

```powershell
cd "C:\Users\Pc\Desktop\golang fiber"
go mod init github.com/serhankarakoc/golang-fiber
type go.mod
```

`go 1.26.4` (veya kurulu sürümün) görünmeli.

### Adım 2: Klasör ağacı

Yukarıdaki `mkdir` komutunu çalıştır. VS Code'da Explorer'da ağacı kontrol et.

### Adım 3: cmd/api çalıştır

`cmd/api/main.go` placeholder kodunu yaz; çalıştır:

```powershell
go run ./cmd/api
```

### Adım 4: internal kuralını anla

Şu cümleyi `notlarim.txt`'ye yaz:

```
internal/ = sadece github.com/serhankarakoc/golang-fiber modülü import edebilir
pkg/      = herkes import edebilir
cmd/      = main() burada, ince tutulur
```

### Adım 5: hello.go ile ilişki

Ders 0.14'teki `alistirmalar/hello/hello.go` ayrı mini program — modül dışı alıştırma. Asıl API `cmd/api` altında büyüyecek.

### Adım 6: Kontrol listesi

```
□ go.mod var
□ cmd/api/ var
□ internal/handler, service, repository var
□ pkg/, config/, migrations/ var
□ go run ./cmd/api çalışıyor
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Her şeyi kök `main.go`'da toplamak | `cmd/api/main.go` ince kalmalı; mantık `internal/`'da. |
| `internal`'i `pkg` sanmak | `internal` dış projeden import **edilemez** (Go kuralı). |
| `go mod init` yapmamak | Import path çözülmez; `go get` / build hata verir. |
| Modül adında boşluk | `golang fiber` değil; `golang-fiber` gibi path-safe isim. |
| `cmd` içine iş mantığı yazmak | `cmd` sadece wiring/başlatma; logic `internal/service`. |
| Klasörü oluşturup boş bırakınca silmek | Boş klasörler Git'te tutulması için `.gitkeep` konabilir (opsiyonel). |
| go.mod'u .gitignore'a koymak | `go.mod` ve `go.sum` versiyon kontrolünde olmalı. |

---

## 6. Mini Quiz

Kendin cevapla, sonra aşağıya bak.

**S1:** `cmd/` klasörü ne için kullanılır?

**S2:** `internal/` ile `pkg/` arasındaki temel fark nedir?

**S3:** `go mod init` ne oluşturur?

**S4:** API giriş noktası bu projede hangi dosyada olacak?

**S5:** Handler → service → repository sırası ne anlama gelir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Çalıştırılabilir uygulamaların `main` paketleri; her alt klasör bir binary hedefi.

**C2:** `internal` sadece aynı modül içinden import edilebilir; `pkg` dış projelerle paylaşılabilir.

**C3:** `go.mod` dosyası; modül path ve Go sürümünü tanımlar.

**C4:** `cmd/api/main.go`

**C5:** Katmanlı mimari: HTTP → iş kuralları → veritabanı; sorumluluklar ayrılır.

</details>

---

## 7. Ödev

**Görev 1:** Tam iskeleti oluştur (`go mod init` + tüm klasörler).

**Görev 2:** `README.md`'ye (proje kökünde) şu tabloyu ekle veya güncelle:

| Klasör | Açıklama |
|--------|----------|
| cmd/api | Fiber sunucu giriş noktası |
| internal/handler | HTTP handler'lar |
| internal/service | İş kuralları |
| internal/repository | DB erişimi |
| pkg | Paylaşılabilir paketler |
| config | Yapılandırma |
| migrations | SQL migration |
| alistirmalar | Ders alıştırmaları |

**Görev 3:** `cmd/api/main.go` placeholder'ını çalıştırıp çıktı ekran görüntüsü al.

**Görev 4 (Git):** Değişiklikleri commit'le:

```powershell
git add go.mod cmd internal pkg config migrations README.md
git status
git commit -m "Proje iskeleti ve go mod init"
```

Git henüz yoksa Ders 0.3'ü hatırla; en azından klasör yapısını tamamla.

**Başarı kriteri:** `go run ./cmd/api` modül kökünden hatasız çalışıyorsa ve klasör ağacı yukarıdaki gibi ise ödev tamam.

---

## Bölüm 0 Tamamlandı

Tebrikler! Terminal, HTTP, JSON, REST, Go, Fiber seçimi, ortam kurulumu, ilk program ve proje iskeleti hazır.

**Kontrol listesi:**

- [ ] Terminal / PowerShell kullanabiliyorum
- [ ] HTTP method ve status code biliyorum
- [ ] JSON okuyup yazabiliyorum
- [ ] REST endpoint mantığını anlıyorum
- [ ] Go 1.26.4 + gopls + dlv + air kurulu
- [ ] `hello.go` çalıştırdım
- [ ] Proje iskeleti ve `go.mod` hazır

---

## Sonraki Ders

→ [Bölüm 1 — Go 1.26.4: Sıfırdan Uzmanlığa](../bolum-01/README.md)  
→ İlk ders: [1.1.1 — Go ekosistemi](../bolum-01/01-01-go-ekosistemi-derleyici-go-araci-goroot-gopath-modul-sistemi.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
