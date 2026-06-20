# Ders 1.10.8 — //go:fix inline direktifi

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

**`//go:fix inline`** direktifi, kütüphane yazarlarının **API geçişlerini otomatikleştirmesini** sağlar. Eski fonksiyon çağrılarını, `go fix` çalıştırıldığında yeni implementasyonun **gövdesine inline ederek** dönüştürür.

```go
// Deprecated: EskiAd yerine YeniAd kullanin.
//
//go:fix inline
func EskiAd(x int) int {
    return YeniAd(x)
}

func YeniAd(x int) int {
    return x * 2
}
```

Başka paketteki kod `EskiAd(5)` çağırıyorsa, `go fix` bunu `YeniAd(5)` ile değiştirebilir — çünkü gövde sadece yönlendirme (thin wrapper).

Analoji: Eski telefon numarasına **otomatik yönlendirme** — arayan fark etmeden yeni hatta bağlanır; numara defterini (`go fix`) toplu güncellersin.

---

## 2. Neden Lazım?

Standart fixer'lar genel idiom'ları (`any`, `b.Loop`) düzeltir; **senin paketindeki** yeniden adlandırma ve deprecation'ları otomatikleştirmez.

`//go:fix inline` ile:

- Deprecated fonksiyonları güvenle tutarsın.
- Kullanıcılar `go fix ./...` ile tek seferde migrate eder.
- Wrapper gövdesi basit kalmalı — karmaşık logic inline edilmez.

Fiber, stdlib ve büyük Go projeleri benzer migration araçları kullanır; kendi internal API'lerinde de aynı kalıp işe yarar.

---

## 3. Nasıl Yapılır?

### Kütüphane tarafı (api paketi)

```go
// api/math.go
package api

// Top — eski isim.
//
// Deprecated: Carp kullanin.
//
//go:fix inline
func Top(a, b int) int {
    return Carp(a, b)
}

func Carp(a, b int) int {
    return a * b
}
```

### Tüketici kod (fix öncesi)

```go
// app/main.go
package main

import (
    "fmt"
    "mylib/api"
)

func main() {
    fmt.Println(api.Top(3, 4))
}
```

### Migration

```bash
go fix ./...
# app/main.go icinde api.Top -> api.Carp donusumu
```

Fix sonrası:

```go
fmt.Println(api.Carp(3, 4))
```

### Kurallar (özet)

- Direktif, **deprecated** fonksiyonun hemen üstündeki yorum bloğunda olmalı.
- Gövde yalnızca yeni API'ye delegasyon olmalı; `go fix` inline analiz eder.
- Karmaşık wrapper'lar otomatik dönüşmeyebilir — `-diff` ile doğrula.

### Kendi fix'in için test

```go
// api/math_test.go
func TestCarp(t *testing.T) {
    if Carp(2, 3) != 6 {
        t.Fatal("beklenmeyen sonuc")
    }
}
```

Kütüphane + tüketici modülünde `go test` ve `go fix -diff` birlikte koş.
### Üretim ipuçları

- Connection pool `MaxConns` değerini DB limitinin altında tut.
- Migration'ları CI'da otomatik çalıştır; prod'da manuel onaylı.
- Repository'de ham SQL; iş kuralı service katmanında kalsın.


---

## 4. Dene

1. `mylib/api` paketinde `Top` → `Carp` deprecated wrapper yaz; `//go:fix inline` ekle.
2. Ayrı `app` modülü veya alt pakette `Top` çağır.
3. `go fix -diff ./...` ile dönüşümü önizle.
4. `go fix ./...` uygula; derleme ve testleri çalıştır.
5. Wrapper'ı kaldırmadan önce tüm tüketicilerin migrate edildiğini grep ile doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Direktifi export edilmeyen fonksiyona koymak | Dış çağrı yok | Public deprecated API'lerde kullan |
| Gövdede ek logic | Inline güvenli değil | Sadece delegasyon |
| Deprecated yorumu eksik | Fixer eşleşmeyebilir | `Deprecated:` satırı + direktif |
| Fix sonrası wrapper hemen silmek | Eski import path kırılır | Major sürüm planı |
| `-diff` atlamak | Yanlış replacement | Her zaman önce diff |

---

## 6. Mini Quiz

**S1:** `//go:fix inline` kimin işine yarar?  
**S2:** Wrapper gövdesi nasıl olmalıdır?  
**S3:** Migration öncesi hangi bayrak kullanılır?

**S4:** Parametreli sorgu neden şart?

**S5:** Repository pattern'in amacı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Kütüphane yazarları — deprecated API'den yeni API'ye otomatik geçiş.  
**C2:** Yalnızca yeni fonksiyona/metoda delegasyon; ek yan etki yok.  
**C3:** `go fix -diff` — değişiklikleri yazmadan görmek için.

**C4:** SQL injection saldırısını önler; kullanıcı girdisi SQL parçası olamaz.
**C5:** DB erişimini iş kurallarından ayırır; testte mock'lanabilir.

</details>

---

## 7. Ödev

- İki seviyeli deprecation zinciri tasarla: `V1` → `V2` → `V3`; fix adımlarını dokümante et.
- README'ye kullanıcılar için "API migration" bölümü ekle (`go fix ./...` talimatı).
- Inline edilemeyecek karmaşık wrapper örneği yaz; neden dönüşmediğini açıkla.
- Commit mesajı: `ders 1.10.8: go fix inline deprecated api`

---

## Sonraki Ders

→ [Ders 1.10.9 — go vet — statik analiz](10-09-go-vet-statik-analiz.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
