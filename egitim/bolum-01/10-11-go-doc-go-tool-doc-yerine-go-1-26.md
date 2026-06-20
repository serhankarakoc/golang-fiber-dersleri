# Ders 1.10.11 — go doc — go tool doc yerine (Go 1.26)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

Go **1.26** ile **`cmd/doc`** ve **`go tool doc`** kaldırıldı. Dokümantasyon sorgulama için tek komut:

```bash
go doc fmt.Println
go doc net/http Handler
go doc -all encoding/json
go doc -src os.Open
```

`go doc`, paket/fonksiyon/type yorumlarını (godoc) terminalde gösterir. IDE tooltip'lerinin kaynağı da aynı yorumlardır.

```go
// Topla iki tamsayiyi toplar.
func Topla(a, b int) int {
    return a + b
}
```

Analoji: Kodunun **sözlüğü** — export edilen her kelimenin (sembolün) tanımını hızlıca okursun.

---

## 2. Neden Lazım?

- **Hızlı referans**: Tarayıcı açmadan stdlib API'sini hatırlarsın.
- **Yorum disiplini**: Exported sembollerde godoc yazmak `go doc` çıktısını zenginleştirir.
- **Go 1.26 uyumu**: Eski script'lerde `go tool doc` artık çalışmaz; `go doc` kullan.

Fiber handler'ları, middleware imzaları ve internal paketler için tutarlı godoc, ekip onboarding'ini hızlandırır.

---

## 3. Nasıl Yapılır?

### Temel komutlar

```bash
# Paket ozeti
go doc fmt

# Belirli fonksiyon
go doc fmt.Errorf

# Tum export edilen semboller
go doc -all strings

# Kaynak kodu goster
go doc -src io.Copy

# URL benzeri path
go doc net/http.ListenAndServe
```

### Kendi paketinde

```go
// mathutil/math.go
package mathutil

// Ortalama, slice'in aritmetik ortalamasini dondurur.
// Bos slice icin 0 doner.
func Ortalama(vals []float64) float64 {
    if len(vals) == 0 {
        return 0
    }
    var sum float64
    for _, v := range vals {
        sum += v
    }
    return sum / float64(len(vals))
}
```

```bash
cd mathutil
go doc Ortalama
go doc -all .
```

### Yorum kuralları (godoc)

- Exported isimlerin **hemen üstünde** tam cümle; isimle başla: "Ortalama, ..."
- Boş satır paragraf ayrımı
- Markdown değil; düz metin + indent ile örnek kod bloğu

```go
// Ornek kullanim:
//
//     m := mathutil.Ortalama([]float64{1, 2, 3})
```

### pkg.go.dev ile ilişki

[pkg.go.dev](https://pkg.go.dev/) aynı yorumları web'de gösterir. `go doc` offline/terminal alternatifidir.
### Üretim ipuçları

- Sıra: `RequestID` → `Logger` → `Recover` → `CORS` → `Auth` → handler.
- `/health` ve `/metrics` için auth/rate-limit muafiyeti düşün.
- Middleware'de ağır iş yapma; async kuyruğa at.


---

## 4. Dene

1. `mathutil` paketinde `Ortalama` ve `Maksimum` fonksiyonlarına godoc yaz.
2. `go doc Ortalama` ve `go doc -all mathutil` çıktılarını karşılaştır.
3. Yorumu kasıtlı sil; çıktının nasıl değiştiğini gör.
4. `go doc -src` ile stdlib'den bir fonksiyonun kaynağını incele.
5. Eski `go tool doc` komutunu dene; "unknown command" benzeri hatayı not al (Go 1.26).

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Export edilen sembole yorum yok | `go doc` boş | Her export'a godoc |
| "Bu fonksiyon ..." ile başlamama | Godoc convention | İsimle başlayan cümle |
| `go tool doc` kullanmaya devam | Go 1.26'da kaldırıldı | `go doc` |
| Internal pakete aşırı doc | Gürültü | Public API odaklı |
| Markdown tablo godoc'ta | Render bozuk | Düz metin + indent |

---

## 6. Mini Quiz

**S1:** Go 1.26'da hangi doc komutu kaldırıldı?  
**S2:** Godoc yorumu nereye yazılır?  
**S3:** `go doc -all` ne gösterir?

**S4:** Logger middleware neden en üstte olmalı?

**S5:** `Next()` çağrılmazsa ne olur?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `go tool doc` (ve `cmd/doc`).  
**C2:** Exported sembolün hemen üstündeki yorum bloğuna.  
**C3:** Paketteki tüm export edilen sembollerin dokümantasyonunu.

**C4:** Tüm isteklerin izini tutar; altta kalırsa erken kesilen istekler loglanmaz.
**C5:** Handler zinciri kesilir; istek yanıtsız kalabilir.

</details>

---

## 7. Ödev

- Küçük bir pakette en az 5 exported sembol için godoc yaz.
- README'de "API referansı için `go doc -all ./...`" notu ekle.
- Bir stdlib paketini `go doc` ile keşfet; 3 ilginç fonksiyon not al.
- Commit mesajı: `ders 1.10.11: godoc ve go doc kullanimi`

---

## Sonraki Ders

→ [Ders 1.10.12 — go mod init varsayılan sürüm davranışı (Go 1.26)](10-12-go-mod-init-varsayilan-surum-davranisi-go-1-26.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
