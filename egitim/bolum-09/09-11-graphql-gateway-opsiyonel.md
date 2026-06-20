# Ders 9.11 — GraphQL Gateway (Opsiyonel)

🏆 **Seviye:** Uzman (Opsiyonel)  
**Süre:** ~50 dakika  
**Ön koşul:** Ders 9.2, 9.10

---

## 1. Bu Nedir?

**GraphQL**, istemcinin tek sorguda ihtiyacı olan veriyi seçmesini sağlar. **GraphQL Gateway**, REST/gRPC backend'leri GraphQL şeması arkasında birleştirir.

```graphql
query {
  workspace(id: "ws-1") {
    name
    tasks(status: DOING) {
      title
      assignee { name }
      comments(limit: 3) { body }
    }
  }
}
```

Tek HTTP isteği; REST'te 3+ round-trip.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

- Mobil: bant genişliği tasarrufu
- Frontend ekip bağımsız sorgu şekillendirme
- BFF alternatifi
- **Opsiyonel:** TaskFlow REST yeterli; karmaşık UI'da değerlendir

---

## 3. Nasıl Yapılır?

### gqlgen ile Go GraphQL server

```powershell
go get github.com/99designs/gqlgen
gqlgen init
```

### Schema

```graphql
# graph/schema.graphqls
type Task {
  id: ID!
  title: String!
  status: TaskStatus!
  assignee: User
  comments: [Comment!]!
}

type Query {
  workspace(id: ID!): Workspace
  task(id: ID!): Task
}

type Mutation {
  createTask(input: CreateTaskInput!): Task!
}
```

### Resolver — REST backend çağrısı

```go
func (r *queryResolver) Workspace(ctx context.Context, id string) (*model.Workspace, error) {
    resp, err := r.restClient.Get("/api/v1/workspaces/" + id)
    // JSON → GraphQL model map
}
```

### DataLoader (N+1 önleme)

```go
// Batch load assignees
loader := dataloader.NewBatchedLoader(func(keys []string) []*dataloader.Result {
    users := batchGetUsers(keys)
    // ...
})
```

### Fiber ile mount

```go
import "github.com/99designs/gqlgen/graphql/handler"

srv := handler.NewDefaultServer(generated.NewExecutableSchema(...))
app.All("/graphql", adaptor.HTTPHandler(srv))
```

### Ne zaman GraphQL değil?

- Basit CRUD API
- Cache/CDN önemli (GraphQL POST cache zor)
- Ekip GraphQL deneyimsiz
- Public API (REST daha yaygın dokümantasyon)
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-11 -Force
cd alistirmalar/ders-9-11
go mod init ders-9-11
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **GraphQL Gateway (Opsiyonel)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| N+1 resolver | DataLoader |
| Derinlik/complexity sınırsız | Query depth limit |
| Auth her resolver'da | Context middleware |
| GraphQL her yere | Opsiyonel katman; REST ana API |
| Introspection prod'da açık | Kapat veya kısıtla |

---

## 6. Mini Quiz

**S1:** GraphQL N+1 problemi?

**S2:** TaskFlow için GraphQL gerekli mi?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Her task için ayrı assignee sorgusu; DataLoader ile batch.

**C2:** Opsiyonel; REST MVP için yeterli.

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Minimal GraphQL query (workspace + tasks) REST backend'e bağlı.

---

## Sonraki Ders

→ [Ders 9.12 — Kod inceleme (code review) kültürü](09-12-kod-inceleme-code-review-kulturu.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
