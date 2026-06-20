# Ders 1.8.6 — Heap base address randomization (güvenlik)

🔴 **Seviye:** İleri  
**Süre:** ~35 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

**Heap base address randomization (ASLR benzeri)**, Go 1.26'da heap'in her program başlatılışında **farklı bir bellek adresinden** başlamasını sağlar. Saldırganın heap adresini tahmin etmesi zorlaşır.

```
Eski davranış   →  Heap genelde öngörülebilir adreste başlar
Go 1.26          →  Heap taban adresi rastgele seçilir (platform destekliyse)
```

Bu bir **güvenlik** özelliğidir; performans optimizasyonu değil. Bellek sızıntısı (use-after-free) ve heap overflow exploit'lerine karşı savunma katmanı ekler.

---

## 2. Neden Lazım?

Sunucu uygulamaları uzun süre çalışır. Bellek güvenliği açığı (C kütüphanesi, unsafe kod, üçüncü parti modül) varsa saldırgan:

1. Heap layout'unu keşfeder
2. Kontrollü corruption yapar
3. Kod çalıştırır (RCE)

Address randomization bu keşif adımını pahalılaştırır. Go'nun memory-safe tasarımı çoğu hatayı engeller — ama `unsafe`, cgo ve native extension'lar riski artırır.

| Tehdit | Randomization etkisi |
|--------|---------------------|
| Heap spray | Hedef adres tahmini zorlaşır |
| Use-after-free exploit | Layout keşfi maliyeti artar |
| Info leak + heap attack | İki aşamalı saldırı gecikir |

---

## 3. Nasıl Yapılır?

### Otomatik — kod değişikliği gerekmez

Go 1.26+ binary'si desteklenen platformlarda (Linux, Windows, macOS) heap randomization'ı runtime içinde uygular. Ek yapılandırma yok.

### Adres dağılımını gözlemleme (eğitim amaçlı)

```go
package main

import (
    "fmt"
    "unsafe"
)

func main() {
    for i := 0; i < 5; i++ {
        // Her çalıştırmada farklı process — farklı heap base
        s := make([]byte, 1)
        ptr := uintptr(unsafe.Pointer(&s[0]))
        fmt.Printf("Run %d — slice ptr: 0x%x\n", i+1, ptr)
        i++
    }
}
```

Her **ayrı process** başlatılışında adres farklı olmalı:

```powershell
go run . ; go run . ; go run .
```

### Güvenli kod yazımı — randomization'a ek katman

```go
// unsafe ile pointer aritmetiği — kaçın
func badExample(data []byte) {
    p := unsafe.Pointer(&data[0])
    _ = (*byte)(unsafe.Add(p, 9999)) // sınır dışı — UB riski
}

// Güvenli erişim
import "errors"

func goodExample(data []byte, idx int) (byte, error) {
    if idx < 0 || idx >= len(data) {
        return 0, errors.New("index out of range")
    }
    return data[idx], nil
}
```

### Fiber + cgo projelerinde

cgo kullanıyorsan C tarafındaki buffer yönetimini sıkı tut. Go heap randomization C heap'ini etkilemez — iki ayrı bellek alanı.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Go 1.26.4 ile basit pointer yazdırma programını 3 kez ayrı process olarak çalıştır.
2. Adreslerin farklı olduğunu doğrula.
3. `unsafe` kullanan küçük bir örnek yaz; `-gcflags="-m"` ve code review ile riskleri listele.
4. Projende `unsafe` import eden dosyaları bul: `grep -r "unsafe" .`
5. Her biri için "gerekli mi?" notu düş.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Randomization = tam güvenlik sanmak | Defense in depth; input validation, least privilege |
| Pointer değerini loglayıp production'da bırakmak | Info leak riski; debug-only yap |
| cgo C buffer'ını Go randomization sanmak | Ayrı heap; C tarafını ayrı denetle |
| `unsafe` ile performans kovalamak | Önce profil; güvenlik review zorunlu |
| Eski Go'da aynı korumayı varsaymak | Go 1.26+ gerekli |

---

## 6. Mini Quiz

**S1:** Heap base address randomization ne sağlar?

**S2:** Bu özellik performans mı güvenlik mi odaklı?

**S3:** Go'da hangi kod parçaları randomization'ın ötesinde ek risk taşır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Heap'in her process başlangıcında farklı adreste olması; adres tabanlı saldırıları zorlaştırır.

**C2:** Güvenlik odaklı.

**C3:** `unsafe` paketi, cgo ile C bellek yönetimi, üçüncü parti native kütüphaneler.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

**Görev:** Proje güvenlik checklist'i oluştur.

- `unsafe` kullanımı var mı? Liste.
- cgo bağımlılığı var mı? Liste.
- Go 1.26.4 minimum sürüm olarak `go.mod`'da mı?
- Heap randomization'ın ne koruyup ne koramadığını 5 maddede özetle.

**Başarı kriteri:** Randomization'ın exploit chain'deki rolünü bir cümleyle anlatabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.8.7 — io.ReadAll — ~2x hız artışı](08-07-io-readall-2x-hiz-artisi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
