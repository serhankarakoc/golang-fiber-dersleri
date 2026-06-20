# Ders 2.1.10 — fiber migrate --to v3 CLI geçiş aracı

🟢 **Seviye:** Başlangıç  
**Süre:** 30 dk  
**Ön koşul:** 2.1.9

---

## 1. Bu Nedir?

`fiber migrate --to v3`, kod tabanındaki bilinen dönüşümlerin bir kısmını otomatikleştiren CLI aracıdır.
Elle geçiş yükünü azaltır ama nihai doğrulama yine geliştiricide kalır.
Günlük hayat analojisi:

> Kütüphane **katalog + raflar** gibidir: migration katalog kartını günceller, repository kitabı raftan alır, transaction "ya hepsini ödünç ver ya hiçbirini" kuralını uygular. SQL injection, katalog yerine rastgele rafa koşmaktır.


---

## 2. Neden Lazım?

Büyük projede manuel arama-değiştir kırılgan ve zaman alıcıdır.
CLI, tekrarlı işi hızlandırır; ekip standardı sağlar.

---

## 3. Nasıl Yapılır?

```bash
# örnek akış
go install github.com/gofiber/cli@latest
fiber migrate --to v3
go test ./...
```

```go
import "github.com/gofiber/fiber/v3"
```
### Üretim ipuçları

- Connection pool `MaxConns` değerini DB limitinin altında tut.
- Migration'ları CI'da otomatik çalıştır; prod'da manuel onaylı.
- Repository'de ham SQL; iş kuralı service katmanında kalsın.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-2-1-10 -Force
cd alistirmalar/ders-2-1-10
go mod init ders-2-1-10
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **fiber migrate --to v3 CLI geçiş aracı** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Migration dosyasını düzenleyip tekrar çalıştırmak | Yeni migration ekle; eski dosyayı değiştirme |
| N+1 sorgu (döngüde tek tek SELECT) | JOIN veya `WHERE id IN (...)` ile toplu çek |
| CLI çalıştırıp test etmeden merge etmek | Her zaman test + smoke kontrol yap |
| Aracın her şeyi çözmesini beklemek | Elle review zorunludur |

---

## 6. Mini Quiz

**S1:** `fiber migrate --to v3` neyi hızlandırır?

**S2:** Neden yine manuel review gerekir?

**S3:** Parametreli sorgu neden şart?

**S4:** Repository pattern'in amacı?

**S5:** Transaction ne zaman gerekir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Bilinen dönüşümlerin otomasyonunu
**C2:** Araç kapsamı sınırlı, davranış garantilemez

**C3:** SQL injection saldırısını önler; kullanıcı girdisi SQL parçası olamaz.
**C4:** DB erişimini iş kurallarından ayırır; testte mock'lanabilir.
**C5:** Birden fazla yazma atomik olmalıysa (para transferi, sipariş+stok).

</details>

---

## 7. Ödev

Migration sonrası çıkan değişikliklerden 5 adedini seç; neden otomatik, neden manuel gerektiğini not et.

---

## Sonraki Ders

→ [Ders 2.1.11 — Fiber CLI](01-11-fiber-cli-github-com-gofiber-cli.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
