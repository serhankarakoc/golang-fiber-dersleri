# Ders 8.17 — OpenAPI/Swagger Dokümantasyonu

🏆 **Seviye:** Uzman  
**Süre:** ~55 dakika  
**Ön koşul:** Ders 8.9 (endpoint'ler hazır)

---

## 1. Bu Nedir?

**OpenAPI 3.1**, REST API'nin makine ve insan okunur spesifikasyonudur. **Swagger UI** bu spec'i interaktif arayüzde gösterir.

```
docs/openapi.yaml → swag init veya elle yaz → GET /docs → Swagger UI
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- Frontend/backend sözleşmesi
- Postman import
- Otomatik client SDK üretimi
- Mülakat/portfolyo: "API'm dokümante"

---

## 3. Nasıl Yapılır?

### swaggo ile annotation

```go
// cmd/api/main.go
// @title TaskFlow API
// @version 1.0
// @description Ekip görev yönetimi REST API
// @host localhost:3000
// @BasePath /api/v1
// @securityDefinitions.apikey BearerAuth
// @in header
// @name Authorization
func main() { ... }
```

```go
// internal/handler/task_handler.go

// CreateTask godoc
// @Summary      Görev oluştur
// @Tags         tasks
// @Accept       json
// @Produce      json
// @Param        workspaceID path string true "Workspace ID"
// @Param        body body CreateTaskInput true "Görev"
// @Success      201 {object} domain.Task
// @Failure      400 {object} handler.APIError
// @Failure      403 {object} handler.APIError
// @Security     BearerAuth
// @Router       /workspaces/{workspaceID}/tasks [post]
func (h *TaskHandler) Create(c fiber.Ctx) error { ... }
```

### swag kurulum

```powershell
go install github.com/swaggo/swag/cmd/swag@latest
swag init -g cmd/api/main.go -o docs/swagger
```

### Swagger UI serve

```go
import (
    swagger "github.com/swaggo/fiber-swagger"
    _ "github.com/kullanici/taskflow/docs/swagger"
)

app.Get("/docs/*", swagger.HandlerDefault)
```

### Elle openapi.yaml (alternatif)

```yaml
openapi: 3.1.0
info:
  title: TaskFlow API
  version: 1.0.0
servers:
  - url: http://localhost:3000/api/v1
paths:
  /auth/login:
    post:
      tags: [auth]
      summary: Giriş yap
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [email, password]
              properties:
                email: { type: string, format: email }
                password: { type: string, minLength: 8 }
      responses:
        '200':
          description: Token çifti
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/TokenPair'
components:
  schemas:
    TokenPair:
      type: object
      properties:
        access_token: { type: string }
        refresh_token: { type: string }
        expires_in: { type: integer }
  securitySchemes:
    BearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT
```

### CI'da spec doğrulama

```yaml
- name: Validate OpenAPI
  run: npx @redocly/cli lint docs/openapi.yaml
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `swag init` çalıştır; `docs/swagger` oluşsun.
2. http://localhost:3000/docs aç.
3. Authorize → Bearer token gir → task oluştur.
4. Eksik endpoint var mı kontrol et.
5. openapi.yaml'ı Postman'e import et.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Swagger'ı commit etmemek | `docs/swagger` veya `openapi.yaml` versiyonla |
| Annotation güncellememek | Handler değişince `swag init` |
| Response şeması eksik | `@Success` ile tip belirt |
| Security tanımı yok | BearerAuth ekle |
| v2 swagger ile fiber v3 uyumsuzluk | fiber-swagger v3 branch kullan |

---

## 6. Mini Quiz

**S1:** OpenAPI ile Swagger UI farkı?

**S2:** `@Security BearerAuth` ne yapar?

**S3:** Spec neden CI'da lint edilir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** OpenAPI spec formatı; Swagger UI onu görselleştirir.

**C2:** Endpoint'in auth gerektirdiğini belirtir; UI'da kilit ikonu.

**C3:** Geçersiz/breaking spec erken yakalanır.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Tüm endpoint'ler için swag annotation veya openapi.yaml. `/docs` UI çalışsın.

Commit: `docs: OpenAPI/Swagger documentation (ders 8.17)`

---

## Sonraki Ders

→ [Ders 8.18 — Unit + integration test suite](08-18-unit-integration-test-suite.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
