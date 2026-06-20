# Ders 0.8 — Client vs Server: Postman ve curl

🟢 **Seviye:** Başlangıç  
**Süre:** ~40 dakika  
**Ön koşul:** Ders 0.5–0.7

---

## 1. Bu Nedir?

**İstemci (client)** = HTTP isteği **gönderen** taraf.  
**Sunucu (server)** = isteği **alan** ve yanıt **dönen** taraf.

Günlük analoji:

> Sen (müşteri) restorana sipariş verirsin → **istemci**  
> Mutfak yemeği hazırlar → **sunucu**

Kendi API'ni yazmadan önce, **hazır sunuculara** istek atarak HTTP'yi pratikte öğrenirsin. Bunun için iki araç:

| Araç | Ne? | Kimler için? |
|------|-----|--------------|
| **curl** | Terminalden HTTP isteği | Geliştiriciler, CI/CD, script |
| **Postman** | Görsel HTTP istemcisi | Test, dokümantasyon, ekip paylaşımı |

---

## 2. Neden Lazım?

Fiber sunucunu yazdığında:

1. Tarayıcıda `localhost:3000` açarsın (basit GET)
2. POST/PUT/DELETE + JSON body için **Postman veya curl** şart
3. Hata ayıklarken "istek doğru gidiyor mu?" diye bu araçlarla test edersin

Sunucu olmadan da `httpbin.org` gibi test sunucularına istek atarak öğrenebilirsin.

---

## 3. curl — Terminalden HTTP

### Temel komutlar

```powershell
# GET — sadece body
curl https://httpbin.org/get

# GET — header'larla birlikte (-i)
curl -i https://httpbin.org/get

# Query parametre
curl "https://httpbin.org/get?sayfa=1&limit=10"

# POST + JSON body
curl -i -X POST https://httpbin.org/post `
  -H "Content-Type: application/json" `
  -d '{"ad":"Serhan","rol":"ogrenci"}'

# Özel header
curl -i https://httpbin.org/headers `
  -H "Authorization: Bearer test-token-123"

# 404 görmek için
curl -i https://httpbin.org/status/404
```

### Bayraklar

| Bayrak | Anlam |
|--------|-------|
| `-i` | Response header'larını da göster |
| `-X POST` | HTTP method (GET varsayılan) |
| `-H "Key: Value"` | Request header ekle |
| `-d '{...}'` | Request body (data) |
| `-v` | Verbose — tüm detay (debug) |

### Çıktıyı okuma

```
HTTP/1.1 200 OK          ← status satırı
Content-Type: ...        ← header
                         ← boş satır
{ "json": "body" }       ← body
```

---

## 4. Postman — Görsel İstemci

### Kurulum

1. [postman.com/downloads](https://www.postman.com/downloads/) → indir ve kur
2. Hesap aç (ücretsiz yeterli)

### İlk istek (GET)

1. **New** → **HTTP Request**
2. Method: **GET**
3. URL: `https://httpbin.org/get`
4. **Send**
5. Altta: Status `200 OK`, Body'de JSON

### POST isteği

1. Method: **POST**
2. URL: `https://httpbin.org/post`
3. **Body** sekmesi → **raw** → sağdan **JSON** seç
4. Yaz:

```json
{
  "mesaj": "Merhaba REST",
  "ders": 0.8
}
```

5. **Send** → Response'ta gönderdiğin `json` alanını gör

### Collection (koleksiyon) oluştur

1. **Collections** → **Create Collection** → ad: `Go-Fiber-Egitim`
2. İstekleri kaydet: Sağ üst **Save** → collection'a ekle
3. Eğitim boyunca tüm test isteklerini burada topla

---

## 5. İstemci vs Sunucu — Özet

```
[Postman/curl]  ----HTTP istek---->  [httpbin.org / senin API]
[Postman/curl]  <---HTTP yanıt-----  [sunucu]
     ↑ CLIENT                              ↑ SERVER
```

Kendi Fiber API'ni yazınca:

```
[Postman]  ---->  [localhost:3000/tasks]  (senin Go programın)
```

---

## 6. Dene

### Alıştırma 1: curl dörtlüsü

Sırayla çalıştır, her birinde **status code** not al:

```powershell
curl -i https://httpbin.org/get
curl -i -X POST https://httpbin.org/post -H "Content-Type: application/json" -d "{\"test\":true}"
curl -i https://httpbin.org/status/404
curl -i https://httpbin.org/status/500
```

### Alıştırma 2: Postman collection

1. `Go-Fiber-Egitim` collection oluştur
2. 4 istek kaydet: GET, POST, 404, 500
3. Her birine kısa açıklama (Description) yaz

### Alıştırma 3: REST + JSON birleştir

POST isteği at — body:

```json
{
  "title": "Postman ogrenildi",
  "status": "done"
}
```

Response'taki `json` alanının senin gönderdiğinle aynı olduğunu doğrula.

---

## 7. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| POST'ta `Content-Type` unutmak | `application/json` header ekle |
| PowerShell'de JSON tırnak kaçışı | `-d '{"a":1}'` veya backtick ile escape |
| Body'de **Text** yerine **JSON** seçmemek (Postman) | Body → raw → JSON |
| Sadece body'ye bakıp status'u görmemek | Her zaman status code kontrol et |
| HTTPS sertifika hatasında panik | Test sunucularında nadir; `curl -k` sadece dev'de |

---

## 8. Mini Quiz

**S1:** curl ve Postman'in ortak görevi nedir?

**S2:** `-i` bayrağı ne yapar?

**S3:** POST ile JSON gönderirken hangi header zorunlu?

**S4:** `httpbin.org` ne işe yarar?

**S5:** İstemci mi sunucu musun: Postman'de Send'e bastığında?

<details>
<summary>Cevap anahtarı</summary>

**C1:** HTTP isteği göndermek (istemci olmak)

**C2:** Response header'larını da gösterir

**C3:** `Content-Type: application/json`

**C4:** HTTP test/debug sunucusu; isteklerini ayna gibi geri yansıtır

**C5:** İstemci (client)

</details>

---

## 9. Ödev

1. Postman collection `Go-Fiber-Egitim` içine **5 istek** ekle
2. `notlarim/postman-notlari.md` dosyasına her istek için: URL, method, status, ne öğrendin — 1 cümle
3. curl ile aynı 5 isteği terminalden tekrarla

**Bonus:** Collection'ı Export et (JSON) — ileride paylaşabilirsin.

---

## Sonraki Ders

→ [Ders 0.9 — Neden Go?](09-neden-go.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
