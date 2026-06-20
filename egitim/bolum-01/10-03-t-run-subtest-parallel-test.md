# Ders 1.10.3 — t.Run, subtest, parallel test

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

**`t.Run(name, fn)`**, bir test fonksiyonu içinde **alt test (subtest)** oluşturur. Her subtest bağımsız raporlanır; `-run` ile filtreleyebilir, `-parallel` ile paralel çalıştırabilirsin.

```go
func TestBol(t *testing.T) {
    t.Run("basarili", func(t *testing.T) {
        // ...
    })
    t.Run("sifira bolme", func(t *testing.T) {
        // ...
    })
}
```

**`t.Parallel()`**, subtest'in (veya üst testin) diğer paralel testlerle eşzamanlı çalışmasına izin verir. Test paketi, `-parallel N` bayrağı kadar testi aynı anda yürütür (varsayılan: `GOMAXPROCS`).

Analoji: Ana sınav (`TestBol`) içinde **bölüm sınavları** (`t.Run`); `t.Parallel()` ise farklı sınıfların aynı anda yazması gibi — süre kısalır ama sıra numarası (paylaşılan state) karışmamalı.

---

## 2. Neden Lazım?

- **Granüler filtreleme**: `go test -run TestBol/basarili` sadece o subtest'i çalıştırır.
- **Bağımsız raporlama**: CI'da hangi alt senaryonun kırıldığı net görünür.
- **Paralellik**: I/O ağırlıklı testler (HTTP mock, DB) `-parallel` ile hızlanır.
- **Kurulum paylaşımı**: Üst testte ortak hazırlık, alt testlerde farklı assertion.

Dikkat: Paralel testler **paylaşılan global state** veya aynı dosyaya yazma kullanıyorsa race oluşur — `-race` ile yakalanır (Ders 1.10.5).

---

## 3. Nasıl Yapılır?

### Subtest ile tablo güdümlü test

```go
func TestCacheGet(t *testing.T) {
    c := NewMemoryCache()

    tests := []struct {
        name  string
        key   string
        value string
        set   bool
    }{
        {"bulunan", "user:1", "Ali", true},
        {"bulunmayan", "user:99", "", false},
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            if tt.set {
                c.Set(tt.key, tt.value)
            }
            v, ok := c.Get(tt.key)
            if ok != tt.set {
                t.Fatalf("Get(%q) ok=%v; want %v", tt.key, ok, tt.set)
            }
            if tt.set && v != tt.value {
                t.Errorf("got %q, want %q", v, tt.value)
            }
        })
    }
}
```

### Paralel subtest

```go
func TestParalelHTTP(t *testing.T) {
    urls := []string{
        "https://example.com",
        "https://go.dev",
        "https://github.com",
    }

    for _, url := range urls {
        t.Run(url, func(t *testing.T) {
            t.Parallel() // bu subtest paralel çalışabilir
            resp, err := http.Get(url)
            if err != nil {
                t.Fatal(err)
            }
            resp.Body.Close()
            if resp.StatusCode != http.StatusOK {
                t.Errorf("status = %d", resp.StatusCode)
            }
        })
    }
}
```

### t.Cleanup — subtest bazlı temizlik

```go
t.Run("gecici dosya", func(t *testing.T) {
    f, err := os.CreateTemp("", "test-*")
    if err != nil {
        t.Fatal(err)
    }
    t.Cleanup(func() { os.Remove(f.Name()) })
    // test devam eder; bittiğinde dosya silinir
})
```

### -run regex filtreleme

```bash
go test -run 'TestCacheGet/bulunan'   # tek subtest
go test -run 'TestParalelHTTP/go\.dev' # URL'deki nokta escape
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `alistirmalar/ders-1-10-3/` altında basit bir `MemoryCache` (map tabanlı) yaz.
2. `TestCacheGet` için en az iki subtest'li tablo güdümlü test oluştur.
3. Sahte gecikme (`time.Sleep`) ekleyen 3 paralel subtest yaz; `-parallel 3` ile süreyi karşılaştır.
4. `go test -v -run TestCacheGet/bulunmayan ./...` ile filtrelemeyi dene.
5. `t.Cleanup` ile geçici dosya silindiğini doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Paralel testte paylaşılan map'e yazma | Data race | Her subtest kendi verisi veya mutex |
| `t.Parallel()` sonrası üst testte assertion | Üst test erken biter | Paralel işi subtest içinde tamamla |
| Loop değişkenini closure'a yakalama (eski Go) | Tüm subtest aynı `tt` görür | Go 1.22+ veya `tt := tt` |
| Subtest adında `/` kullanma | `-run` path karışır | Adlarda `/` yerine `_` |
| `t.Fatal` parent'ta, child hâlâ çalışıyor | Beklenmedik sıra | Fatal'ı subtest içinde kullan |

---

## 6. Mini Quiz

**S1:** `t.Run` ne sağlar?  
**S2:** `t.Parallel()` ne zaman anlamlıdır?  
**S3:** `t.Cleanup` ile `defer` arasındaki fark nedir?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İsimlendirilmiş alt test; bağımsız raporlama ve `-run` filtresi.  
**C2:** Testler birbirinden bağımsız ve I/O/CPU bound olduğunda; paylaşılan mutable state yoksa.  
**C3:** `t.Cleanup` subtest scope'unda çalışır; paralel testlerde defer sırası karışabilir, cleanup daha güvenilir.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- Paralel 5 subtest'li bir HTTP client mock testi yaz (gerçek ağ yerine `httptest.Server`).
- Bir subtest bilerek fail et; `-v` çıktısında parent/child hiyerarşisini ekran görüntüsü al.
- Race oluşturan kötü örnek yaz, `go test -race` ile yakala, mutex ile düzelt.
- Commit mesajı: `ders 1.10.3: subtest ve parallel test ornekleri`

---

## Sonraki Ders

→ [Ders 1.10.4 — testify — assert ve mock (opsiyonel ama yaygın)](10-04-testify-assert-ve-mock-opsiyonel-ama-yaygin.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
