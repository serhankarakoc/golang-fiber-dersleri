# Ek L — Sık Karşılaşılan Hatalar ve Çözümleri (50 Madde)

📎 **Seviye:** Referans | **Ön koşul:** Bölüm 0–8

---

## 1. Bu Nedir?

Go + Fiber + TaskFlow geliştirirken en sık görülen **50 hata** ve pratik çözümleri.

---

## 2. Neden Lazım?

- Saatler süren debug'ı dakikaya indirir
- Code review checklist
- Yeni başlayanlar için tuzak haritası

---

## 3. 50 Hata ve Çözüm

### Go genel (1–10)

| # | Hata | Çözüm |
|---|------|-------|
| 1 | `:=` ile zaten tanımlı değişken | `=` kullan veya yeni isim |
| 2 | Nil pointer panic | Nil check; constructor'da initialize |
| 3 | Unused import | `goimports` veya sil |
| 4 | Shadowed variable | `go vet`; farklı isim |
| 5 | Goroutine leak | `context` cancel; `defer wg.Done()` |
| 6 | `range` loop variable capture | Go 1.22+ otomatik; öncesi `v := v` |
| 7 | `json` unmarshal sessiz fail | Error kontrol et |
| 8 | `defer` döngü içinde birikme | Fonksiyona çıkar |
| 9 | Integer overflow | `int64` veya `math` |
| 10 | `panic` production'da | Error return |

### Fiber v3 (11–20)

| # | Hata | Çözüm |
|---|------|-------|
| 11 | `fiber/v2` import | `fiber/v3` |
| 12 | `*fiber.Ctx` v3'te | `fiber.Ctx` interface |
| 13 | `BodyParser` kaldırıldı | `c.Bind().Body(&v)` |
| 14 | Middleware sırası yanlış | Auth önce; logger en başta |
| 15 | `c.JSON` sonra `c.Send` | Tek response; erken return |
| 16 | Route param boş | Path pattern `:id` kontrol |
| 17 | 404 custom handler yok | `fiber.Config{ErrorHandler}` |
| 18 | CORS preflight fail | `OPTIONS` + Allow-Headers |
| 19 | SSE flush unutma | `c.Flush()` her event |
| 20 | `Listen` blocking | Ayrı goroutine veya main son |

### Veritabanı (21–30)

| # | Hata | Çözüm |
|---|------|-------|
| 21 | SQL injection | Parametreli sorgu `$1` |
| 22 | Connection leak | `defer rows.Close()` |
| 23 | `pgx` context yok | `Query(ctx, ...)` |
| 24 | Migration sırası | Parent tablo önce |
| 25 | N+1 sorgu | JOIN veya batch |
| 26 | Transaction unutma | Çok adımlı write'ta `tx` |
| 27 | Pool tükenmesi | `MaxConns` ayarla |
| 28 | `NULL` scan hata | `sql.NullString` veya pointer |
| 29 | Timezone kayması | `TIMESTAMPTZ` + UTC |
| 30 | Unique violation | `ON CONFLICT` veya önce kontrol |

### Auth & güvenlik (31–40)

| # | Hata | Çözüm |
|---|------|-------|
| 31 | JWT secret kısa | Min 32 karakter |
| 32 | Şifre düz metin | bcrypt hash |
| 33 | RBAC sadece frontend | Backend middleware |
| 34 | IDOR (başka workspace) | `workspace_id` filtresi |
| 35 | Token expiration yok | `exp` claim |
| 36 | Refresh plain DB | Hash sakla |
| 37 | Rate limit yok login'de | limiter middleware |
| 38 | CORS `*` + credentials | Spesifik origin |
| 39 | Log'da PII/secret | Maskele veya çıkar |
| 40 | `.env` commit | `.gitignore` |

### DevOps & test (41–50)

| # | Hata | Çözüm |
|---|------|-------|
| 41 | Test DB = prod | Ayrı test DB |
| 42 | `-race` hiç çalıştırmama | CI'da zorunlu |
| 43 | Docker `localhost` container'da | Service adı |
| 44 | Health check yok K8s'te | Liveness/readiness probe |
| 45 | Migration prod'da down | Sadece up; forward fix |
| 46 | OpenAPI güncel değil | Handler değişince `swag init` |
| 47 | Cache invalidate yok | Write'ta key sil |
| 48 | Graceful shutdown yok | `SIGTERM` + `app.Shutdown()` |
| 49 | `go mod` versiyon uyumsuz | `go 1.26.4` toolchain |
| 50 | Benchmark yok | Performance budget (9.14) |

---

## 4. Dene

Kendi projende bu 50 maddeden geçenleri işaretle; kalanları issue aç.

---

## 5. En tehlikeli 5

1. SQL injection (#21)
2. IDOR (#34)
3. JWT/şifre zayıf (#31, #32)
4. RBAC bypass (#33)
5. Secret commit (#40)

---

## 7. Ödev

`docs/common-mistakes-audit.md` — projen için 10 madde self-audit.

---

## Sonraki Ek

→ [Ek M — Terimler sözlüğü (100 terim)](ek-m-terimler-sozlugu-tr-en-100-terim.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
