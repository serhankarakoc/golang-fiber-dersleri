# Ders 9.9 — Chaos Engineering Temelleri

🏆 **Seviye:** Uzman  
**Süre:** ~45 dakika  
**Ön koşul:** Ders 8.20

---

## 1. Bu Nedir?

**Chaos engineering**, sisteme kontrollü arıza enjekte ederek dayanıklılığı test eder.

> "Production'da ne kırılacağını staging'de değil, kontrollü şekilde production'da öğren."

Araçlar: **Litmus**, **Chaos Mesh** (K8s), **Toxiproxy** (network), manuel `docker kill`.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- TaskFlow Redis ölünce ne olur?
- PostgreSQL yavaşlayınca timeout?
- Gerçek outage'tan önce zayıf noktayı bul
- SRE kültürü: blameless postmortem

---

## 3. Nasıl Yapılır?

### Başlangıç hipotezleri

| Hipotez | Enjeksiyon | Beklenen |
|---------|------------|----------|
| Redis ölü | `docker stop redis` | API çalışır, cache miss |
| PostgreSQL yavaş | Toxiproxy latency 5s | Timeout + 503 |
| API pod kill | `kubectl delete pod` | K8s yeniden başlatır, kesinti < 5s |
| NATS kesinti | Broker stop | Event kaybı veya retry |

### Toxiproxy örneği

```powershell
docker run -d --name toxiproxy -p 8474:8474 -p 5433:5433 ghcr.io/shopify/toxiproxy
```

DATABASE_URL'i `localhost:5433` (proxy) üzerinden yönlendir; latency ekle.

### Graceful degradation testi

```go
func (s *WorkspaceService) ListForUser(ctx context.Context, userID uuid.UUID) ([]domain.Workspace, error) {
    var cached []domain.Workspace
    if err := s.cache.GetJSON(ctx, key, &cached); err != nil {
        // Redis down — cache miss, DB'ye devam
        log.Printf("cache unavailable: %v", err)
    } else {
        return cached, nil
    }
    return s.repo.ListByMember(ctx, userID)
}
```

### Chaos experiment şablonu

```markdown
## Deney: Redis outage
- Süre: 10 dakika
- Kapsam: staging
- Enjeksiyon: docker stop taskflow-redis
- Metrik: error rate, p95, cache hit ratio
- Abort: error rate > %5
- Sonuç: [ ] Hipotez doğrulandı / reddedildi
```

### Game day

Takım ayda bir "game day": senaryo kartları, roller (commander, communicator), postmortem.
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-9 -Force
cd alistirmalar/ders-9-9
go mod init ders-9-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Chaos Engineering Temelleri** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Production'da ilk deney | Staging'de başla |
| Abort koşulsuz | Metrik threshold + otomatik dur |
| Tek deney yeterli sanmak | Sürekli chaos programı |
| Blast radius büyük | Küçük kapsam, tek servis |
| Postmortem yapmamak | Her deney → aksiyon maddesi |

---

## 6. Mini Quiz

**S1:** Chaos engineering amacı?

**S2:** Graceful degradation örneği TaskFlow'da?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Zayıf noktaları kontrollü keşfet; güven artır.

**C2:** Redis ölü → cache miss → DB'den oku (yavaş ama çalışır).

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

3 chaos deneyi staging'de + sonuç raporu + 1 kod iyileştirmesi.

---

## Sonraki Ders

→ [Ders 9.10 — gRPC + Fiber birlikte kullanım](09-10-grpc-fiber-birlikte-kullanim.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
