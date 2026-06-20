# Ders 4.1.10 — air — hot reload geliştirme

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.1.9

---

## 1. Bu Nedir?

**air**, Go dosyalarında değişiklik algılandığında uygulamayı otomatik yeniden derleyip başlatır.

**Benzetme:** Canlı yayın provası — her düzeltmede 'yeniden başlat' tuşuna basmana gerek kalmaz.

TaskFlow geliştirirken `air` ile `go run` yerine hot reload kullanırsın.
Günlük hayat analojisi:

> Restoran **menüsü ve sipariş sistemi** gibidir: her yemek (kaynak) belirli kodla (`/tasks`) sipariş edilir; garson tutarlı cevap verir (HTTP status + JSON envelope). Menü değişince versiyon numarası (`/v1`) güncellenir.


---

## 2. Neden Lazım?

Her kod değişikliğinde Ctrl+C + go run 30 sanat kaybettirir. air ile döngü: kaydet → otomatik rebuild → test et. Geliştirme hızı artar.

---

## 3. Nasıl Yapılır?

```toml
# .air.toml
root = "."
tmp_dir = "tmp"

[build]
  cmd = "go build -o ./tmp/taskflow ./cmd/api"
  bin = "./tmp/taskflow"
  include_ext = ["go", "tpl", "tmpl", "html"]
  exclude_dir = ["tmp", "vendor", "migrations"]
  delay = 1000

[log]
  time = true
```

```bash
go install github.com/air-verse/air@latest
air
```

`.gitignore`:
```
tmp/
```
### Üretim ipuçları

- Tutarlı hata envelope: `{success, error: {code, message}}`.
- Pagination'da cursor tercih et; büyük offset'ler DB'yi yorar.
- Breaking change → yeni API versiyonu; eskiyi deprecation header ile bildir.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-1-10 -Force
cd alistirmalar/ders-4-1-10
go mod init ders-4-1-10
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **hot reload geliştirme** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| tmp/ klasörünü commit etmek | .gitignore'a ekle |
| Production'da air kullanmak | Sadece geliştirme aracı |
| migrate SQL'ini include etmek | exclude_dir ile migrations hariç tut |
| air olmadan ekip standardı belirsiz | README'de dev komutu: air veya make dev |

---

## 6. Mini Quiz

**S1:** air ne zaman tetiklenir?

**S2:** tmp_dir neden gerekli?

**S3:** air vs go run farkı?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İzlenen dosyalarda değişiklik algılandığında
**C2:** Derlenmiş binary geçici dizinde tutulur
**C3:** air otomatik yeniden başlatır; go run manuel

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Makefile'a `make dev-air` ekle: docker-up sonrası air çalışsın. Ekip README'sine geliştirme akışını yaz.

---

## Sonraki Ders

→ [Ders 4.2.1 — REST prensipleri](02-01-rest-prensipleri-kaynak-temsil-durumsuzluk.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
