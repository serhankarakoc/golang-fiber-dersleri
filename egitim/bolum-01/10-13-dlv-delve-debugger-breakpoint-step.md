# Ders 1.10.13 — dlv (Delve) — debugger, breakpoint, step

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

**Delve (`dlv`)**, Go için standart **debugger**'dır. Programı adım adım çalıştırır, breakpoint koyar, değişken ve goroutine durumunu inceler.

```bash
go install github.com/go-delve/delve/cmd/dlv@latest
dlv debug ./cmd/app
dlv test ./pkg/
```

Temel komutlar (Delve CLI):

| Komut | İşlev |
|-------|------|
| `break main.main` | Breakpoint |
| `continue` / `c` | Devam et |
| `next` / `n` | Satır atla (step over) |
| `step` / `s` | Fonksiyona gir (step into) |
| `print x` | Değişken yazdır |
| `goroutines` | Goroutine listesi |
| `stack` | Call stack |

Analoji: `fmt.Println` debug **fotoğraf** çeker; Delve **canlı yayın** — kodun her anını durdurup inceleyebilirsin.

---

## 2. Neden Lazım?

- **Karmaşık akış**: Goroutine, channel, defer zinciri — log ile takip zor.
- **Production benzeri durum**: Test veya `dlv test` ile gerçek kod yolunda dur.
- **IDE entegrasyonu**: VS Code / Cursor Go eklentisi arka planda Delve kullanır.

Fiber handler'da request body parse hatası, middleware sırası veya panic kaynağı için breakpoint çoğu zaman en hızlı çözümdür.

---

## 3. Nasıl Yapılır?

### Debug edilecek program

```go
// cmd/app/main.go
package main

import "fmt"

func Topla(a, b int) int {
    sum := a + b
    return sum
}

func main() {
    x := 10
    y := 20
    z := Topla(x, y)
    fmt.Println("sonuc:", z)
}
```

### dlv debug oturumu

```bash
cd cmd/app
dlv debug .
```

Delve içinde:

```
(dlv) break main.main
(dlv) continue
(dlv) print x
(dlv) next
(dlv) step
(dlv) print sum
(dlv) continue
```

### Test debug

```go
// calc/calc_test.go
func TestTopla(t *testing.T) {
    got := Topla(2, 3)
    if got != 5 {
        t.Errorf("got %d", got)
    }
}
```

```bash
dlv test ./calc/ -- -test.run TestTopla
```

### Headless (uzaktan) debug

```bash
dlv debug --headless --listen=:2345 --api-version=2 ./cmd/app
# IDE bu porta bağlanır
```

### VS Code / Cursor launch.json (özet)

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Debug",
            "type": "go",
            "request": "launch",
            "mode": "debug",
            "program": "${workspaceFolder}/cmd/app"
        }
    ]
}
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. Yukarıdaki `cmd/app` programını oluştur.
2. `dlv debug .` ile `main.main`'de dur.
3. `next` ve `step` farkını `Topla` çağrısında gözlemle.
4. `dlv test` ile bir test fonksiyonunda breakpoint koy.
5. IDE'den F5 ile aynı programı debug et (varsa).

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Optimized build debug | Değişken kaybolur | `-gcflags="all=-N -l"` gerekirse |
| Breakpoint satır numarası kayması | Kod değişti | Sembol adı kullan: `break pkg.Fn` |
| Production'da dlv bırakmak | Güvenlik riski | Sadece dev/staging |
| Printf vs dlv karışıklığı | Side effect farkı | Kritik bug'ta dlv |
| Goroutine debug'da kaybolmak | Çoklu stack | `goroutines` + `goroutine <id> ` |

---

## 6. Mini Quiz

**S1:** `next` ile `step` arasındaki fark nedir?  
**S2:** Test debug için hangi dlv komutu?  
**S3:** Delve neden Go için tercih edilir?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `next` fonksiyon içine girmeden satırı tamamlar; `step` çağrılan fonksiyona girer.  
**C2:** `dlv test ./paket/ -- -test.run TestAdi`  
**C3:** Go runtime ve goroutine modeline özel tasarlanmış resmi debugger ekosistemidir.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- Bilerek off-by-one bug'ı olan döngü yaz; dlv ile değişkenleri izleyerek bul.
- En az bir goroutine + channel örneğinde `goroutines` komutunu kullan.
- `launch.json` veya not defterine kendi debug cheat sheet'ini (8 komut) yaz.
- Commit mesajı: `ders 1.10.13: delve debug alistirmasi`

---

## Sonraki Ders

→ [Ders 1.10.14 — go work — workspace (monorepo)](10-14-go-work-workspace-monorepo.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
