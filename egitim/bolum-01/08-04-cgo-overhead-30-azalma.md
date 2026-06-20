# Ders 1.8.4 — cgo overhead %30 azalma

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

**cgo**, Go kodunun C kütüphaneleriyle konuşmasını sağlar. Her Go↔C geçişinde runtime maliyeti vardır: goroutine stack'i, thread scheduling, bellek bariyerleri. Go 1.26 bu geçiş maliyetini yaklaşık **%30 azalttı**.

```
Go fonksiyonu  →  cgo bridge  →  C fonksiyonu  →  cgo bridge  →  Go
                      ↑
              Bu köprü maliyeti 1.26'da düştü
```

cgo kullanan projeler: SQLite CGO driver, OpenSSL wrapper, görüntü işleme (libpng), bazı ML kütüphaneleri.

---

## 2. Neden Lazım?

cgo hâlâ saf Go'dan yavaştır — ama %30 daha düşük overhead şu anlama gelir:

- Yoğun CGO çağrılı servislerde daha yüksek throughput
- Daha az OS thread baskısı (`runtime.LockOSThread` senaryolarında)
- Mevcut C entegrasyonlarını Go 1.26'ya geçirmek daha cazip

| Senaryo | Fayda |
|---------|-------|
| CGO tabanlı DB driver | Sorgu başına daha düşük bridge maliyeti |
| Kripto (OpenSSL via cgo) | Yoğun encrypt/decrypt döngülerinde kazanç |
| Medya işleme | Frame başına CGO çağrısı çoksa belirgin |

Saf Go mümkünse hâlâ tercih et; cgo cross-compile'ı zorlaştırır ve binary boyutunu artırır.

---

## 3. Nasıl Yapılır?

### Minimal cgo örneği

```go
// add.go
package main

/*
#include <stdint.h>
static int32_t c_add(int32_t a, int32_t b) {
    return a + b;
}
*/
import "C"
import "fmt"

func main() {
    sonuc := C.c_add(10, 20)
    fmt.Println("C toplam:", sonuc)
}
```

Derleme: `go build` (CGO_ENABLED=1 varsayılan, C derleyici gerekir).

### CGO overhead benchmark

```go
// bench_cgo_test.go
package main

/*
static int cgo_nop(void) { return 0; }
*/
import "C"
import "testing"

func pureGo() int { return 0 }

func BenchmarkPureGo(b *testing.B) {
    for i := 0; i < b.N; i++ {
        pureGo()
    }
}

func BenchmarkCGO(b *testing.B) {
    for i := 0; i < b.N; i++ {
        C.cgo_nop()
    }
}
```

```powershell
go test -bench=Benchmark -benchmem -count=5
```

Go 1.25 ve 1.26 sonuçlarını karşılaştır — CGO benchmark'unda ns/op düşüşü görmelisin.

### CGO_ENABLED kontrolü

```powershell
go env CGO_ENABLED

# Saf Go binary (cgo kapalı) — cross-compile kolay
$env:CGO_ENABLED = "0"
go build -o app-nocgo.exe .
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Windows'ta GCC veya MinGW kurulu mu kontrol et: `gcc --version`
2. Minimal cgo örneğini derle ve çalıştır.
3. Pure Go vs CGO benchmark'unu Go 1.26'da çalıştır; ns/op farkını kaydet.
4. Kullandığın bir CGO kütüphanesi varsa (ör. `go-sqlite3`) aynı benchmark'u o kütüphane üzerinde dene.
5. `CGO_ENABLED=0` ile derlemenin başarılı olup olmadığını test et — production stratejini belirle.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Döngü içinde binlerce küçük CGO çağrısı | C tarafında batch işlem yap |
| C pointer'ını Go'da uzun süre tutmak | CGO kurallarına uy; `unsafe` dikkatli kullan |
| Cross-compile'da cgo unutmak | Hedef platformda C toolchain gerekir |
| %30 kazanç = cgo bedava sanmak | Hâlâ saf Go'dan pahalı; mimari karar ver |
| `import "C"` ile build tag karışıklığı | CI'da CGO_ENABLED açık/kapalı matrisi tanımla |

---

## 6. Mini Quiz

**S1:** cgo overhead nedir?

**S2:** Go 1.26 cgo'da ne iyileştirdi?

**S3:** `CGO_ENABLED=0` ne sağlar?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Go ile C arasındaki geçişte runtime'ın harcadığı ek süre ve kaynak.

**C2:** Go↔C köprü geçiş maliyetini yaklaşık %30 azalttı.

**C3:** Saf Go derlemesi; cgo bağımlılığı olmadan cross-compile kolaylaşır.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

**Görev:** Basit cgo modülü yaz (C'de string uppercase).

- Pure Go `strings.ToUpper` ile CGO versiyonunu benchmark'la.
- 1 milyon iterasyon sonucunu tabloya yaz.
- cgo'nun senin use case'inde değerli olup olmadığına karar ver — 1 paragraf gerekçe.

**Başarı kriteri:** CGO benchmark'unu çalıştırıp saf Go ile ns/op farkını sayıyla ifade edebiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.8.5 — Stack üzerinde slice allocation](08-05-stack-uzerinde-slice-allocation.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
