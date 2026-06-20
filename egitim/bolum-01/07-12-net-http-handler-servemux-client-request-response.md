# Ders 1.7.12 — `net/http` — Handler, ServeMux, Client, Request, Response

🟡 **Seviye:** Orta  
**Süre:** ~50 dakika  
**Ön koşul:** [Ders 1.7.11 — slog çoklu handler](07-11-log-slog-coklu-handler-destegi-go-1-26.md)

---

## 1. Bu Nedir?

`net/http` paketi Go'nun **yerleşik HTTP sunucu ve istemci** kütüphanesidir. Fiber da altında bunu (veya fasthttp) kullanır — temeli bilmek Fiber'ı anlamayı kolaylaştırır.

Temel kavramlar:

- **`http.Handler`** — isteği işleyen fonksiyon/arayüz
- **`http.ServeMux`** — URL → handler eşleme (router)
- **`http.Client`** — dış API'lere istek atma
- **`http.Request` / `http.Response`** — istek ve yanıt

Günlük hayattan örnek:

> **Handler** = restoran garsonu — siparişi alır, mutfağa iletir, yemeği getirir.  
> **ServeMux** = menü — "/çorba" → çorba garsonu, "/salata" → salata garsonu.  
> **Client** = sen başka restorana telefon edip sipariş verirsin.

---

## 2. Neden Lazım?

| Senaryo | `net/http` |
|---------|-----------|
| Basit API / health check | `ListenAndServe` |
| Middleware zinciri | `Handler` wrapping |
| Dış servis çağrısı | `http.Client` |
| Webhook alma | `HandleFunc` |
| Fiber öncesi temel | Aynı HTTP modeli |

Fiber `fiber.Ctx` sağlar; arka planda HTTP request/response döngüsü aynıdır.

---

## 3. Nasıl Yapılır?

### Minimal HTTP sunucu

```go
package main

import (
	"fmt"
	"net/http"
)

func main() {
	http.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		fmt.Fprintln(w, `{"durum":"ok"}`)
	})

	fmt.Println("Sunucu :8080'de başladı")
	http.ListenAndServe(":8080", nil)
}
```

### http.Handler arayüzü

```go
type Handler interface {
	ServeHTTP(ResponseWriter, *Request)
}
```

### Özel Handler tipi

```go
package main

import (
	"fmt"
	"net/http"
)

type MerhabaHandler struct {
	Ad string
}

func (h MerhabaHandler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	fmt.Fprintf(w, "Merhaba, %s!\n", h.Ad)
}

func main() {
	http.Handle("/merhaba", MerhabaHandler{Ad: "Go"})
	http.ListenAndServe(":8080", nil)
}
```

### http.ServeMux — Go 1.22+ pattern routing

```go
package main

import (
	"fmt"
	"net/http"
)

func main() {
	mux := http.NewServeMux()

	mux.HandleFunc("GET /api/users", func(w http.ResponseWriter, r *http.Request) {
		fmt.Fprintln(w, `["serhan","ali"]`)
	})

	mux.HandleFunc("POST /api/users", func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusCreated)
		fmt.Fprintln(w, `{"olusturuldu":true}`)
	})

	mux.HandleFunc("GET /api/users/{id}", func(w http.ResponseWriter, r *http.Request) {
		id := r.PathValue("id")
		fmt.Fprintf(w, `{"id":%s}`, id)
	})

	http.ListenAndServe(":8080", mux)
}
```

### Request okuma

```go
package main

import (
	"fmt"
	"io"
	"net/http"
)

func handler(w http.ResponseWriter, r *http.Request) {
	fmt.Println("Method:", r.Method)
	fmt.Println("URL:", r.URL.String())
	fmt.Println("Header:", r.Header.Get("Authorization"))
	fmt.Println("Query:", r.URL.Query().Get("page"))

	body, _ := io.ReadAll(r.Body)
	defer r.Body.Close()
	fmt.Println("Body:", string(body))

	w.WriteHeader(http.StatusOK)
}
```

### http.Client — dış istek

```go
package main

import (
	"fmt"
	"io"
	"net/http"
)

func main() {
	resp, err := http.Get("https://httpbin.org/get")
	if err != nil {
		panic(err)
	}
	defer resp.Body.Close()

	fmt.Println("Status:", resp.StatusCode)
	body, _ := io.ReadAll(resp.Body)
	fmt.Println(string(body))
}
```

### POST isteği

```go
package main

import (
	"fmt"
	"io"
	"net/http"
	"strings"
)

func main() {
	govde := strings.NewReader(`{"ad":"Serhan"}`)
	resp, err := http.Post(
		"https://httpbin.org/post",
		"application/json",
		govde,
	)
	if err != nil {
		panic(err)
	}
	defer resp.Body.Close()

	data, _ := io.ReadAll(resp.Body)
	fmt.Println(string(data))
}
```

### http.NewRequest — tam kontrol

```go
package main

import (
	"fmt"
	"io"
	"net/http"
	"time"
)

func main() {
	req, _ := http.NewRequest("GET", "https://httpbin.org/delay/1", nil)
	req.Header.Set("User-Agent", "Go-Client/1.0")

	client := &http.Client{Timeout: 5 * time.Second}
	resp, err := client.Do(req)
	if err != nil {
		panic(err)
	}
	defer resp.Body.Close()

	body, _ := io.ReadAll(resp.Body)
	fmt.Println("Uzunluk:", len(body))
}
```

### Middleware deseni

```go
func logMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		fmt.Printf("%s %s\n", r.Method, r.URL.Path)
		next.ServeHTTP(w, r)
	})
}

// Kullanım
http.ListenAndServe(":8080", logMiddleware(mux))
```

---

## 4. Dene

### Adım 1: Health + users API

`alistirmalar/ders-1-7-12` klasöründe:

```go
package main

import (
	"fmt"
	"net/http"
)

func main() {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /health", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		fmt.Fprint(w, `{"durum":"ok"}`)
	})
	mux.HandleFunc("GET /api/users/{id}", func(w http.ResponseWriter, r *http.Request) {
		fmt.Fprintf(w, `{"id":"%s"}`, r.PathValue("id"))
	})
	http.ListenAndServe(":8080", mux)
}
```

Test: `curl http://localhost:8080/health`

### Adım 2: Client ile kendi sunucuna istek

Sunucuyu bir goroutine'de başlat, `http.Get("http://localhost:8080/health")` ile test et.

### Adım 3: Middleware ekle

Her istekte method + path loglayan middleware yaz.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| `r.Body` kapatmamak | `defer r.Body.Close()` — kaynak sızıntısı |
| `ListenAndServe` hatasını yok saymak | Port meşgul, izin yok — logla |
| `Client` timeout vermemek | Sonsuz bekleme; `Timeout` ayarla |
| `WriteHeader` sonrası header değiştirmek | İlk `Write`/`WriteHeader` sonrası geçersiz |
| `DefaultServeMux` ile karışıklık | Explicit `NewServeMux` tercih et |

---

## 6. Mini Quiz

**S1:** `http.Handler` arayüzünde kaç metod var?

**S2:** Go 1.22+ `ServeMux`'ta `"GET /api/users/{id}"` pattern'inde id nasıl alınır?

**S3:** `http.Get` hangi tip döndürür?

**S4:** `w.WriteHeader(404)` ne zaman çağrılmalı?

**S5:** `http.Client{Timeout: 5*time.Second}` ne sınırlar?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Bir: `ServeHTTP(ResponseWriter, *Request)`.

**C2:** `r.PathValue("id")`.

**C3:** `*http.Response` ve `error`.

**C4:** Yanıt gövdesi yazılmadan önce — status code belirlemek için.

**C5:** İstek başından sonuna toplam süre (bağlantı + TLS + yanıt).

</details>

---

## 7. Ödev

**Görev:** Mini REST API:

- `GET /api/urunler` — JSON liste
- `GET /api/urunler/{id}` — tek ürün
- `POST /api/urunler` — body'den JSON oku (basit)
- Log middleware
- `http.Client` ile kendi API'ne test isteği at

**Başarı kriteri:** 3 endpoint çalışsın, middleware her isteği loglasın.

---

## Sonraki Ders

→ [Ders 1.7.13 — `net/url` — query parametreleri](07-13-net-url-query-parametreleri.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
