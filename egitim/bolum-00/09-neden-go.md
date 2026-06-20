# Ders 0.9 — Neden Go?

🟢 **Seviye:** Başlangıç  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 0.1–0.8

---

## 1. Bu Nedir?

**Go** (çoğu yerde **Golang** diye geçer), Google mühendislerinin 2009'da yayınladığı, basit sözdizimli ve hızlı çalışan bir **programlama dilidir**.

Günlük hayat analojisi:

> Bir restoran mutfağında **tek şef** hem hızlı servis yapmalı hem de tarifleri karmaşık olmamalı.  
> Go tam bunu hedefler: **C/C++ hızına yakın performans**, **Python kadar okunabilir** kod.

Go ile yazabileceğin şeyler:

| Tür | Örnek |
|-----|-------|
| Web API / sunucu | Fiber, net/http |
| CLI aracı | `go`, `docker` komut satırı araçları |
| Altyapı yazılımı | Docker, Kubernetes, Terraform |
| Mikroservis | Bankacılık, e-ticaret backend'leri |

```
Senin Go kodun  →  Derleyici  →  Tek .exe (veya binary)
                                      ↓
                              Sunucuda çalışır (runtime gerekmez)
```

---

## 2. Neden Lazım?

Bölüm 0'da HTTP, JSON ve REST öğrendin. Artık **hangi dille sunucu yazacağımızı** seçme zamanı.

Bu eğitimde Go seçiyoruz çünkü:

1. **Derlenen dil** — Ders 0.1'de öğrendiğin gibi; web sunucusu saniyede binlerce isteği karşılamalı
2. **Basit sözdizimi** — Az anahtar kelime, az sürpriz; yeni başlayan için ideal
3. **Gömülü eşzamanlılık** — `goroutine` ile aynı anda çok iş yapabilirsin
4. **Tek binary deploy** — Sunucuya sadece `.exe` atarsın; "Python kurulu mu?" derdi yok
5. **Endüstri standardı** — Cloud-native dünyanın omurgası Go ile yazıldı

Go'nun ünlü sloganı:

> *Don't communicate by sharing memory; share memory by communicating.*  
> *(Belleği paylaşarak iletişim kurma; iletişim kurarak belleği paylaş.)*

Bu, goroutine'lerin birbirine güvenli mesaj göndermesi demek — ileride concurrency derslerinde göreceğiz.

---

## 3. Nasıl Yapılır?

### Go vs diğer diller — hızlı karşılaştırma

| Özellik | Go | Python | Node.js (JavaScript) |
|---------|-----|--------|----------------------|
| Çalışma tipi | Derlenen | Yorumlanan | Yorumlanan (V8) |
| Çalışma hızı | Çok hızlı | Orta | Orta–iyi |
| Eşzamanlılık | Goroutine (dil içinde) | async/await | Event loop |
| Öğrenme eğrisi | Düşük | Düşük | Düşük |
| Deploy | Tek binary | Python runtime gerekir | Node.js gerekir |
| Tip sistemi | Statik, güçlü | Dinamik | Dinamik (TS ile statik) |
| Web framework | Fiber, Gin, Echo | Django, FastAPI | Express, Nest |

### Go'nun güçlü yanları (backend için)

**1. Hız**

Derlenen kod, yorumlanan dile göre CPU yoğun işlerde belirgin avantajlıdır. API sunucusu sürekli istek alır; milisaniye farkı ölçekte büyür.

**2. Goroutine**

```go
// İleride göreceğin basit örnek — şimdilik fikir vermesi yeterli
go fetchUser()   // Arka planda çalışır
go sendEmail()   // Paralel gider
```

Binlerce goroutine açmak, işletim sistemi thread'lerinden çok daha hafiftir.

**3. Standart kütüphane**

HTTP sunucusu, JSON, şifreleme, test araçları — çoğu şey kutudan çıkar gelir. "Her şey için npm/pip paketi ara" derdi azalır.

**4. Tek binary**

```powershell
go build -o api.exe ./cmd/api
# Sunucuya sadece api.exe kopyalarsın — Go kurulu olması şart değil
```

### Go ile yazılmış ünlü projeler

| Proje | Ne yapar? |
|-------|-----------|
| **Docker** | Konteyner teknolojisi |
| **Kubernetes** | Konteyner orkestrasyonu |
| **Terraform** | Altyapı otomasyonu (IaC) |
| **Caddy** | Otomatik HTTPS web sunucusu |
| **Prometheus** | Metrik ve izleme |
| **Hugo** | Statik site üretici |

Bu projeler "Go sadece küçük script dili" demeyi imkânsız kılar.

### Bu eğitimde yol haritası

```
Go 1.26.4 (dil + araçlar)
        ↓
Fiber v3 (HTTP framework)
        ↓
PostgreSQL + Redis (veri)
        ↓
TaskFlow API (capstone proje)
```

---

## 4. Dene

Kod yazmadan önce **bilinçli seçim** yap. Şu adımları uygula:

### Adım 1: Karşılaştırma tablosunu kopyala

`notlarim.txt` dosyası aç (Not Defteri yeterli). Yukarıdaki Go vs Python vs Node.js tablosunu kendi cümlelerinle özetle — her satır için bir cümle.

### Adım 2: 5 madde listele

Şu başlıkla yaz:

```
Bu eğitimde Go'yu seçiyorum çünkü:
1. ...
2. ...
3. ...
4. ...
5. ...
```

En az bir madde **deploy/binary**, bir madde **hız/eşzamanlılık** içermeli.

### Adım 3: Go kurulu mu kontrol et

PowerShell'de:

```powershell
go version
```

Çıktı yoksa sorun değil — Ders 0.13'te kuracağız. Varsa sürümü not al.

### Adım 4: Bir ünlü projeyi araştır

[go.dev/solutions](https://go.dev/solutions/) veya GitHub'da "written in Go" ara. Docker veya Caddy'nin neden Go ile yazıldığına dair 2 cümle yaz.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| "Go çok zor, C gibi" | Go bilerek basit tutuldu. Parantez cehennemi ve karmaşık kalıtım yok. |
| "Önce JavaScript öğreneyim, sonra Go" | Bu eğitim doğrudan Go ile gidiyor. İki dili aynı anda karıştırma. |
| "Go sadece Google içindir" | Açık kaynak; Docker, HashiCorp, Cloudflare hepsi kullanıyor. |
| "Python her işi görür, Go gereksiz" | Python harika; ama yüksek trafikli API'de Go'nun derleme + goroutine avantajı belirgin. |
| "Go = Fiber" | Fiber bir kütüphane; Go dili şart. Önce dili, sonra framework'ü öğreneceğiz. |
| "Backend için sadece Node yeter" | Node iyi; Go ise altyapı ve performans odaklı ekiplerde yaygın. İkisini bilmek artı; bu eğitim Go seçti. |

---

## 6. Mini Quiz

Kendin cevapla, sonra aşağıya bak.

**S1:** Go derlenen mi yorumlanan mı bir dil?

**S2:** Goroutine'i günlük hayat analojisiyle tek cümlede açıkla.

**S3:** Tek binary deploy ne demek? Neden avantajlı?

**S4:** Go ile yazılmış iki ünlü proje adı yaz.

**S5:** Bu eğitimde Go'dan sonra hangi web framework'ünü kullanacağız?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Derlenen (compiled).

**C2:** Örnek: Aynı anda birden fazla garsonun farklı masalara hizmet etmesi gibi hafif paralel iş birimleri.

**C3:** Program tek çalıştırılabilir dosya olarak paketlenir; hedef sunucuda Go/Python/Node kurulumu gerekmez.

**C4:** Örnek: Docker, Kubernetes, Terraform, Caddy, Prometheus (ikisi yeterli).

**C5:** Fiber v3.

</details>

---

## 7. Ödev

**Görev:** Aşağıdaki tabloyu doldur ve birine (veya kendine sesli) 2 dakikada anlat.

| Soru | Cevabım |
|------|---------|
| Go'yu kim, ne zaman çıkardı? | |
| Derlenen dil olması API için neden iyi? | |
| Goroutine ne işe yarar? | |
| Go vs Python — deploy farkı? | |
| Bu eğitimin sonunda ne yapabileceksin? | |

**Bonus:** GitHub'da `language:Go` ile arama yap; yıldız sayısı yüksek 3 repo bul ve ne işe yaradıklarını tek satırla yaz.

**Başarı kriteri:** "Neden Go değil de Python?" sorusuna 3 somut maddeyle cevap verebiliyorsan ödev tamam.

---

## Sonraki Ders

→ [Ders 0.10 — Neden Go 1.26.4?](10-neden-go-1-26.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
