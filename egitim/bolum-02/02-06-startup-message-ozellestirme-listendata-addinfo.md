# Ders 2.2.6 — Startup message özelleştirme (ListenData, AddInfo)

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 2.2.5

---

## 1. Bu Nedir?

`ListenData` içindeki bilgilerle startup mesajını zenginleştirip `AddInfo` benzeri ek metinlerle operasyonel görünürlük artırılır.
Amaç: "sunucu açıldı" yerine "hangi mod, hangi endpoint, hangi sürüm" cevabını vermek.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

İlk 30 saniye incident triage süresi için kritiktir.
Anlamlı startup mesajı tanılama süresini azaltır.

---

## 3. Nasıl Yapılır?

```go
app.Hooks().OnListen(func(ld fiber.ListenData) error {
    fmt.Printf("[START] %s://%s:%s | app=%s
", ld.Scheme, ld.Host, ld.Port, "Egitim API")
    fmt.Println("[START] docs=/docs health=/ready version=v3")
    return nil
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
mkdir alistirmalar/ders-2-2-6 -Force
cd alistirmalar/ders-2-2-6
go mod init ders-2-2-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Startup message özelleştirme (ListenData, AddInfo)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Startup mesajına token/secrets basmak | Hassas veriyi daima gizle |
| Bilgiyi çok satıra dağıtıp okunabilirliği düşürmek | Kompakt ve sabit format kullan |

---

## 6. Mini Quiz

**S1:** ListenData ile en kritik hangi bilgi alınır?

**S2:** Startup mesajı neyi hızlandırır?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Dinlenen host/port/scheme
**C2:** Operasyonel teşhis ve doğrulama süreçlerini

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Kendi servisinin startup sözlüğünü oluştur: zorunlu 8 alan ve örnek çıktı paylaş.

---

## Sonraki Ders

→ [Ders 2.3.1 — HTTP metodları](03-01-http-metodlari-get-post-put-patch-delete-head-options-trace.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
