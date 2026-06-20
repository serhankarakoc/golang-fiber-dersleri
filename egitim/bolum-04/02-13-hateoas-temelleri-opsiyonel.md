# Ders 4.2.13 — HATEOAS temelleri (opsiyonel)

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.2.12

---

## 1. Bu Nedir?

**HATEOAS** (Hypermedia as the Engine of Application State), yanıtta ilgili aksiyonların **link** olarak verilmesidir.

```json
{
  "id": 42,
  "title": "Fiber öğren",
  "_links": {
    "self": {"href": "/v1/tasks/42"},
    "assignee": {"href": "/v1/users/3"},
    "complete": {"href": "/v1/tasks/42/complete", "method": "POST"}
  }
}
```
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

İstemci URL'leri hardcode etmez; API evrim geçirince linkler güncellenir. Tam REST ideali hypermedia içerir; pratikte birçok API sadece JSON döner.

---

## 3. Nasıl Yapılır?

```go
type TaskResponse struct {
    ID     int64       `json:"id"`
    Title  string      `json:"title"`
    Links  TaskLinks   `json:"_links"`
}

type TaskLinks struct {
    Self     Link `json:"self"`
    Assignee Link `json:"assignee,omitempty"`
}

type Link struct {
    Href   string `json:"href"`
    Method string `json:"method,omitempty"`
}

func toTaskResponse(t *repository.Task, baseURL string) TaskResponse {
    return TaskResponse{
        ID: t.ID, Title: t.Title,
        Links: TaskLinks{
            Self: Link{Href: fmt.Sprintf("%s/v1/tasks/%d", baseURL, t.ID)},
        },
    }
}
```
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-2-13 -Force
cd alistirmalar/ders-4-2-13
go mod init ders-4-2-13
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **HATEOAS temelleri (opsiyonel)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Her yanıtta aşırı link | Sadece anlamlı ilişkiler |
| Relative vs absolute URL karışıklığı | Base URL config'ten |
| Link method belirtmemek | Non-GET aksiyonlarda method ekle |
| HATEOAS'ı zorunlu sanmak | Opsiyonel; ekip kararı |

---

## 6. Mini Quiz

**S1:** HATEOAS amacı?

**S2:** _links self ne?

**S3:** Neden opsiyonel?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İstemciye navigasyon linkleri sağlamak
**C2:** Kaynağın kendi URL'i
**C3:** Basit JSON API'ler çoğu zaman yeterli

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

Task listesinde her öğeye self link ekle; README'de HATEOAS kullanıp kullanmadığını ve nedenini açıkla.

---

## Sonraki Ders

→ [Ders 4.2.14 — Swagger](02-14-api-dokumantasyonu-swagger-openapi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
