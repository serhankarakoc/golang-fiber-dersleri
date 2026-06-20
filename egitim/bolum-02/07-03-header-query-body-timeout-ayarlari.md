# Ders 2.7.3 — Header, query, body, timeout ayarları

🟡 **Seviye:** Orta  
**Süre:** 35 dk  
**Ön koşul:** 2.7.2

---

## 1. Bu Nedir?

Client seviyesinde default header/timeout; istek seviyesinde `client.Config` ile override: `AddHeader`, `Param`, `PathParam`, `SetTimeout`.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Auth token tüm isteklere client'ta; tek seferlik timeout istek config'te.
Yanlış timeout upstream outage'ta goroutine birikimine yol açar.

---

## 3. Nasıl Yapılır?

```go
cc := client.New().
    SetBaseURL("https://api.example.com").
    AddHeader("Authorization", "Bearer TOKEN").
    SetTimeout(3 * time.Second)

resp, err := cc.Get("/search", client.Config{
    Param: map[string]string{"q": "fiber", "limit": "10"},
    AddHeader: map[string]string{"X-Trace": "abc"},
    SetTimeout: 1 * time.Second, // bu istek icin override
})
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.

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
mkdir alistirmalar/ders-2-7-3 -Force
cd alistirmalar/ders-2-7-3
go mod init ders-2-7-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Header, query, body, timeout ayarları** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Global timeout=0 — sınırsız bekleme | Her client için makul default timeout |
| Query için body göndermek | GET'te Param/Query kullan |

---

## 6. Mini Quiz

**S1:** Query param config?

**S2:** Timeout override?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `Param: map[string]string`
**C2:** client.Config.SetTimeout

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Retry'sız client wrapper: default 5s timeout + per-request override.

---

## Sonraki Ders

→ [Ders 2.7.4 — Streaming response](07-04-streaming-response-body.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
