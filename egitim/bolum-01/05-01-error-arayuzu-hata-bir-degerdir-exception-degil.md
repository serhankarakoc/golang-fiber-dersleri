# Ders 1.5.1 — error arayüzü — hata bir değerdir, exception değil

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.5 — Hata Yönetimi

---

## 1. Bu Nedir?

Go'da **hata (error)**, Java veya Python'daki **exception** değildir. Hata, fonksiyonun döndürdüğü normal bir **değerdir** — tıpkı `int` veya `string` gibi.

Standart kütüphanedeki `error` arayüzü tek bir metottan oluşur:

```go
type error interface {
    Error() string
}
```

Herhangi bir tip `Error() string` metodunu implement ederse `error` olur. Fonksiyonlar başarısız olduğunda genellikle `(sonuc, error)` çifti döner:

```go
func Bol(a, b float64) (float64, error) {
    if b == 0 {
        return 0, fmt.Errorf("sifira bolme: b=%v", b)
    }
    return a / b, nil
}
```

`nil` hata demek "her şey yolunda" demektir. Go'da **try/catch yoktur**; hataları açıkça kontrol edersin:

```go
sonuc, err := Bol(10, 0)
if err != nil {
    log.Println("hata:", err)
    return
}
fmt.Println("sonuc:", sonuc)
```

Analoji: Exception bir **yangın alarmı**dır — patlar, stack trace fırlatır, yakalanmazsa program çöker. Go'daki error ise **kırmızı ışık**tır: dur, kontrol et, yönünü değiştir; program akışı senin elinde kalır.

---

## 2. Neden Lazım?

Go'nun "açık hata yönetimi" felsefesi üç şeyi zorunlu kılar:

1. **Her hata görünür olur** — `if err != nil` atlanırsa derleyici uyarmaz ama kod review'da hemen fark edilir.
2. **Kontrol akışı tahmin edilebilir** — exception fırlatıldığında kod nerede duracağını tahmin etmek zordur; Go'da hata satırı bellidir.
3. **Performans** — exception mekanizması stack unwinding maliyeti taşır; Go'daki error değerleri hafiftir.

Backend geliştirirken her HTTP handler, veritabanı sorgusu ve dosya okuma işlemi hata dönebilir. Bu model sayesinde hata yolunu tasarlarken "ne olursa ne yaparım?" sorusunu kodun her katmanında net cevaplarsın.

---

## 3. Nasıl Yapılır?

### Temel kalıp: çoklu dönüş değeri

```go
package main

import (
    "fmt"
    "os"
)

func DosyaOku(yol string) ([]byte, error) {
    return os.ReadFile(yol)
}

func main() {
    veri, err := DosyaOku("config.json")
    if err != nil {
        fmt.Fprintf(os.Stderr, "dosya okunamadi: %v\n", err)
        os.Exit(1)
    }
    fmt.Printf("%d byte okundu\n", len(veri))
}
```

### Hata zinciri: katmanlar arası iletim

```go
func KullaniciGetir(id int) (*User, error) {
    user, err := repo.FindByID(id)
    if err != nil {
        return nil, fmt.Errorf("kullanici getirilemedi (id=%d): %w", id, err)
    }
    return user, nil
}
```

Burada `%w` (wrap) ile alt hatayı sarmalarsın — sonraki derslerde `errors.Is` ve `errors.As` ile bu zinciri gezersin.

### Exception dillerinden gelenler için karşılaştırma

| Java / Python | Go |
|---|---|
| `throw new Exception(...)` | `return nil, errors.New("...")` |
| `try { ... } catch (e) { ... }` | `if err != nil { ... }` |
| `finally` | `defer` (temizlik için) |
| Unchecked exception | Yok — her hata explicit |
### Üretim ipuçları

- Connection pool `MaxConns` değerini DB limitinin altında tut.
- Migration'ları CI'da otomatik çalıştır; prod'da manuel onaylı.
- Repository'de ham SQL; iş kuralı service katmanında kalsın.


---

## 4. Dene

1. `alistirmalar/ders-1-5-1/` klasöründe `main.go` oluştur.
2. `Bol(a, b float64) (float64, error)` fonksiyonunu yaz; sıfıra bölmeyi reddet.
3. `main` içinde üç çağrı yap: `(10, 2)`, `(10, 0)`, `(0, 5)`.
4. Her çağrıda `err != nil` kontrolü yap; hata varsa mesajı yazdır, yoksa sonucu yazdır.
5. `go run .` ile çalıştır; sıfıra bölme durumunda programın **çökmediğini**, sadece hata mesajı verdiğini gözlemle.

**Beklenen çıktı (örnek):**

```
sonuc: 5
hata: sifira bolme: b=0
sonuc: 0
```

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| `err` kontrolünü atlama | Sessiz hata, zor debug | Her `(sonuc, err)` çiftinde `if err != nil` |
| Hata yerine `panic` kullanma | Normal akış bozulur | `panic` sadece geri dönülemez durumlar için (Ders 1.5.8) |
| `_` ile hatayı yutmak | `sonuc, _ := fn()` hatayı gizler | Bilinçli değilse `_` kullanma |
| Exception mantığıyla `return` atlama | Go'da finally yok | `defer` ile temizlik yap |
| Her yerde `log.Fatal` | Test edilemez, akış keser | Hatayı döndür, üst katmanda karar ver |

---

## 6. Mini Quiz

**S1:** Go'da `error` arayüzü kaç metot içerir ve adı nedir?  
**S2:** `if err != nil` bloğuna girilmemesi ne anlama gelir?  
**S3:** Go'da neden try/catch yoktur?

**S4:** Parametreli sorgu neden şart?

**S5:** Repository pattern'in amacı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Tek metot: `Error() string`.  
**C2:** İşlem başarılı; hata değeri `nil`.  
**C3:** Go tasarımında hatalar kontrol akışının ayrılmaz parçasıdır; gizli exception fırlatma yerine açık dönüş tercih edilir.

**C4:** SQL injection saldırısını önler; kullanıcı girdisi SQL parçası olamaz.
**C5:** DB erişimini iş kurallarından ayırır; testte mock'lanabilir.

</details>

---

## 7. Ödev

- `error` ile exception arasındaki farkı 3 maddede özetle.
- `DosyaOku` + `Bol` fonksiyonlarını birleştiren küçük bir program yaz; en az bir hata yolunu test et.
- Bir API handler senaryosu düşün: kullanıcı bulunamadığında `(nil, err)` mi dönersin, `panic` mi? Neden?
- Commit mesajı: `ders 1.5.1: error arayuzu temel ornek`

---

## Sonraki Ders

→ [Ders 1.5.2 — Hata oluşturma: errors.New, fmt.Errorf](05-02-hata-olusturma-errors-new-fmt-errorf.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
