# Ders 2.6.5 — Services — bağımlılık ve yaşam döngüsü yönetimi

🟡 **Seviye:** Orta  
**Süre:** 45 dk  
**Ön koşul:** 2.6.4

---

## 1. Bu Nedir?

Fiber v3 `Services` API'si DI benzeri servis kaydı, çözümleme ve yaşam döngüsü (init/start/stop) yönetir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Handler içinde `db := open()` anti-pattern'i test edilebilirliği öldürür.
Services ile bağımlılıklar merkezi ve mock'lanabilir olur.

---

## 3. Nasıl Yapılır?

```go
type UserRepo interface {
    Find(id int) (string, error)
}

type userRepo struct{}

func (r userRepo) Find(id int) (string, error) {
    return "Ali", nil
}

func main() {
    app := fiber.New()
    app.Services().Register(UserRepo(userRepo{}))

    app.Get("/users/:id", func(c fiber.Ctx) error {
        repo := app.Services().Get(UserRepo(nil)).(UserRepo)
        name, _ := repo.Find(1)
        return c.JSON(fiber.Map{"name": name})
    })
    app.Listen(":3000")
}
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
mkdir alistirmalar/ders-2-6-5 -Force
cd alistirmalar/ders-2-6-5
go mod init ders-2-6-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **bağımlılık ve yaşam döngüsü yönetimi** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Service'i her istekte yeniden register | Startup'ta bir kez kaydet |
| Interface yerine concrete type inject | Test için interface tercih et |

---

## 6. Mini Quiz

**S1:** Services ne sağlar?

**S2:** Handler'da repo nasıl alınır?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** DI ve lifecycle yönetimi
**C2:** `app.Services().Get(...)`

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

DB + Cache servislerini Register et; handler'lar interface üzerinden kullansın.

---

## Sonraki Ders

→ [Ders 2.6.6 — DependsOn](06-06-service-bagimliliklari-dependson.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
