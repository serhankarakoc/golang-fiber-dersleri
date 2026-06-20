# Ders 5.5.6 — Email gönderme job'u örneği

🔴 **Seviye:** İleri  
**Süre:** ~45 dk  
**Ön koşul:** Ders 5.5.5

---

## 1. Bu Nedir?

**Email job**, kullanıcı kayıt, şifre sıfırlama gibi olaylarda SMTP/API üzerinden mail gönderimini async yapar. Fiber handler kuyruğa yazar; worker `net/smtp` veya SendGrid/Resend API çağırır.

Bu ders Bölüm 5 kapanışı — queue + worker + template birleşimi.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

SMTP sync handler'da:

- 2–5 sn gecikme kullanıcıya
- SMTP timeout tüm request'i etkiler
- Retry logic handler'da karmaşık

---

## 3. Nasıl Yapılır?

### Job payload

```go
type EmailJob struct {
    ID      string `json:"id"`
    To      string `json:"to"`
    Subject string `json:"subject"`
    Body    string `json:"body"`
}
```

### Fiber — kuyruğa al

```go
app.Post("/users/register", func(c fiber.Ctx) error {
    var in struct{ Email, Name string `json:"email,name"` }
    if err := c.Bind().Body(&in); err != nil {
        return err
    }
    job := EmailJob{
        ID: uuid.NewString(), To: in.Email,
        Subject: "Hoş geldin", Body: fmt.Sprintf("Merhaba %s", in.Name),
    }
    payload, _ := json.Marshal(job)
    if err := nc.Publish("email.send", payload); err != nil {
        return err
    }
    return c.Status(201).JSON(fiber.Map{"ok": true})
})
```

### Worker — SMTP (dev: Mailhog)

```go
func sendSMTP(job EmailJob) error {
    addr := "localhost:1025" // Mailhog
    msg := []byte(fmt.Sprintf("To: %s\r\nSubject: %s\r\n\r\n%s", job.To, job.Subject, job.Body))
    return smtp.SendMail(addr, nil, "noreply@app.local", []string{job.To}, msg)
}

nc.Subscribe("email.send", func(m *nats.Msg) {
    var job EmailJob
    if json.Unmarshal(m.Data, &job) != nil {
        return
    }
    if err := sendSMTP(job); err != nil {
        slog.Error("email fail", slog.String("id", job.ID), slog.Any("err", err))
        // retry / DLQ stratejisi
    }
})
```

| Ortam | Araç |
|-------|------|
| Dev | Mailhog |
| Prod | SendGrid, SES, Resend |
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-5-6 -Force
cd alistirmalar/ders-5-5-6
go mod init ders-5-5-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Email gönderme job'u örneği** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| SMTP sync handler | Queue + worker |
| HTML injection template | Escape user name |
| Secret SMTP repo'da | Env / secret manager |
| Retry sınırsız | Max retry + DLQ |

---

## 6. Mini Quiz

**S1:** Email neden async?

**S2:** Mailhog ne?

**S3:** DLQ ne?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** SMTP latency ve timeout izolasyonu
**C2:** Dev SMTP test yakalayıcı
**C3:** Başarısız mesajların ayrı kuyruğu

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Register → NATS → SMTP worker uçtan uca demo; Mailhog ekran notu + hata retry planı.

---

## Sonraki Ders

→ [Bölüm 5 README](README.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
