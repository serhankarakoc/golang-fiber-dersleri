# Ders 1.6.10 — Context tree: WithCancel, WithTimeout, WithDeadline, WithValue

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

Context'ler **ağaç (tree)** yapısında türetilir. Her `With*` çağrısı parent'tan **child** oluşturur:

```
context.Background()
    └── WithValue(requestID)
            └── WithTimeout(5s)
                    └── WithCancel()
                            └── worker goroutine
```

Parent iptal edilince **tüm child'lar** iptal olur. Child iptali parent'ı etkilemez.

```go
parent, cancelParent := context.WithCancel(context.Background())
child, cancelChild := context.WithTimeout(parent, 2*time.Second)

cancelParent() // child de iptal
// cancelChild() sadece child'i iptal eder
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Gerçek istek akışı katmanlıdır:

```
HTTP Request (30s server timeout)
  └── Auth middleware (WithValue: userID)
        └── Business logic (WithTimeout: 10s DB)
              └── External API (WithTimeout: 3s)
```

Dış timeout veya client disconnect tüm ağacı temizler. İç timeout sadece alt dalı keser.

---

## 3. Nasıl Yapılır?

### Tam ağaç örneği

```go
package main

import (
    "context"
    "fmt"
    "time"
)

type ctxKey string

const (
    keyRequestID ctxKey = "request_id"
    keyUserID    ctxKey = "user_id"
)

func handleRequest() error {
    // Kok: Background veya incoming HTTP ctx
    ctx := context.Background()

    // Request metadata
    ctx = context.WithValue(ctx, keyRequestID, "req-42")
    ctx = context.WithValue(ctx, keyUserID, 1001)

    // Handler seviyesi deadline (ornegin 10s)
    ctx, cancel := context.WithTimeout(ctx, 10*time.Second)
    defer cancel()

    return processOrder(ctx)
}

func processOrder(ctx context.Context) error {
    // Alt islem: 3s timeout
    ctx, cancel := context.WithTimeout(ctx, 3*time.Second)
    defer cancel()

    ch := make(chan struct{})
    go func() {
        time.Sleep(5 * time.Second) // 5s surer — timeout
        close(ch)
    }()

    select {
    case <-ch:
        return nil
    case <-ctx.Done():
        return fmt.Errorf("siparis islenemedi: %w", ctx.Err())
    }
}

func main() {
    if err := handleRequest(); err != nil {
        fmt.Println(err)
    }
}
```

### WithCancel vs WithTimeout

| | WithCancel | WithTimeout / WithDeadline |
|---|------------|----------------------------|
| Tetikleyici | Manuel `cancel()` | Süre dolunca otomatik |
| Kullanım | Kullanıcı iptali, shutdown | API/DB timeout |
| Err | `context.Canceled` | `context.DeadlineExceeded` |

### WithDeadline farkı

```go
deadline := time.Now().Add(5 * time.Second)
ctx, cancel := context.WithDeadline(context.Background(), deadline)
```

Mutlak zaman noktası — timeout'a göre "saat 15:00'te bit" demek gibi.

### Value zinciri

```go
ctx.Value(keyRequestID) // en yakin tanimli degeri bulur (yukari chain)
```

Key tipi export edilmemiş custom type olmalı — çakışma önleme.

### cancel() zorunluluğu

```go
ctx, cancel := context.WithTimeout(parent, time.Second)
defer cancel() // timer kaynaklari serbest — parent iptal olsa bile
```

Parent erken iptal olsa bile child'ın timer'ı `cancel()` ile temizlenmeli.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-6-10/main.go` oluştur.
2. 3 seviyeli context ağacı: Background → WithValue → WithTimeout(5s) → WithCancel.
3. En dış `cancel()` ile tüm ağacın `Done` aldığını doğrula.
4. Sadece orta seviye timeout ile inner'ın `DeadlineExceeded` aldığını test et.
5. Value'ların alt katmanlarda okunabildiğini göster.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| defer cancel() atlama | Her With* sonrası defer cancel |
| Parent ctx yerine Background | Zinciri kırma |
| String key WithValue | Custom type key |
| Child cancel → parent sanmak | Sadece aşağı yayılır |
| Context ağacını loglamama | request_id ile trace |

---

## 6. Mini Quiz

**S1:** Parent cancel edilince child ne olur?  
**S2:** Child'ın 2s timeout'u, parent'ın 5s timeout'undan önce dolarsa?  
**S3:** WithValue ile WithCancel aynı seviyede iki kez türetilirse?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Child da iptal olur; `Done` kapanır.  
**C2:** Child `DeadlineExceeded` alır; parent hâlâ geçerli olabilir (child scope biter).  
**C3:** İki kardeş context; birbirini etkilemez, aynı parent'ı paylaşırlar.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Fiber middleware: request ID ekle (`WithValue`), 30s handler timeout.
- İç servis çağrısı 5s timeout — ağaç diyagramını README'de çiz.
- Parent iptal simülasyonu (shutdown signal).
- Commit: `ders 1.6.10: context-tree`

---

## Sonraki Ders

→ [Ders 1.6.11 — Worker pool deseni — pratik örnek](06-11-worker-pool-deseni-pratik-ornek.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
