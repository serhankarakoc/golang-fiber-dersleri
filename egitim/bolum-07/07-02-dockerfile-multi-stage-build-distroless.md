# Ders 7.2 — Dockerfile — Multi-Stage Build, Distroless

🟡 **Seviye:** Orta  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 7.1

---

## 1. Bu Nedir?

**Multi-stage Dockerfile**, build ve runtime ortamlarını ayırır:

```
Stage 1 (builder): golang:1.26 → derleme, go mod download
Stage 2 (runtime): distroless/static → sadece binary
```

**Distroless** image'ları shell, paket yöneticisi ve gereksiz binary içermez → küçük yüzey alanı, daha az CVE.

Tipik boyut karşılaştırması:

| Image | Boyut |
|-------|-------|
| `golang:1.26` (tek stage) | ~800 MB |
| `alpine` + binary | ~15 MB |
| `distroless/static` + binary | ~5–10 MB |

---

## 2. Neden Lazım?

- Küçük image → hızlı pull, hızlı deploy
- Build araçları production image'da yok → saldırı yüzeyi az
- Reproducible build → aynı Dockerfile, aynı binary
- 12-factor V (Build, release, run) prensibi

---

## 3. Nasıl Yapılır?

### Production Dockerfile

```dockerfile
# syntax=docker/dockerfile:1

# --- Build stage ---
FROM golang:1.26.4-alpine AS builder

RUN apk add --no-cache git ca-certificates tzdata

WORKDIR /src

# Cache-friendly: önce mod dosyaları
COPY go.mod go.sum ./
RUN go mod download && go mod verify

COPY . .

ARG VERSION=dev
ARG COMMIT=unknown

RUN CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build \
    -ldflags="-s -w -X main.version=${VERSION} -X main.commit=${COMMIT}" \
    -trimpath \
    -o /out/api \
    ./cmd/api

# --- Runtime stage ---
FROM gcr.io/distroless/static-debian12:nonroot

COPY --from=builder /usr/share/zoneinfo /usr/share/zoneinfo
COPY --from=builder /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=builder /out/api /api

USER nonroot:nonroot
EXPOSE 8080

ENTRYPOINT ["/api"]
```

### Alpine alternatifi (debug kolaylığı)

```dockerfile
FROM alpine:3.21
RUN apk add --no-cache ca-certificates tzdata
COPY --from=builder /out/api /api
USER nobody
ENTRYPOINT ["/api"]
```

Distroless'ta shell yok; debug için geçici Alpine stage kullanın.

### Build komutları

```powershell
docker build -t myapp-api:1.0.0 `
  --build-arg VERSION=1.0.0 `
  --build-arg COMMIT=$(git rev-parse --short HEAD) `
  .

docker run --rm -p 8080:8080 `
  -e DATABASE_URL="postgres://..." `
  -e JWT_SECRET="dev-secret" `
  myapp-api:1.0.0
```

### Health check Dockerfile'da

```dockerfile
# Distroless'ta HEALTHCHECK curl yok — K8s probe kullan (Ders 7.7)
# Alpine'de:
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -qO- http://localhost:8080/health || exit 1
```

### Static binary avantajları

```dockerfile
CGO_ENABLED=0   # Pure Go; libc bağımlılığı yok → distroless uyumlu
-trimpath       # Build path gizleme
-ldflags="-s -w" # Strip debug info → küçük binary
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. Multi-stage Dockerfile yazın ve image boyutunu `docker images` ile ölçün.
2. Tek stage ile karşılaştırın.
3. Distroless container'da çalıştığını doğrulayın.
4. Notları `notlarim/7.2.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| `COPY . .` cache bust | Önce go.mod, sonra kaynak |
| Root user | `USER nonroot` |
| CGO_ENABLED=1 distroless'ta | CGO=0 veya alpine + lib |
| Secret build-arg | Runtime env; build-time secret mount |
| `.dockerignore` eksik | Ders 7.3 |

---

## 6. Mini Quiz

**S1:** Multi-stage build avantajı nedir?  
**S2:** Distroless'ta neden shell yok?  
**S3:** `CGO_ENABLED=0` ne sağlar?  
**S4:** `-ldflags="-s -w"` ne yapar?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Runtime image'da compiler/SDK yok; küçük ve güvenli image.  
**C2:** Minimal attack surface; sadece uygulama ve runtime kütüphaneleri.  
**C3:** Pure Go static binary; glibc/musl bağımlılığı kaldırır.  
**C4:** Debug sembollerini strip eder; binary boyutunu küçültür.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

**Görev:** Multi-stage Dockerfile + GitHub Actions build job (Ders 6.15 genişlet). Image'ı GHCR'a push et. README'ye pull/run komutları ekle.

---

## Sonraki Ders

→ [Ders 7.3 — `.dockerignore` ve image boyutu optimizasyonu](07-03-dockerignore-ve-image-boyutu-optimizasyonu.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
