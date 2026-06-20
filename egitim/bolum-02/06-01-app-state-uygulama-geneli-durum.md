# Ders 2.6.1 — app.State() — uygulama geneli durum

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.5.10

---

## 1. Bu Nedir?

`app.State()` tek process içinde uygulama geneli key-value durum sağlar; istekler arası paylaşılan cache, sayaç veya feature flag tutmak için kullanılır.
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

Global değişken yerine Fiber yönetimli state daha kontrollü lifecycle sunar.
Prefork/coklu process'te yeterli değildir — SharedState gerekir.

---

## 3. Nasıl Yapılır?

```go
app := fiber.New()

app.Hooks().OnListen(func(_ fiber.ListenData) error {
    app.State().Set("started_at", time.Now().Unix())
    return nil
})

app.Get("/uptime-meta", func(c fiber.Ctx) error {
    started, _ := app.State().Get("started_at")
    return c.JSON(fiber.Map{"started_at": started})
})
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
mkdir alistirmalar/ders-2-6-1 -Force
cd alistirmalar/ders-2-6-1
go mod init ders-2-6-1
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **uygulama geneli durum** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| State'i prefork ortamında source of truth sanmak | Çoklu process için SharedState kullan |
| Büyük objeleri state'te tutmak | Memory leak — TTL veya external store |

---

## 6. Mini Quiz

**S1:** app.State() kapsamı?

**S2:** Prefork'ta alternatif?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Tek Fiber app process'i
**C2:** SharedState + SharedStorage

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

In-memory feature flag'i State ile yönet; admin endpoint ile toggle et.

---

## Sonraki Ders

→ [Ders 2.6.2 — SharedState](06-02-sharedstate-prefork-safe-coklu-process-durum.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
