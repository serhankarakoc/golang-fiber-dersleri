# Ders 1.8.11 — pprof web UI — varsayılan flame graph (Go 1.26)

🔴 **Seviye:** İleri  
**Süre:** ~40 dakika  
**Modül:** Modül 1.8 — Go 1.26 Runtime ve Performans

---

## 1. Bu Nedir?

Go 1.26 ile `go tool pprof` web arayüzü **varsayılan olarak flame graph** (alev grafiği) gösterir. Önceki sürümlerde call graph veya text view açılırdı.

```
Flame graph  →  Geniş blok = daha çok CPU/bellek
               ↓ dikey stack derinliği = çağrı zinciri
```

Web UI: tarayıcıda interaktif profil inceleme — zoom, filtre, kaynak kod satırına inme.

```powershell
go tool pprof -http=:8080 cpu.prof
```

Tarayıcıda `http://localhost:8080` açılır; flame graph ana görünüm olur.
Günlük hayat analojisi:

> Havaalanı **güvenlik kontrolü** gibidir: her yolcu (istek) X-ray'den (logger) geçer, bilet kontrol edilir (auth), tehlikeli eşya alınır (CORS/CSRF). Kontrol sırası yanlışsa ya herkes içeri girer ya da kimse geçemez.


---

## 2. Neden Lazım?

Metin tabanlı `top10` hızlı özet verir; flame graph **bütün call stack'i** bir bakışta gösterir:

- Hangi kod yolu toplam maliyetin %60'ını oluşturuyor?
- İki farklı handler aynı alt fonksiyonda mu birleşiyor?
- Optimize ettiğin fonksiyon gerçekten darboğaz mıydı?

Go 1.26'da varsayılan olması = daha az bayrak, daha hızlı analiz.

---

## 3. Nasıl Yapılır?

### Canlı profil — web UI

```powershell
# CPU profili — 30 sn sample, web UI
go tool pprof -http=:8080 http://localhost:6060/debug/pprof/profile?seconds=30
```

### Dosyadan profil

```powershell
go test -cpuprofile=cpu.out -bench=BenchmarkHandler .
go tool pprof -http=:8080 cpu.out
```

### Web UI gezintisi

| Sekme / Görünüm | Kullanım |
|-----------------|----------|
| Flame Graph | Hot path görsel analiz |
| Top | En pahalı fonksiyonlar listesi |
| Source | Satır bazlı maliyet |
| Peek | Caller/callee ağacı |

### İki profili karşılaştırma

```powershell
go tool pprof -http=:8080 -base=before.prof after.prof
```

Optimizasyon öncesi/sonrası farkı kırmızı/yeşil tonlarla görünür.

### Fiber yük testi + profil workflow

```powershell
# Terminal 1 — uygulama
go run ./cmd/api

# Terminal 2 — yük
hey -n 10000 -c 100 http://localhost:3000/api/items

# Terminal 3 — profil (yük sırasında)
go tool pprof -http=:8080 http://localhost:6060/debug/pprof/profile?seconds=20
```

Flame graph'ta en geniş banda tıkla → kaynak fonksiyona zoom.
### Üretim ipuçları

- Sıra: `RequestID` → `Logger` → `Recover` → `CORS` → `Auth` → handler.
- `/health` ve `/metrics` için auth/rate-limit muafiyeti düşün.
- Middleware'de ağır iş yapma; async kuyruğa at.


---

## 4. Dene

1. Benchmark veya canlı API ile `cpu.prof` oluştur.
2. `go tool pprof -http=:8080 cpu.prof` aç; flame graph varsayılan mı kontrol et.
3. En geniş 3 bloğu not al; `list` ile kaynak satırlarına in.
4. Küçük optimizasyon yap; yeni profil al.
5. `-base` ile karşılaştırmalı flame graph oluştur.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Middleware'de `c.Body()` tüketip handler'a bırakmamak | Body bir kez okunur; kopyala veya Bind kullan |
| Auth'u Logger'dan önce koymak | Önce RequestID+Logger; auth korunan route grubunda |
| Boş profil (hiç sample yok) | Yük altında profil al; `seconds=30` yeterli süre |
| Flame graph okuyamamak | Genişlik = maliyet; alta in = daha derin stack |
| Web UI port çakışması | `-http=:8081` farklı port |
| Sadece görsele bakıp kod okumamak | Source view ile satır maliyetini doğrula |
| Graphviz olmadan `-web` beklemek | Go 1.26 web UI dahili; `-http` tercih et |

---

## 6. Mini Quiz

**S1:** Go 1.26 pprof web UI'da varsayılan görünüm nedir?

**S2:** Flame graph'ta geniş blok ne anlama gelir?

**S3:** `-base` bayrağı ne işe yarar?

**S4:** Logger middleware neden en üstte olmalı?

**S5:** `Next()` çağrılmazsa ne olur?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Flame graph (alev grafiği).

**C2:** O call stack segmentinin toplam profildeki payının büyük olduğu — hot path.

**C3:** İki profili karşılaştırır; optimizasyon öncesi/sonrası fark analizi.

**C4:** Tüm isteklerin izini tutar; altta kalırsa erken kesilen istekler loglanmaz.
**C5:** Handler zinciri kesilir; istek yanıtsız kalabilir.

</details>

---

## 7. Ödev

**Görev:** Modül 1.8.10'daki darboğazlı API'yi kullan.

- Optimizasyon öncesi CPU profili + flame graph ekran görüntüsü veya top 5 not
- Optimizasyon sonrası profil
- `-base` karşılaştırması; hangi bandın daraldığını 3 cümleyle açıkla

**Başarı kriteri:** Flame graph okuyup hot path'i kod satırına kadar izleyebiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 1.8.12 — runtime/trace — execution tracer](08-12-runtime-trace-execution-tracer.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
