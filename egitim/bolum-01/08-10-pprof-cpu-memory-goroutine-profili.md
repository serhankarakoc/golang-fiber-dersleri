# Ders 1.8.10 — pprof — CPU, memory, goroutine profili

🔴 **Seviye:** İleri  
**Süre:** ~50 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

**pprof**, Go programının nerede zaman ve bellek harcadığını gösteren profil aracıdır. Standart kütüphane `net/http/pprof` ve `runtime/pprof` paketleriyle gelir.

Üç temel profil türü:

| Profil | Ne gösterir |
|--------|-------------|
| CPU | Hangi fonksiyonlar CPU kullanıyor |
| Heap (memory) | Hangi allocation'lar bellek tüketiyor |
| Goroutine | Hangi goroutine'ler çalışıyor / bekliyor |

```
Uygulama  →  /debug/pprof/  →  profil dosyası  →  go tool pprof  →  analiz
```

---

## 2. Neden Lazım?

"Tahminle optimize etme" yerine **ölçerek** optimize edersin. Fiber API yavaşladığında:

- CPU profili → JSON marshal mı, DB mi, regex mi?
- Heap profili → Hangi handler allocation patlatıyor?
- Goroutine profili → Leak var mı, deadlock mu?

Production'da düşük overhead ile profil alınabilir — incident anında hayat kurtarır.

---

## 3. Nasıl Yapılır?

### Fiber'a pprof endpoint ekleme

```go
package main

import (
    "log"
    "net/http"
    _ "net/http/pprof" // handler'ları kaydeder

    "github.com/gofiber/fiber/v2"
)

func main() {
    // pprof ayrı portta (production'da firewall ile koru)
    go func() {
        log.Println(http.ListenAndServe("localhost:6060", nil))
    }()

    app := fiber.New()
    app.Get("/api/health", func(c fiber.Ctx) error {
        return c.JSON(fiber.Map{"durum": "ok"})
    })
    app.Listen(":3000")
}
```

### CPU profili alma

```powershell
# 30 saniye CPU profili
go tool pprof http://localhost:6060/debug/pprof/profile?seconds=30

# pprof shell içinde
(pprof) top10
(pprof) list myHandler
(pprof) web   # graphviz gerekir
```

### Heap profili

```powershell
go tool pprof http://localhost:6060/debug/pprof/heap
```

### Goroutine profili

```powershell
go tool pprof http://localhost:6060/debug/pprof/goroutine
```

### Kod içinden profil

```go
import (
    "os"
    "runtime/pprof"
)

func writeCPUProfile(path string, duration time.Duration) error {
    f, err := os.Create(path)
    if err != nil {
        return err
    }
    defer f.Close()

    if err := pprof.StartCPUProfile(f); err != nil {
        return err
    }
    time.Sleep(duration)
    pprof.StopCPUProfile()
    return nil
}
```

### Benchmark ile birlikte

```powershell
go test -cpuprofile=cpu.out -memprofile=mem.out -bench=. ./...
go tool pprof cpu.out
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. Fiber + pprof (:6060) kurulumunu yap.
2. Yük üret: `hey -n 5000 -c 50 http://localhost:3000/api/health`
3. 15 saniyelik CPU profili al; `top10` çıktısını kaydet.
4. Allocation yoğun endpoint ekle; heap profili al.
5. Bilerek goroutine leak oluştur; goroutine profilinde gör.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| pprof'u auth olmadan internete açmak | localhost veya VPN/firewall arkasında tut |
| Tek profille karar vermek | Yük altında, yeterli süre (15–30 sn) profil al |
| Sadece `top` bakıp çıkmak | `list`, `peek`, flame graph (1.8.11) kullan |
| Test profili ile prod farkını unutmak | Production benzeri workload simüle et |
| pprof overhead'ini abartmak | CPU profili ~%5; incident'te kabul edilebilir |

---

## 6. Mini Quiz

**S1:** CPU profili ne ölçer?

**S2:** `/debug/pprof/heap` ne gösterir?

**S3:** Goroutine profili ne zaman kullanılır?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hangi fonksiyonların ne kadar CPU zamanı harcadığını.

**C2:** Bellek allocation dağılımını — hangi call stack'te ne kadar heap kullanıldığını.

**C3:** Goroutine leak, deadlock veya beklenenden fazla eşzamanlılık şüphesinde.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

**Görev:** Fiber API'ye kasıtlı darboğaz ekle (ağır JSON marshal veya sleep).

- CPU profili al; top 3 fonksiyonu belirle
- Darboğazı düzelt; profili tekrar al
- Önce/sonra `top10` karşılaştırması yaz

**Başarı kriteri:** Profilden darboğazı tespit edip düzeltme sonrası farkı gösterebiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.8.11 — pprof web UI — varsayılan flame graph (Go 1.26)](08-11-pprof-web-ui-varsayilan-flame-graph-go-1-26.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
