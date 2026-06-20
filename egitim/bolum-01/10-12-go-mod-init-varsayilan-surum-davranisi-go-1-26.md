# Ders 1.10.12 — go mod init varsayılan sürüm davranışı (Go 1.26)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

Go **1.26**'da **`go mod init`** yeni `go.mod` dosyalarında **`go` satırını daha düşük bir sürümle** başlatır — amaç, modülün hâlâ desteklenen eski Go sürümleriyle uyumlu olmasını teşvik etmek.

Kural (Go 1.26 toolchain ile):

| Toolchain | `go.mod` içindeki varsayılan `go` |
|-----------|-----------------------------------|
| Go 1.26.x | `go 1.25.0` |
| Go 1.26 RC | `go 1.24.0` |
| Genel kural | `1.N.X` → `go 1.(N-1).0` |

```bash
go mod init example.com/projem
cat go.mod
```

Örnek çıktı (Go 1.26 ile):

```
module example.com/projem

go 1.25.0
```

Daha yeni dil özelliği gerekiyorsa bilinçli yükseltme:

```bash
go get go@1.26.4
```

Analoji: Yeni apartman anahtarı (toolchain) en son model; kapı etiketine (go.mod) bir önceki nesil yazılıyor — daha geniş komşu (CI makinesi) uyumluluğu için.

---

## 2. Neden Lazım?

- **Geriye uyumluluk**: Modülünü Go 1.25 ile de derleyebilme hedefi.
- **Erken `go 1.26` yazmak**: Bağımlılıkları gereksiz yere yeni sürüme zorlar.
- **CI matrisi**: Farklı Go versiyonlarında test eden ekipler için mantıklı varsayılan.

Sen yine Go 1.26 toolchain ile geliştirsin; `go` satırı modülün **minimum language version** vaadidir, `toolchain` satırı ise hangi Go'nun seçileceğini yönlendirebilir.

---

## 3. Nasıl Yapılır?

### Yeni modül oluşturma

```bash
mkdir yeni-proje && cd yeni-proje
go mod init github.com/serhankarakoc/yeni-proje
go mod edit -print
```

### Sürümü bilinçli yükseltme

```bash
# Go 1.26 ozellikleri kullanacaksan
go get go@1.26.4

# go.mod ornegi:
# go 1.26.4
# toolchain go1.26.4
```

### toolchain satırı

Go 1.21+ ile `toolchain` direktifi, projede belirtilen minimum Go'dan daha yeni bir toolchain indirip kullanabilir:

```
go 1.25.0
toolchain go1.26.4
```

### Eski projeler

Mevcut `go.mod` dosyaları **otomatik değişmez** — sadece yeni `go mod init` etkilenir.

### Pratik karar ağacı

```
Yeni kütüphane (geniş kitle)?
  → Varsayılan go 1.25 bırak
Internal servis (tek Go sürümü)?
  → go get go@1.26.4 ile hizala
Go 1.26-only API (ArtifactDir vb.)?
  → go satırını 1.26+ yap
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Geçici dizinde `go mod init test/mod-init-davranis` çalıştır.
2. `go.mod` içindeki `go` satırını not al; `go version` ile toolchain karşılaştır.
3. `go get go@1.26.4` uygula; diff'i incele.
4. `go mod edit -go=1.25.0` ile geri almayı dene.
5. README'ye "minimum Go sürümü" bölümü ekle.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| go satırını toolchain sanmak | Farklı kavramlar | README'de ikisini de belirt |
| 1.26 API + go 1.24 mod | Derleme/feature hatası | API ile go satırını hizala |
| init sonrası go get unutmak | Eski stdlib varsayımı | İhtiyaç varsa `go get go@` |
| CI'da eski Go + yeni kod | Build fail | Modül go satırına uygun CI |
| go.work ile karıştırma | Workspace ayrı konu | Ders 1.10.14 |

---

## 6. Mini Quiz

**S1:** Go 1.26 ile `go mod init` varsayılan `go` satırı nedir?  
**S2:** Bu değişiklik mevcut projeleri etkiler mi?  
**S3:** Minimum sürümü yükseltmek için hangi komut?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `go 1.25.0` (1.26 stable toolchain için).  
**C2:** Hayır; sadece yeni oluşturulan go.mod dosyaları.  
**C3:** `go get go@1.26.4` (veya istenen sürüm).

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Yeni modül aç; varsayılan `go` satırını ekran görüntüsüyle dokümante et.
- Go 1.26 özelliği kullanan kod yazıyorsan `go` satırını güncelle; gerekçeyi README'ye yaz.
- Takım politikası taslağı: kütüphane vs servis için farklı minimum sürüm kuralları.
- Commit mesajı: `ders 1.10.12: go mod init go 1.26 davranisi`

---

## Sonraki Ders

→ [Ders 1.10.13 — dlv (Delve) — debugger, breakpoint, step](10-13-dlv-delve-debugger-breakpoint-step.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
