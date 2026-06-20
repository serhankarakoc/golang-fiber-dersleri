# Ders 1.8.2 — GOEXPERIMENT=nogreenteagc — geri dönüş (geçici)

🔴 **Seviye:** İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

Go 1.26'da **Green Tea GC** varsayılan oldu. Bazen eski GC ile karşılaştırma yapman veya uyumluluk testi çalıştırman gerekir. Bunun için Go, geçici bir geri dönüş anahtarı sunar:

```powershell
$env:GOEXPERIMENT = "nogreenteagc"
go build -o app.exe .
```

`nogreenteagc` = "Green Tea GC **kullanma**" — önceki nesil GC'ye dönersin. Bu bir **geliştirici/test aracıdır**; production'da kalıcı çözüm değildir.

```
Varsayılan (Go 1.26)     →  Green Tea GC
GOEXPERIMENT=nogreenteagc →  Önceki nesil GC
```

---

## 2. Neden Lazım?

| Kullanım | Açıklama |
|----------|----------|
| A/B benchmark | Aynı kodu iki GC ile karşılaştır |
| Regresyon analizi | Performans farkının GC'den mi geldiğini izole et |
| Geçici uyumluluk | Üçüncü parti kütüphane GC davranışına duyarlıysa test et |
| CI matrisi | İki GC profiliyle otomatik test |

**Önemli:** Go ekibi bu bayrağı **geçici** tutmayı planlıyor. Uzun vadede kaldırılabilir. Production'da eski GC'ye dönmek yerine kodu Green Tea GC ile optimize et.

---

## 3. Nasıl Yapılır?

### Derleme zamanında deney bayrağı

```powershell
# Windows PowerShell — eski GC ile derle
$env:GOEXPERIMENT = "nogreenteagc"
go build -o bench-old.exe ./cmd/api

# Green Tea GC ile derle (varsayılan)
Remove-Item Env:GOEXPERIMENT -ErrorAction SilentlyContinue
go build -o bench-new.exe ./cmd/api
```

### Karşılaştırmalı benchmark

```go
// bench_gc_test.go
package main

import "testing"

func BenchmarkAllocation(b *testing.B) {
    b.ReportAllocs()
    for i := 0; i < b.N; i++ {
        s := make([]byte, 4096)
        for j := range s {
            s[j] = byte(j)
        }
    }
}
```

```powershell
# Green Tea GC (varsayılan)
go test -bench=BenchmarkAllocation -benchmem -count=5 > green.txt

# Eski GC
$env:GOEXPERIMENT = "nogreenteagc"
go test -bench=BenchmarkAllocation -benchmem -count=5 > old.txt
```

`benchstat green.txt old.txt` ile istatistiksel karşılaştırma yap (benchstat kuruluysa).

### Çalışma anında kontrol

Derleme sırasında seçilen GC, binary'nin içine gömülür. **Çalışma anında** `GOEXPERIMENT` değiştirmek etkisizdir — yeniden derlemen gerekir.
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `go env GOEXPERIMENT` ile mevcut değeri kontrol et (boş = varsayılan).
2. Basit allocation benchmark'unu iki GC profiliyle çalıştır.
3. `GODEBUG=gctrace=1` ile her iki binary'de GC log formatını karşılaştır.
4. Sonuçları tabloya yaz: ns/op, B/op, GC pause ortalaması.
5. `GOEXPERIMENT` değişkenini script bitince temizle — sonraki derlemeler yanlışlıkla eski GC ile olmasın.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| `go run` öncesi env set etmeyi unutmak | Derleme/run komutundan **hemen önce** set et |
| Production'da kalıcı `nogreenteagc` | Geçici test aracı; asıl hedef Green Tea GC uyumu |
| Tek ölçümle karar vermek | `-count=5` veya daha fazla tekrar kullan |
| CI'da env'in kalıcı kalması | Pipeline adımı sonunda `GOEXPERIMENT` temizle |
| Runtime'da env değiştirip fark beklemek | GC seçimi **build time**'da; yeniden derle |

---

## 6. Mini Quiz

**S1:** `GOEXPERIMENT=nogreenteagc` ne yapar?

**S2:** Bu bayrak derleme mi yoksa çalışma anında mı etkilidir?

**S3:** Production'da neden kalıcı kullanılmamalı?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Green Tea GC'yi devre dışı bırakır; önceki nesil GC kullanılır.

**C2:** Derleme (build) anında — binary içine gömülür.

**C3:** Geçici geri dönüş mekanizmasıdır; gelecek sürümlerde kaldırılabilir ve yeni GC optimizasyonlarından mahrum kalırsın.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

**Görev:** Fiber `/api/report` endpoint'i oluştur; 10.000 kayıtlık JSON üretsin.

- Green Tea GC ile 1000 istek benchmark'u kaydet.
- `nogreenteagc` ile aynı testi tekrarla.
- 3 sütunlu tablo: ortalama latency, throughput (req/s), toplam GC sayısı.
- Hangi GC'nin senin workload'unda daha iyi olduğunu 1 paragraf açıkla.

**Başarı kriteri:** İki GC profilini adil koşullarda karşılaştırıp sonucu sayılarla destekleyebiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.8.3 — Küçük nesne tahsisi optimizasyonları](08-03-kucuk-nesne-tahsisi-optimizasyonlari.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
