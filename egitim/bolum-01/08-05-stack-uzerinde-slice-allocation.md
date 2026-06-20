# Ders 1.8.5 — Stack üzerinde slice allocation

🔴 **Seviye:** İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

Go 1.26, **küçük slice'ların stack üzerinde** tahsis edilmesini genişletti. Escape analysis, slice'ın fonksiyon dışına kaçmadığını kanıtlarsa heap yerine goroutine stack'ine yazar.

```
Heap slice   →  GC tarafından takip edilir, daha yavaş
Stack slice  →  Fonksiyon bitince otomatik temizlenir, GC yükü yok
```

Slice üç parçadan oluşur: pointer, length, capacity. Stack allocation, **backing array**'in de stack'te kalması anlamına gelir — koşullar uygunsa.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Handler içinde geçici buffer'lar çok yaygın:

```go
buf := make([]byte, 512) // sık kullanılan küçük buffer
n, _ := c.BodyParser(&req)
copy(buf, req.Raw[:n])
```

Bu buffer fonksiyon dışına çıkmazsa stack'te kalabilir → **sıfır heap allocation**. Yüksek QPS'te GC baskısı ciddi azalır.

| Durum | Stack'te kalır mı? |
|-------|-------------------|
| Lokal slice, dışarı döndürülmez | Genelde evet |
| Slice pointer'ı return edilir | Hayır — heap |
| Slice başka goroutine'e gönderilir | Hayır — heap |
| `append` capacity aşınca büyür | Büyük ihtimalle heap |

---

## 3. Nasıl Yapılır?

### Stack vs heap karşılaştırması

```go
package main

// Stack'te kalma adayı — slice döndürülmüyor
func stackCandidate() int {
    s := make([]int, 8)
    for i := range s {
        s[i] = i * 2
    }
    return s[0] + s[7]
}

// Heap'e kaçar — slice referansı döndürülüyor
func heapEscape() []int {
    s := make([]int, 8)
    for i := range s {
        s[i] = i
    }
    return s
}
```

```powershell
go build -gcflags="-m" .
```

Örnek çıktı:
```
./main.go:12:6: moved to heap: s
```

### Sabit boyutlu array (stack garantisi)

```go
func fixedBuffer() int {
    var buf [256]byte // array — stack'te
    n := copy(buf[:], "hello")
    return n
}
```

Array slice'a dönüştürülmeden ve referans dışarı kaçmadan stack'te kalır.

### Fiber handler örneği

```go
func parseIDs(c fiber.Ctx) error {
    var ids [32]int // stack array
    count := 0
    for _, part := range strings.Split(c.Query("ids"), ",") {
        if count >= len(ids) {
            break
        }
        id, err := strconv.Atoi(strings.TrimSpace(part))
        if err != nil {
            continue
        }
        ids[count] = id
        count++
    }
    return c.JSON(fiber.Map{"ids": ids[:count]})
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `make([]byte, 256)` kullanan fonksiyon yaz; `-gcflags="-m"` ile stack/heap kararını gör.
2. Aynı fonksiyonda slice'ı return eden versiyonu yaz; farkı karşılaştır.
3. `go test -bench=. -benchmem` ile iki versiyonun `allocs/op` değerini ölç.
4. `[256]byte` array versiyonunu benchmark'la — genelde 0 allocation.
5. Sonuçları 3 satırlık not olarak kaydet.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Büyük slice'ı stack sanmak | Stack sınırlı (~几 KB); büyük buffer heap'e gider |
| Return edilen slice'ı optimize etmeye çalışmak | Mimariyi değiştir veya pool kullan |
| `append` ile kapasite aşımı | Yeni backing array heap'te oluşur |
| Closure'da slice yakalama | Escape analysis heap kararı verebilir |
| Her yerde array zorlamak | Okunabilirlik ve boyut limiti dengesi |

---

## 6. Mini Quiz

**S1:** Stack slice allocation ne kazandırır?

**S2:** Hangi durumda slice kesinlikle heap'e kaçar?

**S3:** `[N]T` array ile `make([]T, N)` arasındaki escape farkı nedir?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** GC yükünü azaltır; fonksiyon bitince otomatik temizlenir, heap allocation maliyeti yok.

**C2:** Slice (veya backing array referansı) fonksiyon dışına döndürüldüğünde veya başka goroutine'e geçtiğinde.

**C3:** Sabit boyutlu array stack'te kalma eğilimindedir; `make` ile slice heap'e kaçabilir (escape analysis'e bağlı).

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

**Görev:** Fiber middleware yaz; request body'den ilk 512 byte'ı okuyup loglasın.

- `make([]byte, 512)` versiyonu
- `var buf [512]byte` versiyonu
- Benchmark + escape analysis karşılaştırması

**Başarı kriteri:** İki yaklaşımın allocation sayısını ölçüp hangisinin stack-friendly olduğunu açıklayabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.8.6 — Heap base address randomization (güvenlik)](08-06-heap-base-address-randomization-guvenlik.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
