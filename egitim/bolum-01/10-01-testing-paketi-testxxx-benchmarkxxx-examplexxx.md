# Ders 1.10.1 — testing paketi — TestXxx, BenchmarkXxx, ExampleXxx

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

Go'nun standart **`testing`** paketi, birim testleri, benchmark'lar ve dokümantasyon örneklerini çalıştırmak için kullanılır. Test dosyaları `*_test.go` adıyla aynı pakette (veya `package foo_test` ile dış paketten) yazılır.

Üç temel fonksiyon türü vardır:

| Tür | İmza | Amaç |
|-----|------|------|
| Birim testi | `func TestXxx(t *testing.T)` | Davranışı doğrula |
| Benchmark | `func BenchmarkXxx(b *testing.B)` | Performans ölç |
| Example | `func ExampleXxx()` | Godoc'ta çalışan örnek |

`Test` ile başlayan fonksiyon adı büyük/küçük harfe duyarlıdır; `TestTopla` geçerli, `testTopla` çalıştırılmaz.

```go
// mathutil/math.go
package mathutil

func Topla(a, b int) int { return a + b }
```

```go
// mathutil/math_test.go
package mathutil

import "testing"

func TestTopla(t *testing.T) {
    got := Topla(2, 3)
    want := 5
    if got != want {
        t.Errorf("Topla(2,3) = %d; want %d", got, want)
    }
}

func BenchmarkTopla(b *testing.B) {
    for b.Loop() { // Go 1.24+; eski stil: for i := 0; i < b.N; i++
        Topla(1, 2)
    }
}

func ExampleTopla() {
    fmt.Println(Topla(10, 20))
    // Output: 30
}
```

Testleri çalıştırmak için: `go test ./...` veya belirli paket: `go test ./mathutil`.

Analoji: `testing` paketi bir **sınav salonu**dur — `TestXxx` sınav kağıdı, `BenchmarkXxx` kronometre, `ExampleXxx` ders kitabındaki çözümlü örnek.

---

## 2. Neden Lazım?

Go ekosisteminde test yazmak isteğe bağlı değildir; CI/CD, code review ve refactoring güveni testlere dayanır.

- **`TestXxx`**: Regresyonu önler — yarın bir handler'ı değiştirdiğinde dünkü davranışın bozulmadığını kanıtlar.
- **`BenchmarkXxx`**: "Bu kod yavaşladı mı?" sorusuna sayısal cevap verir; Fiber middleware zincirinde fark edilir.
- **`ExampleXxx`**: Godoc'ta çalışan, derlenebilir dokümantasyon üretir; kopyala-yapıştır örnekler güvenilirdir.

`testing.T` üzerindeki `Error` / `Fatal`, `Skip`, `Log` ve `Helper` metodları test akışını kontrol eder. `t.Fatal` çağrıldığında o test fonksiyonu hemen durur; `t.Error` ise diğer kontrollerin de çalışmasına izin verir.

---

## 3. Nasıl Yapılır?

### Proje yapısı

```
alistirmalar/ders-1-10-1/
├── go.mod
├── calc/
│   ├── calc.go
│   └── calc_test.go
```

### calc.go

```go
package calc

import "errors"

func Bol(a, b float64) (float64, error) {
    if b == 0 {
        return 0, errors.New("sifira bolme")
    }
    return a / b, nil
}
```

### calc_test.go — test, benchmark, example bir arada

```go
package calc

import (
    "fmt"
    "testing"
)

func TestBol(t *testing.T) {
    sonuc, err := Bol(10, 2)
    if err != nil {
        t.Fatalf("beklenmeyen hata: %v", err)
    }
    if sonuc != 5 {
        t.Errorf("got %v, want 5", sonuc)
    }
}

func TestBolSifiraBolme(t *testing.T) {
    _, err := Bol(1, 0)
    if err == nil {
        t.Error("sifira bolmede hata bekleniyordu")
    }
}

func BenchmarkBol(b *testing.B) {
    for b.Loop() {
        Bol(100, 4)
    }
}

func ExampleBol() {
    s, _ := Bol(8, 2)
    fmt.Println(s)
    // Output: 4
}
```

### Çalıştırma komutları

```bash
go test ./calc/              # tüm testler
go test -v ./calc/           # verbose — hangi test geçti/kaldı
go test -run TestBol ./calc/ # sadece TestBol ile başlayanlar
go test -bench=. ./calc/     # benchmark'ları da çalıştır
```

### TestMain — paket geneli kurulum/temizlik

```go
func TestMain(m *testing.M) {
    // DB bağlantısı, global mock vb.
    code := m.Run()
    // temizlik
    os.Exit(code)
}
```
### Üretim ipuçları

- Sıra: `RequestID` → `Logger` → `Recover` → `CORS` → `Auth` → handler.
- `/health` ve `/metrics` için auth/rate-limit muafiyeti düşün.
- Middleware'de ağır iş yapma; async kuyruğa at.


---

## 4. Dene

1. `alistirmalar/ders-1-10-1/` altında `go mod init egitim/ders-1-10-1` çalıştır.
2. `calc` paketini ve yukarıdaki test dosyasını oluştur.
3. `go test -v ./calc/` ile her iki testin geçtiğini doğrula.
4. `TestBol` içinde `want := 6` yap; testin kaldığını gör, düzelt.
5. `go test -bench=. ./calc/` ile benchmark çıktısını incele.

**Beklenen çıktı (özet):**

```
=== RUN   TestBol
--- PASS: TestBol (0.00s)
=== RUN   TestBolSifiraBolme
--- PASS: TestBolSifiraBolme (0.00s)
PASS
```

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Test dosyasını `test.go` adıyla kaydetmek | `go test` bulamaz | Dosya adı `*_test.go` olmalı |
| `func testKucuk(t *testing.T)` | Küçük harfle başlayan fonksiyon test sayılmaz | `Test` büyük harfle başlamalı |
| `main` paketinde test yazmak | `go test` main paketini test etmez | Test edilecek kod ayrı pakette |
| Example'da `// Output:` satırını unutmak | Example test olarak çalışmaz | Çıktıyı yorum satırında belirt |
| Her assertion'da `t.Fatal` | İlk hatada diğer senaryolar çalışmaz | Bağımsız kontrollerde `t.Error` |

---

## 6. Mini Quiz

**S1:** Test fonksiyonunun imzası nasıl olmalıdır?  
**S2:** `ExampleXxx` fonksiyonları neden Godoc için değerlidir?  
**S3:** `go test -run TestBol` ne yapar?

**S4:** Logger middleware neden en üstte olmalı?

**S5:** `Next()` çağrılmazsa ne olur?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `func TestXxx(t *testing.T)` — `Xxx` büyük harfle başlar, boşluk içermez.  
**C2:** Derlenir, çalıştırılır ve çıktısı doğrulanır; dokümantasyon güncel kalır.  
**C3:** Adı `TestBol` ile eşleşen test fonksiyonlarını çalıştırır (regex destekler).

**C4:** Tüm isteklerin izini tutar; altta kalırsa erken kesilen istekler loglanmaz.
**C5:** Handler zinciri kesilir; istek yanıtsız kalabilir.

</details>

---

## 7. Ödev

- `calc` paketine `Carp(a, b int) int` ekle; en az bir `TestCarp` ve bir `ExampleCarp` yaz.
- `TestMain` ile test öncesi/sonrası log basan minimal örnek dene.
- `t.Helper()` kullanan bir yardımcı assertion fonksiyonu yaz; hata satır numarasının yardımcıda değil çağıran testte göründüğünü doğrula.
- Commit mesajı: `ders 1.10.1: testing paketi temel testler`

---

## Sonraki Ders

→ [Ders 1.10.2 — Tablo güdümlü testler (table-driven tests)](10-02-tablo-gudumlu-testler-table-driven-tests.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
