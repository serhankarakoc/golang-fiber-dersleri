# Ders 9.20 — Açık Kaynak Katkısı: Fiber'a PR Gönderme

🏆 **Seviye:** Uzman  
**Süre:** ~60 dakika  
**Ön koşul:** Ders 9.19

---

## 1. Bu Nedir?

**Open source contribution**, açık kaynak projeye kod, dokümantasyon veya test katkısıdır. Fiber'a PR süreci:

```
Issue bul/seç → Fork → Branch → Kod → Test → PR → Review → Merge
```
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

- Portfolyo: "Fiber'a merged PR" güçlü sinyal
- Framework derinliği
- Topluluk ağı
- İlk katkı için iyi hedef: doc fix, test, küçük bug

---

## 3. Nasıl Yapılır?

### İlk katkı için uygun işler

| Etiket | Zorluk | Örnek |
|--------|--------|-------|
| `good first issue` | Kolay | Typo, doc |
| `help wanted` | Orta | Küçük bug fix |
| `enhancement` | Zor | Yeni özellik |

### Adım adım

```powershell
# 1. Fork (GitHub UI)

# 2. Clone fork
git clone https://github.com/SENIN/fiber.git
cd fiber
git remote add upstream https://github.com/gofiber/fiber.git

# 3. Branch
git checkout -b fix/bind-empty-body

# 4. Değişiklik + test
go test ./...

# 5. Commit (conventional)
git commit -m "fix(bind): handle empty body gracefully"

# 6. Push + PR
git push origin fix/bind-empty-body
# GitHub'da PR aç — upstream main'e
```

### PR şablonu

```markdown
## Açıklama
Empty body POST isteğinde Bind().Body panic yerine anlamlı hata döner.

## Değişiklik tipi
- [x] Bug fix
- [ ] Breaking change

## Test
- [x] Unit test eklendi
- [x] Mevcut testler geçiyor

## İlgili issue
Fixes #1234
```

### Review süreci

- Maintainer feedback → değişiklik push
- CI yeşil olmalı
- Squash merge veya rebase (proje tercihi)
- Sabırlı ol: büyük projeler günler sürebilir

### Katkı dışı yollar

- Dokümantasyon düzeltme (docs fiber.dev)
- Stack Overflow cevapları
- Minimal repro issue açma
- Türkçe tutorial yazma (bu eğitim!)

### Davranış kuralları

- CODE_OF_CONDUCT.md oku
- Nazik ve yapıcı iletişim
- Issue'da "assign me" demeden büyük işe başlama
- Breaking change için önce discussion
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-20 -Force
cd alistirmalar/ders-9-20
go mod init ders-9-20
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Açık Kaynak Katkısı: Fiber'a PR Gönderme** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

```powershell
go run .
# veya test için:
go test -v .
```

### Adım 3 — Bilerek boz

- Import yolunu yanlış yap veya zorunlu bir config alanını sil.
- Terminal çıktısındaki hata mesajını kopyala; hangi satırda olduğunu not et.

### Adım 4 — Düzelt ve özetle

Hatayı gider. 3 cümleyle ne öğrendiğini yaz: (1) kavram, (2) hata nedeni, (3) üretimde dikkat edilecek nokta.


---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Büyük PR ilk katkı | < 50 satır doc/test |
| Issue açmadan büyük feature | Önce discussion |
| Test eklemeden fix | Her fix'e test |
| Upstream sync etmemek | `git fetch upstream && rebase` |
| Review'da savunmacı olmak | Feedback'i öğrenme fırsatı |

---

## 6. Mini Quiz

**S1:** İlk PR için ideal boyut?

**S2:** Conventional commit neden?

**S3:** Bu konuyu üretimde ilk nerede kullanırsın?

**S4:** Fiber v3 ile v2 arasındaki handler imza farkı?

**S5:** Hata ayıklarken ilk bakacağın yer?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Doc/test fix; < 50 satır ideal.

**C2:** Changelog otomasyonu; semantic anlam.

**C3:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C4:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.
**C5:** Terminal logu + HTTP status + ilgili middleware çıktısı.

</details>

---

## 7. Ödev

Fiber fork + en az 1 PR (doc, test veya fix) — merged olmasa bile PR linki kaydet.

---

## Bölüm 9 Tamamlandı

Uzmanlık yolculuğunu tamamladın. Sıradaki: [Ekler](../../ekler/README.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
