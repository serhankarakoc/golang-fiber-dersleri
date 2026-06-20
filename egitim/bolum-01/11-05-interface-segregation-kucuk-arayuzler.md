# Ders 1.11.5 — Interface segregation — küçük arayüzler

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.11 — İleri Go Desenleri

---

## 1. Bu Nedir?

**Interface segregation (arayüz ayrımı)**, istemcilerin **kullanmadığı metodları** içeren şişkin arayüzlere bağımlı olmamasını savunur. Go'da bu, **küçük, odaklı arayüzler** tanımlamak demektir.

```go
// Kotu — tek dev arayuz
type Storage interface {
    Get(key string) ([]byte, error)
    Set(key string, val []byte) error
    Delete(key string) error
    List(prefix string) ([]string, error)
    Backup(path string) error
}

// Iyi — rol bazli parcalama
type Reader interface {
    Get(key string) ([]byte, error)
}

type Writer interface {
    Set(key string, val []byte) error
    Delete(key string) error
}
```

Go'nun **implicit interface** modeli bu prensibi doğal destekler: Tip, kullandığın metodları implement ederse arayüze uyar; `implements` anahtar kelimesi yok.

Analoji: **Swiss Army bıçağı** yerine ihtiyacın olan **tek alet** — sadece okuyan kod yazma arayüzünü görmez.

---

## 2. Neden Lazım?

- **Mock kolaylığı**: 2 metodlu arayüz mock'lamak 10 metoddan kolay.
- **Bağımlılık azaltma**: Handler sadece `Reader` görür; backup yetkisi yok.
- **Derleme hızı / netlik**: Küçük arayüz niyeti açıkça söyler.
- **Go proverb**: *"The bigger the interface, the weaker the abstraction."*

Fiber'da `io.Reader` / `io.Writer` ayrımı stdlib'in en iyi örneğidir.

---

## 3. Nasıl Yapılır?

### Şişkin arayüz sorunu

```go
// service/report.go — sadece okuma yapar
type ReportService struct {
    Store Storage // Backup metoduna ihtiyaci yok
}
```

### Segregation uygulaması

```go
// storage/storage.go
package storage

type Getter interface {
    Get(key string) ([]byte, error)
}

type Setter interface {
    Set(key string, val []byte) error
}

type Deleter interface {
    Delete(key string) error
}

// Birlestirme gerektiginde kompozisyon
type ReadWriter interface {
    Getter
    Setter
}
```

```go
// service/report.go
type ReportService struct {
    Store storage.Getter // sadece Get
}

func (s *ReportService) Ozet(key string) (string, error) {
    b, err := s.Store.Get(key)
    if err != nil {
        return "", err
    }
    return string(b), nil
}
```

### Accept interfaces, return structs

```go
// Parametre: dar arayuz
func Export(r storage.Getter, w io.Writer) error {
    data, err := r.Get("rapor")
    if err != nil {
        return err
    }
    _, err = w.Write(data)
    return err
}

// Donus: concrete (test + genisleme)
func NewMemoryStore() *MemoryStore { ... }
```

### stdlib örneği

```go
type Reader interface { Read(p []byte) (n int, err error) }
type Writer interface { Write(p []byte) (n int, err error) }
type ReadWriter interface { Reader; Writer }
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `MemoryStore` concrete tipi yaz (`Get`, `Set`, `Delete`).
2. `ReportService` yalnızca `Getter` alsın.
3. Fake getter (tek metod) ile servis testi yaz — mock kütüphanesi olmadan.
4. Şişkin `Storage` ile aynı testi yaz; fake'in kaç metod implement etmek zorunda kaldığını say.
5. `ReadWriter` birleşik arayüzün nerede gerekli olduğunu dokümante et.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| Her struct için arayüz | Premature abstraction | Tüketici tanımlasın (Go idiom) |
| 20 metodlu "DomainService" | Mock cehennemi | Rol bazlı böl |
| Arayüzü implement eden tipte | Gereksiz | Concrete döndür |
| any/interface{} kaçışı | Tip güvenliği kaybı | Dar arayüz |
| Embedding ile şişirme | Yine büyük arayüz | Sadece gerekli embed |

---

## 6. Mini Quiz

**S1:** Interface segregation ne önerir?  
**S2:** Go'da arayüzü kim tanımlamalı — producer mı consumer mı?  
**S3:** "Accept interfaces, return structs" ne demek?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İstemcileri kullanmadıkları metodlara zorlamayan küçük arayüzler.  
**C2:** Genelde consumer (kullanan paket) — ihtiyacı kadar dar arayüz.  
**C3:** Fonksiyon parametresi arayüz, dönüş değeri concrete tip.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Mevcut bir projende (veya hayali API'de) 8 metodlu arayüzü 3 küçük arayüze böl.
- Her arayüz için 1 cümlelik "kim kullanır" notu.
- `io` paketinden 3 composable arayüz örneği bul (`go doc io`).
- Commit mesajı: `ders 1.11.5: interface segregation storage`

---

## Sonraki Ders

→ [Ders 1.11.6 — Reflection (reflect paketi) — ne zaman, ne zaman kullanma](11-06-reflection-reflect-paketi-ne-zaman-ne-zaman-kullanma.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
