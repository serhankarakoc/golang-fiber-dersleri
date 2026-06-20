# Ders 7.6 — Secret Yönetimi — Env, Vault, Docker Secrets

🟡 **Seviye:** Orta–İleri  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 7.5

---

## 1. Bu Nedir?

**Secret**, uygulamanın çalışması için gerekli ama **kaynak kodda ve logda görünmemesi gereken** değerlerdir:

- JWT signing key
- Database password
- API keys (Stripe, SendGrid)
- TLS private key

Yönetim katmanları:

```
Dev:        .env dosyası (gitignore)
Staging:    Docker secrets / K8s Secret
Prod:       HashiCorp Vault / AWS Secrets Manager / K8s + external secret operator
```
Günlük hayat analojisi:

> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). Hook'lar bu prosedürün kod karşılığıdır.


---

## 2. Neden Lazım?

Secret repoda veya image'da kalırsa:

- Git history'de sonsuza kadar kalır
- Her image pull eden erişir
- Log'a yanlışlıkla basılır
- Compliance ihlali (KVKK, PCI-DSS)

**Asla yapmayın:** `const JWTSecret = "super-secret"` veya Dockerfile'da `ENV JWT_SECRET=...`

---

## 3. Nasıl Yapılır?

### Go — env'den okuma (temel)

```go
func MustSecret(key string) string {
    v := os.Getenv(key)
    if v == "" {
        log.Fatalf("Zorunlu secret eksik: %s", key)
    }
    return v
}

// Kullanım
jwtSecret := MustSecret("JWT_SECRET")
```

### Log'da secret maskeleme

```go
func RedactURL(raw string) string {
    u, err := url.Parse(raw)
    if err != nil {
        return "[invalid-url]"
    }
    if u.User != nil {
        u.User = url.UserPassword(u.User.Username(), "****")
    }
    return u.String()
}

slog.Info("db connected", "url", RedactURL(cfg.DatabaseURL))
```

### Docker secrets

```yaml
# docker-compose.prod.yml
services:
  api:
    image: myapp-api:latest
    secrets:
      - jwt_secret
      - db_password
    environment:
      JWT_SECRET_FILE: /run/secrets/jwt_secret
      DB_PASSWORD_FILE: /run/secrets/db_password

secrets:
  jwt_secret:
    file: ./secrets/jwt_secret.txt
  db_password:
    file: ./secrets/db_password.txt
```

```go
func readSecret(envKey, fileKey string) string {
    if path := os.Getenv(fileKey); path != "" {
        b, err := os.ReadFile(path)
        if err == nil {
            return strings.TrimSpace(string(b))
        }
    }
    return os.Getenv(envKey)
}
```

### Kubernetes Secret

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: api-secrets
type: Opaque
stringData:
  JWT_SECRET: "change-me-via-external-secrets"
  DATABASE_URL: "postgres://..."
---
apiVersion: apps/v1
kind: Deployment
spec:
  template:
    spec:
      containers:
        - name: api
          envFrom:
            - secretRef:
                name: api-secrets
```

### HashiCorp Vault (prod)

```go
import vault "github.com/hashicorp/vault/api"

func loadFromVault(addr, token, path string) (map[string]string, error) {
    cfg := vault.DefaultConfig()
    cfg.Address = addr
    client, err := vault.NewClient(cfg)
    if err != nil {
        return nil, err
    }
    client.SetToken(token)

    secret, err := client.Logical().Read(path)
    if err != nil || secret == nil {
        return nil, fmt.Errorf("vault read: %w", err)
    }
    result := make(map[string]string)
    for k, v := range secret.Data {
        result[k] = fmt.Sprint(v)
    }
    return result, nil
}
```

### Secret rotation

```
1. Yeni secret oluştur (JWT: dual-key validation)
2. Vault'ta yeni versiyon
3. Uygulama reload / rolling restart
4. Eski key grace period sonrası sil
```
### Üretim ipuçları

- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.
- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.
- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).


---

## 4. Dene

1. `.env` dosyanızın `.gitignore`'da olduğunu doğrulayın.
2. `git log -p` ile geçmişte secret araması yapın (`trufflehog` veya `gitleaks`).
3. Docker secret ile API'yi ayağa kaldırın.
4. Notları `notlarim/7.6.md` dosyasına yazın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Secret commit | gitleaks pre-commit; rotate key |
| Secret env log | Redact helper |
| K8s Secret base64 = encrypted sanmak | etcd encryption at rest; external secrets |
| Aynı JWT key tüm ortamlar | Ortam başına unique key |
| Secret rotation yok | Vault versioning + dual-key JWT |

---

## 6. Mini Quiz

**S1:** Neden secret repoda tutulmaz?  
**S2:** Docker secret dosyası nerede mount edilir?  
**S3:** K8s Secret güvenli mi?  
**S4:** Secret rotation nedir?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Git history kalıcıdır; tüm clone edenler erişir.  
**C2:** `/run/secrets/<secret_name>` — tmpfs, memory-only.  
**C3:** Base64 encoding şifreleme değil; RBAC + encryption at rest gerekir.  
**C4:** Periyodik secret değişimi; sızıntı riskini sınırlar.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

**Görev:** `readSecret()` helper + Docker secrets compose. CI'da `gitleaks` scan. JWT secret prod'da min 32 byte random.

---

## Sonraki Ders

→ [Ders 7.7 — Health check — liveness, readiness, startup](07-07-health-check-liveness-readiness-startup.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
