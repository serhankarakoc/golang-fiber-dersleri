# Ders 1.8.7 — io.ReadAll — ~2x hız artışı

🔴 **Seviye:** İleri  
**Süre:** ~35 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

`io.ReadAll`, bir `io.Reader`'dan tüm veriyi okuyup `[]byte` döndürür. Go 1.26'da iç implementasyon optimize edildi; tipik senaryolarda **yaklaşık 2 kat hız** artışı bildirildi.

```go
data, err := io.ReadAll(resp.Body)
```

Kullanım aynı — sadece Go 1.26'ya geçmen yeterli. API imzası değişmedi.

```
Go 1.25  →  io.ReadAll (önceki implementasyon)
Go 1.26  →  io.ReadAll (optimize buffer büyütme + kopyalama)
```
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Fiber API'lerde sık görülen kalıplar:

- HTTP client yanıt gövdesini okuma
- Dosya içeriğini belleğe alma
- Upload stream'ini byte slice'a çevirme
- Config/template dosyası yükleme

Büyük JSON yanıtları veya dosya upload'larında `ReadAll` darboğaz olabilir. 2x hız = daha düşük latency ve daha az CPU.

| Kullanım | Tipik boyut |
|----------|-------------|
| REST JSON yanıtı | 1 KB – 1 MB |
| Config YAML | 4 – 64 KB |
| Image proxy | 100 KB – 5 MB |

---

## 3. Nasıl Yapılır?

### Temel kullanım

```go
package main

import (
    "fmt"
    "io"
    "net/http"
    "time"
)

func main() {
    resp, err := http.Get("https://httpbin.org/bytes/1048576") // 1 MB
    if err != nil {
        panic(err)
    }
    defer resp.Body.Close()

    start := time.Now()
    data, err := io.ReadAll(resp.Body)
    if err != nil {
        panic(err)
    }
    fmt.Printf("Okunan: %d byte, süre: %v\n", len(data), time.Since(start))
}
```

### Fiber handler — request body

```go
func uploadHandler(c fiber.Ctx) error {
    body, err := io.ReadAll(c.Request().BodyStream())
    if err != nil {
        return fiber.NewError(fiber.StatusBadRequest, "body okunamadi")
    }
    if len(body) > 10<<20 { // 10 MB limit
        return fiber.NewError(fiber.StatusRequestEntityTooLarge, "cok buyuk")
    }
    return c.JSON(fiber.Map{"size": len(body)})
}
```

### Benchmark

```go
func BenchmarkReadAll(b *testing.B) {
    payload := bytes.Repeat([]byte("x"), 1024*1024)
    for i := 0; i < b.N; i++ {
        r := bytes.NewReader(payload)
        _, err := io.ReadAll(r)
        if err != nil {
            b.Fatal(err)
        }
    }
}
```

```powershell
go test -bench=BenchmarkReadAll -benchmem -count=5
```

### Büyük dosyalar için alternatif

Tüm dosyayı belleğe almak yerine streaming tercih et:

```go
// Bellek dostu — büyük dosya
_, err := io.Copy(dstWriter, srcReader)

// Küçük/orta boy — ReadAll uygun
data, err := io.ReadAll(srcReader)
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. 1 MB'lık sahte reader ile `BenchmarkReadAll` yaz.
2. Go 1.26'da `-benchmem` sonucunu kaydet (ns/op, B/op).
3. Aynı benchmark'u farklı boyutlarla dene: 4 KB, 64 KB, 1 MB, 4 MB.
4. Fiber endpoint'inde 512 KB body upload simüle et; süreyi ölç.
5. 10 MB üzeri için `io.Copy` alternatifini benchmark'la karşılaştır.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Gigabyte dosyada ReadAll | Streaming (`io.Copy`, `bufio.Scanner`) kullan |
| Body'yi kapatmadan bırakmak | `defer resp.Body.Close()` |
| Limit kontrolü yapmamak | Okumadan önce veya `io.LimitReader` ile sınırla |
| ReadAll hızına güvenip mimariyi bozmak | Büyük payload'da hâlâ streaming düşün |
| `ioutil.ReadAll` kullanmak | Deprecated; `io.ReadAll` kullan |

---

## 6. Mini Quiz

**S1:** Go 1.26'da `io.ReadAll`'da ne değişti?

**S2:** 50 MB dosya okurken ReadAll uygun mu?

**S3:** `io.LimitReader` ne işe yarar?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İç implementasyon optimize edildi; tipik kullanımda ~2x hız artışı.

**C2:** Hayır — bellek tüketimi yüksek; `io.Copy` veya streaming tercih et.

**C3:** Reader'dan en fazla N byte okunmasını sağlar; DoS koruması için.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

**Görev:** Fiber proxy endpoint — upstream URL'den veri çekip client'a döndür.

- `io.ReadAll` ile implementasyon
- Boyut limiti: 5 MB (`io.LimitReader`)
- Benchmark: 1 MB yanıt, 100 iterasyon, ns/op kaydı

**Başarı kriteri:** Limit aşımında 413 döndürüp normal boyutta doğru proxy yapabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.8.8 — SIMD (GOEXPERIMENT=simd, simd/archsimd) — deneysel](08-08-simd-goexperiment-simd-simd-archsimd-deneysel.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
