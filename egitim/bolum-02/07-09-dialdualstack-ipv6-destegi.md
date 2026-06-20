# Ders 2.7.9 — DialDualStack — IPv6 desteği

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.7.8

---

## 1. Bu Nedir?

`DialDualStack` client'ın IPv4 ve IPv6 üzerinden bağlantı kurmasını sağlar; dual-stack ortamlarda doğru adres ailesi seçimi Happy Eyeballs benzeri davranışla iyileşir.
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

Saf IPv4 client IPv6-only veya dual-stack hedeflerde bağlantı hatası verir.
Modern hosting IPv6 desteği gerektirir.

---

## 3. Nasıl Yapılır?

```go
cc := client.New(client.Config{
    DialDualStack: true,
    SetTimeout:    5 * time.Second,
})

resp, err := cc.Get("https://ipv6.google.com")
if err != nil {
    log.Println("ipv6 erisim:", err)
}
defer resp.Close()
```
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.

### HTTP testi (`app.Test`)

Sunucuyu ayağa kaldırmadan handler'ı doğrula:

```go
func TestEndpoint(t *testing.T) {
    app := fiber.New()
    // route tanımını buraya kopyala

    req := httptest.NewRequest(http.MethodGet, "/", nil)
    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != http.StatusOK {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }
}
```


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-2-7-9 -Force
cd alistirmalar/ders-2-7-9
go mod init ders-2-7-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **IPv6 desteği** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| IPv6 DNS yokken dual stack beklemek | Altyapı IPv6 hazır mı kontrol et |
| DialDualStack'i latency fix sanmak | Asıl kazanç connectivity; ölçümle doğrula |

---

## 6. Mini Quiz

**S1:** DialDualStack ne sağlar?

**S2:** Ne zaman açılır?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** IPv4/IPv6 birlikte dial
**C2:** Dual-stack network ve IPv6 hedefler

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Client config profili: prod (dual stack), dev (IPv4 only) — farkları README'ye yaz.

---

## Sonraki Ders

→ [Modül 2.8 — Storage](08-01-fiber-storage-arayuzu.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
