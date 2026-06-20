# Ders 2.2.3 — OnPreShutdown / OnPostShutdown — kapanış sırası

🟡 **Seviye:** Orta  
**Süre:** 30 dk  
**Ön koşul:** 2.2.2

---

## 1. Bu Nedir?

Kapanış hook'ları, servis dururken işlerin kontrollü bitirilmesini sağlar.
`OnPreShutdown` kapanmadan hemen önce, `OnPostShutdown` kapandıktan sonra çalışır.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Graceful shutdown yapılmazsa yarım işlem, açık bağlantı ve veri kaybı riski oluşur.
Kapanış sırası üretim güvenilirliğinin parçasıdır.

---

## 3. Nasıl Yapılır?

```go
h := app.Hooks()

h.OnPreShutdown(func() error {
    fmt.Println("db pool kapatiliyor")
    return db.Close()
})

h.OnPostShutdown(func() error {
    fmt.Println("kapanis tamamlandi")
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
mkdir alistirmalar/ders-2-2-3 -Force
cd alistirmalar/ders-2-2-3
go mod init ders-2-2-3
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **kapanış sırası** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Kapanışta uzun bloklayan iş yapmak | Timeout ve context ile sınırla |
| Kaynak kapatma hatalarını yok saymak | Hata takibi ve alarm ekle |

---

## 6. Mini Quiz

**S1:** OnPreShutdown ne zaman çalışır?

**S2:** Neden kapanış sırası kritiktir?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Sunucu kapanmadan hemen önce
**C2:** Kaynak sızıntısı ve veri kaybını engeller

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Kapanış playbook'u hazırla: hangi kaynağı hangi sırada kapattığını maddeler halinde yaz.

---

## Sonraki Ders

→ [Ders 2.2.4 — OnListen](02-04-onlisten-sunucu-basladiginda.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
