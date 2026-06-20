# Ders 1.5.4 — Sentinel hatalar: var ErrNotFound = errors.New(...)

🟡 **Seviye:** Orta  
**Süre:** ~30 dakika  
**Modül:** Modül 1.5 — Hata Yönetimi

---

## 1. Bu Nedir?

**Sentinel hata**, karşılaştırma için tanımlanan paket seviyesinde sabit bir `error` değeridir:

```go
var ErrNotFound = errors.New("kayit bulunamadi")
var ErrConflict = errors.New("kayit zaten mevcut")
```

"Sentinel" ( nöbetçi ) terimi, bu hatanın belirli bir durumu **işaret ettiğini** vurgular — tıpkı nöbetçi direğin sınırı göstermesi gibi.

Standart kütüphanede örnekler:

```go
io.EOF
sql.ErrNoRows
os.ErrNotExist
context.Canceled
```

Kullanım:

```go
func FindUser(id int) (*User, error) {
    user, ok := cache[id]
    if !ok {
        return nil, ErrNotFound
    }
    return user, nil
}

// Çağıran taraf
user, err := FindUser(99)
if errors.Is(err, ErrNotFound) {
    // 404 döndür
}
```

---

## 2. Neden Lazım?

String karşılaştırma (`err.Error() == "kayit bulunamadi"`) kırılgandır — mesaj değişince kod bozulur. Sentinel hatalar **kimlik** taşır:

```go
// Kötü
if err.Error() == "not found" { ... }

// İyi
if errors.Is(err, ErrNotFound) { ... }
```

API katmanında sentinel → HTTP status eşlemesi net olur:

| Sentinel | HTTP |
|----------|------|
| `ErrNotFound` | 404 |
| `ErrUnauthorized` | 401 |
| `ErrConflict` | 409 |

---

## 3. Nasıl Yapılır?

### Paket tasarımı

```go
// store/errors.go
package store

import "errors"

var (
    ErrNotFound  = errors.New("store: kayit bulunamadi")
    ErrDuplicate = errors.New("store: kayit zaten var")
)
```

```go
// store/user.go
package store

func (s *Store) GetUser(id int) (*User, error) {
    row := s.db.QueryRow("SELECT ... WHERE id = ?", id)
    var u User
    if err := row.Scan(&u.ID, &u.Name); err != nil {
        if errors.Is(err, sql.ErrNoRows) {
            return nil, ErrNotFound
        }
        return nil, fmt.Errorf("store: kullanici okunamadi: %w", err)
    }
    return &u, nil
}
```

```go
// api/handler.go
func (h *Handler) GetUser(w http.ResponseWriter, r *http.Request) {
    user, err := h.store.GetUser(id)
    if errors.Is(err, store.ErrNotFound) {
        http.Error(w, "kullanici bulunamadi", http.StatusNotFound)
        return
    }
    if err != nil {
        http.Error(w, "sunucu hatasi", http.StatusInternalServerError)
        return
    }
    json.NewEncoder(w).Encode(user)
}
```

### Sentinel + wrap birlikte

Sentinel döndürüp üst katmanda wrap edebilirsin; `errors.Is` yine çalışır:

```go
return fmt.Errorf("profil yuklenemedi: %w", ErrNotFound)
// errors.Is(err, ErrNotFound) → true
```

### İsimlendirme kuralı

- `Err` öneki: `ErrNotFound`, `ErrTimeout`
- Export edilmiş (büyük harf) — dış paketler karşılaştırabilsin
- Mesajda paket adı: `"store: kayit bulunamadi"`
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `alistirmalar/ders-1-5-4/` altında `store` paketi oluştur.
2. `ErrNotFound` ve `ErrDuplicate` tanımla.
3. Bellek içi `map[int]string` ile `Get` ve `Create` yaz.
4. Var olmayan ID ile `Get` → `errors.Is(err, ErrNotFound)` doğrula.
5. Aynı ID ile `Create` → `ErrDuplicate` doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Sentinel'i fonksiyon içinde tanımlamak | Paket seviyesinde `var ErrX = ...` |
| Her hatayı sentinel yapmak | Sadece programatik karar gerektiren durumlar |
| Mesajı değiştirip `Is`'i kırmak | Sentinel mesajını API dışına taşıma |
| `==` ile karşılaştırma (wrap varken) | `errors.Is` kullan |
| Çok fazla sentinel | İlgili olanları grupla; custom type düşün (Ders 1.5.5) |

---

## 6. Mini Quiz

**S1:** Sentinel hata neden paket seviyesinde tanımlanır?  
**S2:** `errors.Is(err, ErrNotFound)` wrap edilmiş hatada neden çalışır?  
**S3:** `sql.ErrNoRows` ile kendi `ErrNotFound`'un arasındaki fark nedir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Tek referans noktası; tüm paket aynı kimliği kullanır.  
**C2:** `%w` ile sarmalanmış zincirde sentinel aranır.  
**C3:** `sql.ErrNoRows` DB katmanına özgü; `ErrNotFound` domain/API anlamını taşır — genelde DB hatasını domain sentinel'ine dönüştürürsün.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Mini REST handler: GET `/users/{id}` — bulunamazsa 404, bulunursa 200.
- En az iki sentinel tanımla ve HTTP status ile eşle.
- Wrap zinciri ekle; `errors.Is`'in hâlâ çalıştığını test et.
- Commit: `ders 1.5.4: sentinel-hatalar`

---

## Sonraki Ders

→ [Ders 1.5.5 — Özel hata tipleri ve struct](05-05-ozel-hata-tipleri-ve-struct.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
