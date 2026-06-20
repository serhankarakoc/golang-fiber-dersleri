# Ders 1.8.12 — runtime/trace — execution tracer

🔴 **Seviye:** İleri  
**Süre:** ~50 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

**execution tracer** (`runtime/trace`), programın zaman çizelgesini kaydeder: goroutine'ler ne zaman çalıştı, ne zaman bekledi, GC ne zaman devreye girdi, network/blocking olayları.

```
pprof     →  "Ne kadar CPU harcandı?" (toplamsal)
trace     →  "Ne zaman, ne oldu?" (zaman çizelgesi)
```

Trace dosyası `go tool trace` ile tarayıcıda analiz edilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Latency spike'ları pprof ile görünmeyebilir — kısa ama sık GC pause veya scheduler gecikmesi olabilir. Trace şunları gösterir:

- Goroutine scheduling gecikmeleri
- Network I/O bekleme süreleri
- GC stop-the-world anları (timeline üzerinde)
- Mutex/blocking süreleri

Fiber API'de P99 gecikme yüksek ama CPU profili düşükse → trace ile I/O veya scheduling bak.

| Araç | Soru |
|------|------|
| pprof CPU | Hangi fonksiyon pahalı? |
| pprof heap | Kim allocation yapıyor? |
| trace | Neden 200 ms bekledi? |

---

## 3. Nasıl Yapılır?

### HTTP endpoint ile trace

```go
package main

import (
    "net/http"
    _ "net/http/pprof"
    "runtime/trace"
    "sync"
)

var traceMu sync.Mutex

func traceHandler(w http.ResponseWriter, r *http.Request) {
    traceMu.Lock()
    defer traceMu.Unlock()

    w.Header().Set("Content-Type", "application/octet-stream")
    if err := trace.Start(w); err != nil {
        http.Error(w, err.Error(), 500)
        return
    }
    defer trace.Stop()
    // trace süresi istek boyunca — client bağlantıyı kesene kadar
    select {}
}
```

Pratikte `net/http/pprof` zaten `/debug/pprof/trace?seconds=5` sunar:

```powershell
wget http://localhost:6060/debug/pprof/trace?seconds=5 -O trace.out
go tool trace trace.out
```

### Kod içinden trace

```go
func runWithTrace(path string) error {
    f, err := os.Create(path)
    if err != nil {
        return err
    }
    defer f.Close()

    if err := trace.Start(f); err != nil {
        return err
    }
    defer trace.Stop()

    // uygulama işi
    return simulateLoad()
}
```

### Trace analizi

```powershell
go tool trace trace.out
```

Açılan UI sekmeleri:

- **Goroutine analysis** — execution/blocking süreleri
- **Network blocking profile** — I/O bekleme
- **Sync blocking profile** — mutex/channel
- **Scheduler latency** — runnable goroutine bekleme

### Fiber + trace workflow

```powershell
# 1. Uygulama + pprof :6060
# 2. Yük
hey -n 3000 -c 30 http://localhost:3000/api/report
# 3. Trace (5 sn)
curl -o trace.out "http://localhost:6060/debug/pprof/trace?seconds=5"
go tool trace trace.out
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. Fiber API + pprof kur; 5 saniyelik trace al.
2. `go tool trace` ile goroutine timeline incele.
3. GC pause'ları timeline'da bul (genelde kısa dikey çizgiler).
4. Yavaş endpoint ekle (200 ms sleep); trace'te blocking süresini gör.
5. pprof CPU profili ile trace'i yan yana karşılaştır — farkı not al.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Çok uzun trace (dakikalar) | 5–15 sn yeterli; dosya şişer |
| Trace overhead'ini unutmak | Incident/debug için; sürekli açık bırakma |
| pprof ile aynı sanmak | Farklı sorular; birlikte kullan |
| Boş trace (yük yok) | Trace sırasında yük üret |
| Eski `go tool trace` sürümü | Go 1.26 toolchain kullan |

---

## 6. Mini Quiz

**S1:** Trace ile pprof arasındaki temel fark nedir?

**S2:** `/debug/pprof/trace?seconds=5` ne üretir?

**S3:** Scheduler latency trace'te ne gösterir?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** pprof toplamsal maliyet; trace olayların zaman çizelgesi (ne zaman ne oldu).

**C2:** 5 saniyelik execution trace dosyası.

**C3:** Runnable goroutine'lerin CPU almak için ne kadar beklediğini.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

**Görev:** Fiber API'de kasıtlı 100 ms DB sleep simülasyonu.

- 5 sn trace al
- Goroutine analysis'te en uzun blocking süresini bul
- pprof CPU'da görünmeyen gecikmenin trace'te neden göründüğünü açıkla (5 madde)

**Başarı kriteri:** Trace UI'da GC, blocking ve goroutine olaylarını ayırt edebiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.9.1 — crypto/rand — güvenli rastgelelik](09-01-crypto-rand-guvenli-rastgelelik.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
