# Ders 1.11.7 — unsafe paketi — uyarı ve sınırlar

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.11 — İleri Go Desenleri

---

## 1. Bu Nedir?

**`unsafe` paketi**, Go'nun tip güvenliği kurallarını **bilinçli olarak bypass** eder. Pointer aritmetiği, bellek düzeni varsayımları ve `uintptr` dönüşümleri içerir.

```go
import "unsafe"

var x int = 42
p := unsafe.Pointer(&x)
// Tehlikeli: tip bilgisi kaybolur
```

Go spec: **`unsafe` kullanan kod Go garantileri dışındadır** — yeni Go sürümünde kırılabilir.

Analoji: **Yüksek voltaj odası** — gerekmedikçe girmezsin; girersen koruyucu ekipman (derin bilgi) şart.

---

## 2. Neden Lazım?

**Meşru kullanım alanları (genelde stdlib / runtime seviyesi):**

- Sistem çağrıları ve düşük seviye optimizasyon
- `sync/atomic` eski kalıpları (artık çoğu `atomic` typed API ile)
- Cgo ile bellek paylaşımı
- Zero-copy string ↔ []byte (riskli; Go 1.20+ `unsafe.String` / `unsafe.Slice`)

**Senin uygulaman için:** %99 ihtimalle **gerekmez**. Fiber/HTTP servisinde `unsafe` neredeyse hiç görülmez.

---

## 3. Nasıl Yapılır?

### unsafe.Sizeof, Alignof, Offsetof

```go
type Node struct {
    A int32
    B int64
}

fmt.Println(unsafe.Sizeof(Node{}))     // struct boyutu
fmt.Println(unsafe.Offsetof(Node{}.B)) // B alaninin offset'i
```

Padding ve hizalama anlamak için — günlük kod değil.

### Pointer ↔ uintptr (dikkat)

```go
// YANLIS ORNEK — GC ile oynar, kullanma
// uintptr saklanirsa pointer korunmaz
```

Go doc: `uintptr` → `unsafe.Pointer` dönüşümü **hemen** kullanılmalı; arada değişken tutma.

### Go 1.20+ string/slice (stdlib içi kalıp)

```go
// Sadece okuma, degistirme YASAK — string immutable
func bytesFromString(s string) []byte {
    if len(s) == 0 {
        return nil
    }
    return unsafe.Slice(unsafe.StringData(s), len(s))
}
```

**Uyarı:** Dönen slice üzerinden yazmak tanımsız davranış. Production'da `[]byte(s)` kopyası tercih edilir.

### Güvenli alternatifler

| unsafe ihtiyacı | Alternatif |
|-----------------|------------|
| Hızlı string→[]byte | Kopya kabul et veya `strings.Builder` |
| Binary layout | `encoding/binary` |
| C bellek | cgo + C API (Ders 1.11.9) |
| Atomic | `sync/atomic` typed |

### //go:linkname (ileri, dokunma)

Stdlib iç bağlantılar; uygulama kodunda **kullanma**.
### Üretim ipuçları

- `internal/` dışa açılmasın; public API sadece HTTP endpoint.
- Config tek yerden (`config.Load()`); magic string dağınıklığını önle.
- Makefile ile `run`, `test`, `migrate` komutlarını standartlaştır.


---

## 4. Dene

1. `Node` struct için `Sizeof` ve field offset'lerini yazdır.
2. `[]byte(s)` vs `unsafe` slice micro-benchmark — farkı gör, yine de kopyayı tercih et.
3. `unsafe.Pointer` ile yanlış tipe cast eden kod yaz; neden panic/bug riski olduğunu not al (çalıştırmak zorunda değilsin).
4. Projende `grep -r unsafe` — muhtemelen sıfır; stdlib kaynak okumayı öner.
5. "unsafe kullanma checklist" (3 soru) yaz.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Performans için unsafe | Erken optimizasyon | Profil, sonra karar |
| uintptr'i saklamak | GC pointer'ı kaybeder | Anında Pointer'a çevir |
| String bytes mutate | UB, crash | Kopya slice |
| Vendor unsafe kopyala | Sürüm kırılır | Std API bekle |
| unsafe + race | Felaket | Mutex / channel |

---

## 6. Mini Quiz

**S1:** unsafe kullanan kodun garantisi nedir?  
**S2:** Application kodunda unsafe ne sıklıkta?  
**S3:** String'den zero-copy []byte neden riskli?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Go 1 compatibility guarantee dışında; sürüm yükseltmesinde kırılabilir.  
**C2:** Neredeyse hiç — stdlib/runtime/cgo hariç.  
**C3:** String immutable; slice yazılırsa bellek bozulur.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- `encoding/binary` ile struct serialize et — unsafe olmadan.
- unsafe.Sizeof ile iki struct padding farkını açıkla (alan sırası değiştir).
- "Ne zaman unsafe düşünülür?" akış şeması (mermaid veya madde) — sonuç: neredeyse hiç.
- Commit mesajı: `ders 1.11.7: unsafe uyarilari ve binary alternatif`

---

## Sonraki Ders

→ [Ders 1.11.8 — go:generate ve kod üretimi](11-08-go-generate-ve-kod-uretimi.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
