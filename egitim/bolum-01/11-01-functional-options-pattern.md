# Ders 1.11.1 — Functional options pattern

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.11 — İleri Go Desenleri

---

## 1. Bu Nedir?

**Functional options pattern**, bir struct veya servisi yapılandırmak için **opsiyon fonksiyonları** kullanan Go idiom'udur. Constructor'a sınırsız sayıda, isimlendirilmiş ayar geçersin.

```go
type Option func(*Server)

func WithPort(p int) Option {
    return func(s *Server) {
        s.port = p
    }
}

func NewServer(opts ...Option) *Server {
    s := &Server{port: 8080, timeout: 30 * time.Second} // varsayilanlar
    for _, opt := range opts {
        opt(s)
    }
    return s
}

// Kullanim
srv := NewServer(WithPort(3000), WithTimeout(5*time.Second))
```

Analoji: Restoran siparişi — "standart menü" yerine **ekstra sos, az tuz** gibi seçenekleri tek tek, okunaklı şekilde söylersin; 10 parametreli constructor yerine.

---

## 2. Neden Lazım?

- **Geriye uyumlu genişleme**: Yeni ayar eklemek API'yi kırmaz (yeni `WithXxx` fonksiyonu).
- **Okunabilirlik**: `New(a, b, true, false, "", 0)` yerine isimlendirilmiş option'lar.
- **Varsayılan değerler**: Sadece değiştirmek istediğin alanları geçersin.
- **Go ekosistem standardı**: gRPC, uber/zap, birçok HTTP client bu kalıbı kullanır.

Fiber `fiber.Config` büyük struct'tır; kendi wrapper'larında functional options ile sadeleştirme yaygındır.

---

## 3. Nasıl Yapılır?

### Tam örnek — HTTP client wrapper

```go
// client/client.go
package client

import (
    "net/http"
    "time"
)

type Client struct {
    http    *http.Client
    baseURL string
    token   string
}

type Option func(*Client)

func WithBaseURL(url string) Option {
    return func(c *Client) { c.baseURL = url }
}

func WithToken(token string) Option {
    return func(c *Client) { c.token = token }
}

func WithTimeout(d time.Duration) Option {
    return func(c *Client) {
        c.http.Timeout = d
    }
}

func New(opts ...Option) *Client {
    c := &Client{
        http: &http.Client{Timeout: 10 * time.Second},
    }
    for _, opt := range opts {
        opt(c)
    }
    return c
}

func (c *Client) Get(path string) (*http.Response, error) {
    req, err := http.NewRequest(http.MethodGet, c.baseURL+path, nil)
    if err != nil {
        return nil, err
    }
    if c.token != "" {
        req.Header.Set("Authorization", "Bearer "+c.token)
    }
    return c.http.Do(req)
}
```

### Hata dönen option (gelişmiş)

```go
type Option func(*Config) error

func WithMaxRetries(n int) Option {
    return func(cfg *Config) error {
        if n < 0 {
            return fmt.Errorf("max retries negatif olamaz")
        }
        cfg.maxRetries = n
        return nil
    }
}

func NewConfig(opts ...Option) (*Config, error) {
    cfg := defaultConfig()
    for _, opt := range opts {
        if err := opt(cfg); err != nil {
            return nil, err
        }
    }
    return cfg, nil
}
```

### Test'te kullanım

```go
func TestClient(t *testing.T) {
    srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        w.WriteHeader(http.StatusOK)
    }))
    defer srv.Close()

    c := New(WithBaseURL(srv.URL), WithTimeout(time.Second))
    resp, err := c.Get("/")
    if err != nil {
        t.Fatal(err)
    }
    resp.Body.Close()
}
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `client` paketini yukarıdaki gibi oluştur.
2. En az 3 option fonksiyonu yaz (`WithBaseURL`, `WithToken`, `WithTimeout`).
3. Sadece varsayılanlarla ve iki option ile `New` çağır; farkı logla.
4. Geçersiz değer için hata dönen bir option ekle.
5. `httptest.Server` ile integration test yaz.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Option'ın export edilmemesi | Dış paket yapılandıramaz | `WithXxx` exported |
| Sıra bağımlılığı | Option'lar birbirini ezer | Dokümante et veya validate |
| Her alan için option | Gürültü | Sadece sık değişenler |
| Pointer alias bug | Paylaşılan default | `New` içinde yeni struct |
| Builder ile karıştırma | Farklı desenler | Tek constructor + options |

---

## 6. Mini Quiz

**S1:** Functional option tipi genelde nasıl tanımlanır?  
**S2:** Yeni ayar eklemek neden breaking change değildir?  
**S3:** Varsayılan değerler nerede set edilir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `type Option func(*T)` veya `func(*T) error`.  
**C2:** Yeni `WithYyy` fonksiyonu; mevcut çağrılar aynı kalır.  
**C3:** `New` içinde, option'lar uygulanmadan önce.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- `Logger` wrapper'ı için functional options yaz: `WithLevel`, `WithJSON`, `WithOutput`.
- README'de kullanım örneği göster.
- Functional options vs büyük Config struct — 5 maddelik karşılaştırma yaz.
- Commit mesajı: `ders 1.11.1: functional options client`

---

## Sonraki Ders

→ [Ders 1.11.2 — Builder pattern](11-02-builder-pattern.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
