# Ders 1.7.20 — `math/rand/v2` — Rastgele Sayı (Go 1.22+)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.7.19 — flag](07-19-flag-komut-satiri-argumanlari.md)

---

## 1. Bu Nedir?

Go 1.22 ile `math/rand/v2` paketi eklendi — eski `math/rand`'ın **modern, daha temiz** versiyonu. Go 1.24'ten itibaren eski `math/rand` için deprecation uyarıları başladı.

```go
import "math/rand/v2"

n := rand.IntN(100) // 0 dahil, 100 hariç
```

Günlük hayattan örnek:

> Rastgele sayı = zar atmak.  
> `IntN(6) + 1` = 6 yüzlü zar.  
> `Shuffle` = desteyi karıştırmak.

```
rand.IntN(10)     → 0..9 arası
rand.Float64()    → 0.0..1.0
rand.Shuffle      → slice karıştır
rand.New(rc)      → özel kaynak (seed'li)
```

---

## 2. Neden Lazım?

| Senaryo | rand/v2 |
|---------|---------|
| Test verisi üretme | `IntN`, `N` |
| Load balancing (basit) | `IntN(len(servers))` |
| ID / token üretimi | `N` + encoding |
| Oyun / simülasyon | `Float64`, `NormFloat64` |
| Shuffle (sıra karıştırma) | `Shuffle` |

**Güvenlik** (şifre, session token) için `crypto/rand` kullan — `math/rand/v2` tahmin edilebilir.

---

## 3. Nasıl Yapılır?

### Temel kullanım — otomatik seed

```go
package main

import (
	"fmt"
	"math/rand/v2"
)

func main() {
	// Go 1.22+: otomatik seed — rand.Seed gerekmez
	fmt.Println(rand.IntN(100))    // 0..99
	fmt.Println(rand.Int64N(1000)) // 0..999
	fmt.Println(rand.Uint32())     // rastgele uint32
}
```

### rand.N — generic rastgele

```go
package main

import (
	"fmt"
	"math/rand/v2"
)

func main() {
	// Herhangi bir integer tip için
	n := rand.N[int](100)       // 0..99
	m := rand.N[uint8](256)     // 0..255
	fmt.Println(n, m)
}
```

### rand.Float64 ve rand.Float64N

```go
package main

import (
	"fmt"
	"math/rand/v2"
)

func main() {
	fmt.Println(rand.Float64())    // 0.0 <= x < 1.0
	fmt.Println(rand.Float64N(5.0)) // 0.0 <= x < 5.0
}
```

### rand.Shuffle — slice karıştırma

```go
package main

import (
	"fmt"
	"math/rand/v2"
)

func main() {
	oyuncular := []string{"Serhan", "Ali", "Zeynep", "Berat", "Can"}
	rand.Shuffle(len(oyuncular), func(i, j int) {
		oyuncular[i], oyuncular[j] = oyuncular[j], oyuncular[i]
	})
	fmt.Println("Sıra:", oyuncular)
}
```

### Özel Rand kaynağı — test için sabit seed

```go
package main

import (
	"fmt"
	"math/rand/v2"
)

func main() {
	// Tekrarlanabilir sonuçlar — test için
	kaynak := rand.New(rand.NewPCG(42, 1024))

	fmt.Println(kaynak.IntN(100)) // her çalışmada aynı
	fmt.Println(kaynak.IntN(100)) // deterministik dizi
}
```

### rand.NewPCG — PCG algoritması

```go
package main

import (
	"fmt"
	"math/rand/v2"
)

func main() {
	// PCG: hızlı, iyi kalite, küçük state
	r := rand.New(rand.NewPCG(1, 1))

	for i := 0; i < 5; i++ {
		fmt.Println(r.IntN(10))
	}
}
```

### rand.NewChaCha8 — kriptografiye yakın (ama yine de crypto/rand değil)

```go
package main

import (
	"fmt"
	"math/rand/v2"
)

func main() {
	// 32 byte seed
	var seed [32]byte
	for i := range seed {
		seed[i] = byte(i)
	}

	r := rand.New(rand.NewChaCha8(seed))
	fmt.Println(r.IntN(100))
}
```

### Eski rand vs rand/v2

| | `math/rand` (eski) | `math/rand/v2` |
|---|---|---|
| Seed | Manuel `rand.Seed` | Otomatik veya `NewPCG` |
| Int aralık | `Intn(100)` | `IntN(100)` |
| Generic | Yok | `rand.N[T](max)` |
| Durum | Deprecated uyarı | Önerilen |

---

## 4. Dene

### Adım 1: Zar simülasyonu

`alistirmalar/ders-1-7-20` klasöründe:

```go
package main

import (
	"fmt"
	"math/rand/v2"
)

func main() {
	for i := 0; i < 10; i++ {
		zar := rand.IntN(6) + 1
		fmt.Printf("Atış %d: %d\n", i+1, zar)
	}
}
```

### Adım 2: Deterministik test

```go
r := rand.New(rand.NewPCG(12345, 67890))
fmt.Println(r.IntN(100))
fmt.Println(r.IntN(100))
// Aynı seed → aynı sonuçlar
```

### Adım 3: Shuffle ile rastgele sıra

5 elemanlı string slice'ı karıştır, önce/sonra yazdır.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Şifre/token için `math/rand` | `crypto/rand` kullan — güvenlik |
| `IntN(0)` çağırmak | Panic — max 0 olamaz |
| Eski `rand.Seed` ile v2 karıştırmak | v2'de `NewPCG` veya otomatik seed |
| `Shuffle` içinde slice boyutu değiştirmek | Undefined behavior — boyut sabit |
| Rastgeleliği "gerçek" sanmak | Pseudo-random — deterministik seed ile tekrarlanır |

---

## 6. Mini Quiz

**S1:** `math/rand/v2` hangi Go sürümünde eklendi?

**S2:** `rand.IntN(10)` hangi aralığı döndürür?

**S3:** Test için tekrarlanabilir rastgele dizi nasıl üretilir?

**S4:** Güvenlik amaçlı token üretimi için hangi paket?

**S5:** `rand.N[int](100)` ne sağlar?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Go 1.22.

**C2:** 0 dahil, 10 hariç — yani 0..9.

**C3:** `rand.New(rand.NewPCG(sabitSeed, sabitStream))`.

**C4:** `crypto/rand` — kriptografik olarak güvenli.

**C5:** Generic `int` tipinde 0..99 arası rastgele sayı.

</details>

---

## 7. Ödev

**Görev:** Basit çekiliş uygulaması:

- 10 katılımcılı slice oluştur
- `rand.Shuffle` ile sırayı karıştır
- `rand.IntN` ile kazanan 3 kişi seç (tekrarsız)
- `NewPCG(42, 1)` ile deterministik mod — aynı kazananlar
- Sonuçları yazdır

**Başarı kriteri:** Deterministik modda iki çalıştırmada aynı kazananlar.

---

## Sonraki Ders

→ Modül 1.7 tamamlandı. Sırada **Modül 1.8** veya eğitim planındaki bir sonraki modül var — [EGITIM.md](../../EGITIM.md) dosyasından devam et.

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
