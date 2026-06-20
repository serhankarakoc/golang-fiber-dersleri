# Ders 2.4.15 — SendStream, SendStreamWriter, buffered streaming

🟡 **Seviye:** Orta  
**Süre:** 40 dk  
**Ön koşul:** 2.4.14

---

## 1. Bu Nedir?

Büyük veya sürekli üretilen yanıtlar `SendStream` ve `SendStreamWriter` ile parça parça yazılır; buffered streaming bellek baskısını azaltır.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Tüm response'u bellekte biriktirmek OOM riski taşır.
Log tail, CSV export, AI token stream gibi senaryolar streaming gerektirir.

---

## 3. Nasıl Yapılır?

```go
app.Get("/stream", func(c fiber.Ctx) error {
    return c.SendStreamWriter(func(w *bufio.Writer) {
        for i := 0; i < 5; i++ {
            fmt.Fprintf(w, "chunk-%d\n", i)
            w.Flush()
            time.Sleep(200 * time.Millisecond)
        }
    })
})

app.Get("/reader", func(c fiber.Ctx) error {
    r := strings.NewReader("uzun icerik...")
    return c.SendStream(r)
})
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).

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
mkdir alistirmalar/ders-2-4-15 -Force
cd alistirmalar/ders-2-4-15
go mod init ders-2-4-15
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **SendStream, SendStreamWriter, buffered streaming** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Flush etmeden buffer'da tutmak | Gerçek zamanlı akış için periyodik flush |
| Stream bitmeden handler return etmemek | Writer callback tamamlanana kadar bekle |

---

## 6. Mini Quiz

**S1:** SendStream ne zaman?

**S2:** SendStreamWriter avantajı?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** io.Reader kaynağından doğrudan aktarım
**C2:** Buffered kontrollü yazım ve flush

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

10.000 satırlık CSV'yi SendStreamWriter ile üret; bellek profilini not al.

---

## Sonraki Ders

→ [Ders 2.4.16 — SendEarlyHints](04-16-sendearlyhints-http-103.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
