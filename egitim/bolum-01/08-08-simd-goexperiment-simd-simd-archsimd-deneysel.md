# Ders 1.8.8 — SIMD (GOEXPERIMENT=simd, simd/archsimd) — deneysel

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

**SIMD** (Single Instruction, Multiple Data), tek CPU komutuyla aynı işlemi birden fazla veri üzerinde yapar. Go 1.26'da deneysel `simd` paketi ve `GOEXPERIMENT=simd` bayrağı eklendi.

```
Klasik döngü  →  8 byte'ı 8 adımda topla
SIMD          →  8 byte'ı 1 adımda topla (vektör register)
```

İlgili bileşenler:

- `GOEXPERIMENT=simd` — derleme zamanı etkinleştirme
- `simd` paketi — vektör işlemleri API'si (deneysel)
- `simd/archsimd` — mimariye özel intrinsics (deneysel)

**Uyarı:** API ve davranış değişebilir. Production'da dikkatli kullan.
Günlük hayat analojisi:

> Restoran **menüsü ve sipariş sistemi** gibidir: her yemek (kaynak) belirli kodla (`/tasks`) sipariş edilir; garson tutarlı cevap verir (HTTP status + JSON envelope). Menü değişince versiyon numarası (`/v1`) güncellenir.


---

## 2. Neden Lazım?

SIMD şu alanlarda hız kazandırır:

- Byte dizisi karşılaştırma (hash, checksum)
- Sayısal vektör toplama/çarpma
- Görüntü/ses işleme
- JSON veya protokol parsing (ileride stdlib entegrasyonu)

Fiber API'nin çoğu I/O bound — SIMD her yerde gerekmez. **CPU-bound** hot path'te profil sonrası değerlendir.

| Uygun | Uygun değil |
|-------|-------------|
| Toplu checksum hesaplama | Basit CRUD handler |
| Matris/vektör hesabı | DB sorgusu ağırlıklı servis |
| Medya encode/decode | Network latency baskın |

---

## 3. Nasıl Yapılır?

### Deney bayrağı ile derleme

```powershell
$env:GOEXPERIMENT = "simd"
go build -o simd-app.exe .
```

Go 1.26+ ve desteklenen CPU (x86 AVX, ARM NEON vb.) gerekir.

### Basit vektör toplama (deneysel API — sürüme göre değişebilir)

```go
//go:build goexperiment.simd

package main

import (
    "fmt"
)

func sumScalar(data []int32) int32 {
    var s int32
    for _, v := range data {
        s += v
    }
    return s
}

func main() {
    data := make([]int32, 1024)
    for i := range data {
        data[i] = int32(i)
    }
    fmt.Println("Skaler toplam:", sumScalar(data))
    // simd paketi ile vektör versiyonu — GOEXPERIMENT=simd ile derle
}
```

> **Not:** `simd` API'si deneyseldir. Güncel imzalar için `go doc simd` ve [go.dev/doc/go1.26](https://go.dev/doc/go1.26) release notes'a bak.

### Karşılaştırma benchmark'u

```go
func BenchmarkSumScalar(b *testing.B) {
    data := make([]int32, 4096)
    b.ResetTimer()
    for i := 0; i < b.N; i++ {
        sumScalar(data)
    }
}
```

SIMD versiyonu eklendiğinde `benchstat` ile karşılaştır.

### Build tag ile koşullu derleme

```go
//go:build !goexperiment.simd

package main

func optimizedSum(data []int32) int32 {
    return sumScalar(data) // fallback
}
```

SIMD yoksa skaler fallback — production güvenliği.
### Üretim ipuçları

- Tutarlı hata envelope: `{success, error: {code, message}}`.
- Pagination'da cursor tercih et; büyük offset'ler DB'yi yorar.
- Breaking change → yeni API versiyonu; eskiyi deprecation header ile bildir.


---

## 4. Dene

1. `go version` ile 1.26+ doğrula.
2. `GOEXPERIMENT=simd go doc simd` ile paket varlığını kontrol et.
3. 4096 elemanlı `int32` slice toplama benchmark'u yaz (skaler).
4. Release notes'tan SIMD örneğini kopyalayıp derlemeyi dene.
5. SIMD desteklenmiyorsa build tag fallback pattern'ini uygula.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Her döngüyü SIMD'ye çevirmek | Önce profil; hot path odaklan |
| Deneysel API'yi production'a kilitlemek | Fallback + feature flag |
| Cross-compile'da SIMD varsaymak | Hedef CPU feature set'ini kontrol et |
| GOEXPERIMENT'i runtime'da değiştirmek | Build time bayrak |
| Portable olmayan intrinsics | `simd/archsimd` sadece bilinçli kullanım |

---

## 6. Mini Quiz

**S1:** SIMD ne kazandırır?

**S2:** `GOEXPERIMENT=simd` ne zaman etkilidir?

**S3:** Neden deneysel olarak işaretlendi?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Aynı işlemi birden fazla veri öğesine paralel uygulayarak CPU verimliliği.

**C2:** Derleme (build) anında — binary SIMD desteğiyle oluşturulur.

**C3:** API henüz stabilize değil; gelecek sürümlerde değişebilir.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

**Görev:** İki byte slice eşitlik kontrolü yaz.

- Skaler karşılaştırma fonksiyonu + benchmark
- Release notes'taki SIMD örneği varsa vektör versiyonu ekle
- Hız oranını (speedup) hesapla ve hangi payload boyutunda anlamlı olduğunu yaz

**Başarı kriteri:** SIMD'nin ne zaman değer kattığını profil verisiyle açıklayabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.8.9 — runtime/secret — hassas veri silme (deneysel)](08-09-runtime-secret-hassas-veri-silme-deneysel.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
