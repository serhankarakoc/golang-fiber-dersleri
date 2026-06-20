# Ders 7.3 — `.dockerignore` ve Image Boyutu Optimizasyonu

🟡 **Seviye:** Orta  
**Süre:** ~20 dakika  
**Ön koşul:** Ders 7.2

---

## 1. Bu Nedir?

**`.dockerignore`**, Docker build context'ine hangi dosyaların **dahil edilmeyeceğini** belirler — `.gitignore` mantığının Docker karşılığı.

```
docker build
    → Context (tüm proje klasörü) → Docker daemon
    → .dockerignore filtreler
    → Sadece gerekli dosyalar COPY edilir
```

Gereksiz dosyalar context'e girerse:
- Build yavaşlar
- Layer cache bozulur
- Image şişer (yanlışlıkla `.git` kopyalanması)
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

| Dahil edilen | Sorun |
|--------------|-------|
| `.git/` (100MB+) | Context şişer, cache invalid |
| `node_modules/` | Frontend artefact gereksiz |
| `coverage.out`, `*.test` | Build ile ilgisiz |
| `.env` | **Secret sızıntısı riski** |
| `vendor/` (go mod download kullanıyorsanız) | Çift bağımlılık |

Optimize image = hızlı CI + hızlı deploy + düşük storage maliyeti.

---

## 3. Nasıl Yapılır?

### Go Fiber API için `.dockerignore`

```gitignore
# .dockerignore

# Git
.git
.gitignore

# IDE
.idea
.vscode
*.swp

# Test ve coverage
*_test.go
coverage.out
coverage.html
testdata/fuzz/

# Dokümantasyon (runtime'da gerekmez)
*.md
docs/
egitim/

# CI/CD (image'da gerekmez)
.github/

# Ortam ve secret
.env
.env.*
*.pem
*.key

# Build artefact
bin/
dist/
tmp/

# Docker
Dockerfile*
docker-compose*
.dockerignore

# Frontend (ayrı image varsa)
web/node_modules/
web/dist/

# OS
.DS_Store
Thumbs.db
```

**Not:** `*_test.go` ignore edilirse builder stage'de test koşamazsınız. Test'i CI'da ayrı yapın; production image'da test dosyası gerekmez.

### Context boyutunu ölçme

```powershell
docker build --no-cache -t test-size . 2>&1
# veya
Get-ChildItem -Recurse | Measure-Object -Property Length -Sum
```

### Layer cache optimizasyonu

```dockerfile
# İyi sıra — az değişen önce
COPY go.mod go.sum ./
RUN go mod download

COPY cmd/ cmd/
COPY internal/ internal/
RUN go build ...
```

### go mod cache mount (BuildKit)

```dockerfile
# syntax=docker/dockerfile:1
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=cache,target=/root/.cache/go-build \
    go build -o /out/api ./cmd/api
```

```powershell
$env:DOCKER_BUILDKIT=1
docker build .
```

### Binary boyutu

```powershell
# Build flags
go build -ldflags="-s -w" -trimpath -o api ./cmd/api

# upx (dikkatli — antivirüs false positive)
# upx --best api
```

### Image analiz

```powershell
docker history myapp-api:1.0.0
docker scout cves myapp-api:1.0.0   # CVE taraması
dive myapp-api:1.0.0                 # layer analizi
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `.dockerignore` olmadan ve sonra build süresini karşılaştır.
2. `docker history` ile en büyük layer'ı bul.
3. BuildKit cache mount ekleyin; ikinci build'in hızlandığını görün.
4. Notları `notlarim/7.3.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| `.env` context'te | `.dockerignore` + secret scan |
| Tüm repo `COPY . .` | Spesifik dizinler |
| Vendor + go mod download | Birini seç |
| Test dosyası production'da | Ignore veya ayrı test stage |
| `.dockerignore`'u commit etmemek | Repoda olmalı |

---

## 6. Mini Quiz

**S1:** `.dockerignore` ne zaman devreye girer?  
**S2:** `.git` neden ignore edilmeli?  
**S3:** BuildKit cache mount ne kazandırır?  
**S4:** `docker history` ne gösterir?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Build context oluşturulurken; daemon'a gönderilen dosyaları filtreler.  
**C2:** Büyük boyut, gereksiz layer, potansiyel secret/history sızıntısı.  
**C3:** go mod ve build cache'i build'ler arası korur; tekrar download/compile azalır.  
**C4:** Image layer'larının boyut ve oluşturma komutlarını listeler.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

**Görev:** `.dockerignore` + BuildKit cache. Hedef: image < 20 MB (distroless), build context < 5 MB. `docker scout` ile 0 critical CVE (mümkünse).

---

## Sonraki Ders

→ [Ders 7.4 — Docker Compose — API + PostgreSQL + Redis](07-04-docker-compose-api-postgresql-redis.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
