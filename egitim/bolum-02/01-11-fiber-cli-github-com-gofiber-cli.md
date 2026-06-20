# Ders 2.1.11 — Fiber CLI (github.com/gofiber/cli)

🟢 **Seviye:** Başlangıç  
**Süre:** 25 dk  
**Ön koşul:** 2.1.10

---

## 1. Bu Nedir?

`github.com/gofiber/cli`, Fiber ekosisteminde proje üretimi ve yardımcı komutlar için merkezi bir araçtır.

| Komut | Amaç |
|---|---|
| `fiber new` | Yeni proje iskeleti |
| `fiber help` | Komut keşfi |
| `fiber migrate --to v3` | Geçiş otomasyonu |
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

CLI, ekipte ortak başlangıç kalıbı oluşturur.
Elle kurulum farklarını azaltıp onboarding süresini düşürür.

---

## 3. Nasıl Yapılır?

```bash
go install github.com/gofiber/cli@latest
fiber help
fiber new demo-fiber-app
```

```go
// Oluşan projede import satırı v3 olmalı:
import "github.com/gofiber/fiber/v3"
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-2-1-11 -Force
cd alistirmalar/ders-2-1-11
go mod init ders-2-1-11
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Fiber CLI (github.com/gofiber/cli)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

```powershell
go run .
# veya test için:
go test -v .
```

### Adım 3 — Bilerek boz

- Import yolunu yanlış yap veya zorunlu bir config alanını sil.
- Terminal çıktısındaki hata mesajını kopyala; hangi satırda olduğunu not et.

### Adım 4 — Düzelt ve özetle

Hatayı gider. 3 cümleyle ne öğrendiğini yaz: (1) kavram, (2) hata nedeni, (3) üretimde dikkat edilecek nokta.


---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| CLI sürümünü sabitlemeden CI'da çalıştırmak | Gerekirse sürüm pinle |
| Üretilen şablonu kör kabul etmek | Kurumsal ihtiyaçlara göre sadeleştir |

---

## 6. Mini Quiz

**S1:** Fiber CLI'nin en büyük katkısı nedir?

**S2:** `fiber new` sonrası ilk kontrol ne olmalı?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Tekrarlı başlangıç adımlarını standardize etmek
**C2:** Bağımlılık ve importların v3 uyumu

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

CLI ile iki proje üret: API ve monolith. Klasör yapısı farklarını karşılaştıran kısa not yaz.

---

## Sonraki Ders

→ [Ders 2.2.1 — app.Hooks()](02-01-app-hooks-ne-ise-yarar.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
