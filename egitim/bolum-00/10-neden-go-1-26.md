# Ders 0.10 — Neden Go 1.26.4?

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 0.9

---

## 1. Bu Nedir?

**Go 1.26.4**, Go dilinin **1.26 serisinin güncel yama (patch) sürümüdür**.

Günlük hayat analojisi:

> Telefonuna **büyük güncelleme** (1.26) gelir: yeni özellikler, daha hızlı pil yönetimi.  
> Sonra **küçük güvenlik yamaları** (1.26.1, 1.26.2 … 1.26.4) gelir — aynı telefon, daha güvenli ve stabil.  
> **1.26.4** = en güncel, en güvenli 1.26 sürümü.

Sürüm numarası okuma:

```
go1.26.4
    │  │ └── Patch: hata düzeltme, güvenlik yaması
    │  └──── Minor: yeni özellikler (geriye uyumlu)
    └─────── Major: büyük değişiklik (Go'da nadiren)
```

Go ekibi **geriye uyumluluk** sözü verir: 1.26 ile yazdığın kod, ilerideki 1.26.x yamalarında da derlenir.

---

## 2. Neden Lazım?

Ders 0.9'da "neden Go?" sorusunu cevapladık. Şimdi **hangi sürüm** sorusu:

| Neden 1.26.4? | Açıklama |
|---------------|----------|
| Güvenlik yamaları | Patch sürümlerde CVE düzeltmeleri gelir |
| Performans | 1.26 ile **Green Tea GC** varsayılan; daha az duraklama |
| Modern dil özellikleri | `new(expr)`, özyinelemeli generic, `errors.AsType` |
| Araç desteği | `go fix` ile eski kodu otomatik modernize etme |
| Eğitim tutarlılığı | Tüm dersler ve örnekler **1.26.4** hedefli |

**1.25 veya daha eski sürümle devam etmek** = yeni özellikleri ve yamaları kaçırmak demek. Üretim ortamında da güncel patch sürümü kullanılır.

---

## 3. Nasıl Yapılır?

### Sürümünü kontrol et

PowerShell:

```powershell
go version
```

Beklenen çıktı örneği:

```
go version go1.26.4 windows/amd64
```

`go1.26.x` (x herhangi bir patch) kabul edilebilir; mümkünse **1.26.4**'e güncelle (Ders 0.13).

### Go 1.26'nın öne çıkan özellikleri

Detaylı liste: [go.dev/doc/go1.26](https://go.dev/doc/go1.26)

#### 1. `new(expr)` — ifade ile pointer

Eskiden:

```go
v := int64(300)
ptr := &v
```

Go 1.26 ile:

```go
ptr := new(int64(300))
```

**Ne kolaylaştırır?** Opsiyonel struct alanları ve API yanıtlarında pointer oluşturmayı kısaltır.

#### 2. Özyinelemeli generic (recursive constraints)

Tip tanımı kendi kendini constraint içinde referans edebilir — ağaç, linked liste gibi yapılarda daha temiz generic kod.

#### 3. `errors.AsType` — tip güvenli hata ayıklama

```go
// Fikir vermesi için — ileride detaylı göreceğiz
if err, ok := errors.AsType[*MyError](err); ok {
    // err artık *MyError tipinde
}
```

Eski `errors.As` + değişken tanımlama yerine tek satırda tip güvenli kontrol.

#### 4. Green Tea GC — yeni varsayılan çöp toplayıcı

| Eski (1.25) | Yeni (1.26) |
|-------------|-------------|
| Varsayılan GC | **Green Tea GC** varsayılan |
| GC duraklamaları | %10–40 daha az overhead (workload'a göre) |

Analoji: Mutfakta bulaşık birikince tüm servis dururdu; yeni sistem **ara ara küçük partiler** halinde temizliyor — müşteri beklemesi azalır.

#### 5. `go fix` — otomatik kod modernizasyonu

```powershell
go fix ./...
```

Eski Go idiom'larını yeni sürüme uygun hale getiren dönüşümler önerir/uygular.

#### 6. Güvenlik: Post-quantum TLS

TLS el sıkışmasında kuantum sonrası döneme hazır anahtar değişimi varsayılanlara eklendi — altyapı güvenliği için önemli.

#### 7. Deneysel özellikler (ileri seviye)

- **SIMD** paketi — vektör işlemleri
- **Goroutine leak profiler** — sızıntı tespiti

Bu eğitimin ileri bölümlerinde dokunacağız; şimdilik "var olduklarını bil" yeterli.

### 1.26 vs 1.25 — özet tablo

| Konu | 1.25 | 1.26 |
|------|------|------|
| Varsayılan GC | Önceki nesil | Green Tea GC |
| `new(expr)` | Yok | Var |
| `errors.AsType` | Yok | Var |
| `go fix` | Sınırlı | Genişletilmiş |
| TLS | Klasik | Post-quantum hazırlık |

---

## 4. Dene

### Adım 1: Sürüm kaydı

```powershell
go version
go env GOVERSION GOOS GOARCH
```

Çıktıyı `notlarim.txt`'ye yapıştır. Tarih ekle.

### Adım 2: Release notes taraması

Tarayıcıda aç: [go.dev/doc/go1.26](https://go.dev/doc/go1.26)

"Major changes" bölümünden **3 madde** seç; her birini kendi cümlelerinle tek satır özetle.

### Adım 3: Kavram kartı

```
Go 1.26.4 = 1.26 serisinin en güncel yaması
Green Tea GC = daha verimli çöp toplayıcı
new(expr) = kısa pointer oluşturma
go fix = kodu modern Go'ya güncelleme aracı
```

### Adım 4: Eski sürüm uyarısı

Eğer `go1.25` veya daha eski görüyorsan, not defterine yaz:

```
Yapılacak: Ders 0.13'te Go 1.26.4 kurulumu
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| "1.25 yeter, fark etmez" | 1.26 performans ve dil özellikleri farklı; eğitim 1.26.4 üzerine kurulu. |
| "Patch sürüm ( .4 ) önemsiz" | Güvenlik açıkları çoğunlukla patch'te kapatılır; 1.26.0 ≠ 1.26.4. |
| "go1.26 ve go1.26.4 aynı şey" | Aynı minor seri; .4 daha güncel yamaları içerir. |
| "Her özelliği hemen kullanmalıyım" | Önce temeller; `new(expr)` gibi özellikler ileride doğal gelecek. |
| "go fix her şeyi bozar" | Önce git commit; sonra `go fix` çalıştır. Kontrollü kullan. |
| "Sürümü kontrol etmiyorum" | `go version` ilk gün alışkanlığı; CI/CD'de de sürüm sabitlenir. |

---

## 6. Mini Quiz

Kendin cevapla, sonra aşağıya bak.

**S1:** Go 1.26.4'teki `.4` ne anlama gelir?

**S2:** Green Tea GC ne sağlar?

**S3:** `new(int64(300))` eski yönteme göre ne kazandırır?

**S4:** `go fix ./...` komutu ne yapar?

**S5:** Bu eğitimde hedef Go sürümü nedir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Patch (yama) numarası — hata ve güvenlik düzeltmeleri.

**C2:** Varsayılan çöp toplayıcı; GC kaynaklı duraklamaları azaltır, genel performansı iyileştirir.

**C3:** Geçici değişken + `&` yazmadan doğrudan ifadeden pointer almayı sağlar; kod kısalır.

**C4:** Projede eski Go kalıplarını yeni sürüm idiom'larına otomatik dönüştürmeye yardımcı olur.

**C5:** Go 1.26.4 (1.26 serisi).

</details>

---

## 7. Ödev

**Görev 1:** [go.dev/doc/go1.26](https://go.dev/doc/go1.26) sayfasından **5 özellik** seç. Her biri için:

| Özellik | Ne işe yarar? (kendi cümlem) | Bu eğitimde ne zaman? |
|---------|------------------------------|------------------------|
| | | |

**Görev 2:** `go version` çıktının ekran görüntüsünü al. 1.26.x değilse Ders 0.13'ü öncelikli yap.

**Başarı kriteri:** Birine "Neden 1.26.4?" diye sorduğunda Green Tea GC + güvenlik yamaları + `new(expr)` üçlüsünden en az ikisini anlatabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 0.11 — Neden Fiber v3?](11-neden-fiber-v3.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
