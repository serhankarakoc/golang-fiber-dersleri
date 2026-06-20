# Ders 1.6.13 — Go 1.26: goroutine leak profili (GOEXPERIMENT=goroutineleakprofile)

🔴 **Seviye:** İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.6 — Eşzamanlılık

---

## 1. Bu Nedir?

Go 1.26, goroutine leak'lerini tespit etmeyi kolaylaştıran deneysel bir **profil özelliği** sunar:

```powershell
$env:GOEXPERIMENT="goroutineleakprofile"
go run .
```

veya

```bash
GOEXPERIMENT=goroutineleakprofile go run .
```

Bu mod açıkken runtime, uzun süre blokta kalan veya beklenmedik şekilde biriken goroutine'ler hakkında **leak profili** toplar. `runtime/pprof` veya `net/http/pprof` üzerinden analiz edilir.

Önceki derste manuel `NumGoroutine()` ve pprof goroutine dump kullanıyordun. Go 1.26 profili leak şüphesini **daha hedefli** işaret eder — hangi call stack'te goroutine'lerin takıldığını görürsün.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Manuel leak avcılığı zaman alır:

- Production'da leak gece yavaş birikir
- Standart goroutine profili binlerce satır stack trace verir
- Hangi kod yolunun leak ettiği net değildir

Leak profili, **bloklanma noktalarını** ve olası leak kaynaklarını öne çıkararak MTTR'yi düşürür. Modül 1.6'nın kapanış dersi — öğrendiğin tüm primitiflerin (channel, context, WaitGroup) doğru kullanımını doğrulama aracıdır.

---

## 3. Nasıl Yapılır?

### Ortam değişkeni ile etkinleştirme

```powershell
# Windows PowerShell
$env:GOEXPERIMENT="goroutineleakprofile"
go run main.go
```

```bash
# Linux/macOS
GOEXPERIMENT=goroutineleakprofile go run main.go
```

Birden fazla experiment birleştirilebilir (virgülle):

```bash
GOEXPERIMENT=goroutineleakprofile,otherexp go build
```

### pprof endpoint ile inceleme

```go
package main

import (
    "log"
    "net/http"
    _ "net/http/pprof"
    "time"
)

func leak() {
    ch := make(chan struct{})
    go func() {
        <-ch // sonsuza kadar blok — bilincli leak
    }()
}

func main() {
    go func() {
        log.Println(http.ListenAndServe("localhost:6060", nil))
    }()

    leak()
    time.Sleep(5 * time.Second)

    log.Println("pprof: http://localhost:6060/debug/pprof/goroutine")
    log.Println("leak profili icin GOEXPERIMENT=goroutineleakprofile ile calistir")
    select {} // process acik kalsin
}
```

Profil alma (ayrı terminal):

```powershell
go tool pprof http://localhost:6060/debug/pprof/goroutine
```

pprof içinde:

```
(pprof) top
(pprof) list leak
(pprof) web   # graphviz gerekir
```

### Leak profili + context düzeltmesi karşılaştırması

```go
func guvenli(ctx context.Context) {
    ch := make(chan int)
    go func() {
        select {
        case ch <- 1:
        case <-ctx.Done():
            return
        }
    }()
    select {
    case <-ch:
    case <-ctx.Done():
    }
}
```

Experiment açıkken leak'li ve güvenli versiyonu çalıştır; profil farkını gözlemle.

### Diğer teşhis araçları (tamamlayıcı)

| Araç | Kullanım |
|------|----------|
| `runtime.NumGoroutine()` | Hızlı sayım |
| `go test -run=Leak` + sleep | Test ortamında leak |
| `go tool trace` | Bloklanma timeline |
| **GOEXPERIMENT=goroutineleakprofile** | Go 1.26 leak odaklı profil |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Go 1.26+ kurulu olduğunu doğrula: `go version`
2. `alistirmalar/ders-1-6-13/main.go` — bilinçli leak örneği (Ders 1.6.12'den).
3. Normal modda çalıştır; goroutine profili al.
4. `GOEXPERIMENT=goroutineleakprofile` ile tekrar çalıştır; profili karşılaştır.
5. Context ile düzelt; profilin temizlendiğini doğrula.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Experiment'i production'da kalıcı açmak | Deneysel — dev/staging'de kullan |
| Go 1.25 ve altında denemek | 1.26+ gerekir |
| Profil almadan process'i hemen kapatmak | Sleep veya `select{}` ile bekle |
| Sadece profile bakıp kök nedeni düzeltmemek | Stack'teki channel/context hatasını gider |
| pprof portunu production'da açık bırakmak | Güvenlik — internal network veya kapalı |

---

## 6. Mini Quiz

**S1:** `GOEXPERIMENT=goroutineleakprofile` ne zaman kullanılır?  
**S2:** Bu özellik hangi Go sürümünde geldi?  
**S3:** Leak profili hangi dersteki konularla birlikte anlamlıdır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Goroutine leak şüphesi olduğunda; blokta kalan goroutine'leri analiz etmek için.  
**C2:** Go 1.26 (deneysel experiment).  
**C3:** Channel close/select, context iptal, WaitGroup, worker pool — hepsi leak önlemenin parçası.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- Leak eden ve düzeltilmiş iki versiyonlu mini proje.
- Her iki versiyon için `GOEXPERIMENT=goroutineleakprofile` ile pprof ekran görüntüsü veya `top` çıktısı kaydet.
- README'de experiment kurulumu (Windows + Linux) ve yorumunu yaz.
- Modül 1.6 özeti: 5 maddelik "concurrency checklist" ekle.
- Commit: `ders 1.6.13: goroutine-leak-profile`

---

## Sonraki Ders

→ [Ders 1.7.1 — strings — Split, Join, Contains, Replace, Builder](07-01-strings-split-join-contains-replace-builder.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
