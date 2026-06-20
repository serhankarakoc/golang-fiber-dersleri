# Ders 0.5 — HTTP Protokolü

🟢 **Seviye:** Başlangıç  
**Süre:** ~40 dakika  
**Ön koşul:** Ders 0.4

---

## 1. Bu Nedir?

**HTTP** (HyperText Transfer Protocol), istemci ile sunucunun konuştuğu **dil**dir.

Günlük hayat analojisi:

> Restoranda sipariş verirsin:  
> **"Bir çay getir"** = GET isteği (bir şey al)  
> **"Menüye yeni yemek ekle"** = POST isteği (yeni şey oluştur)  
> **"Çayı şekerli yap"** = PUT isteği (güncelle)  
> **"Çayı iptal et"** = DELETE isteği (sil)

Garson (sunucu) sana cevap verir: **"Tamam, işte çay"** (200 OK) veya **"Çay bitti"** (404 Not Found).

---

## 2. Neden Lazım?

Fiber bir **HTTP sunucusu** framework'üdür. Her route bir HTTP isteğine cevap verir:

```go
app.Get("/users", ...)   // GET isteği gelince çalışır
app.Post("/users", ...)  // POST isteği gelince çalışır
```

HTTP bilmezsen Fiber'ı anlayamazsın.

---

## 3. HTTP İsteğinin Parçaları

Bir HTTP isteği 3 ana bölümden oluşur:

```
┌─────────────────────────────────────┐
│  METHOD + PATH + HTTP VERSION       │  ← İstek satırı
├─────────────────────────────────────┤
│  Header: deger                      │  ← Başlıklar (metadata)
│  Header: deger                      │
├─────────────────────────────────────┤
│  Body (gövde) — opsiyonel         │  ← Veri (JSON, form vb.)
└─────────────────────────────────────┘
```

### Örnek: GET isteği

```http
GET /users HTTP/1.1
Host: api.example.com
Accept: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

GET'te genelde body yoktur.

### Örnek: POST isteği

```http
POST /users HTTP/1.1
Host: api.example.com
Content-Type: application/json

{"name": "Ali", "email": "ali@mail.com"}
```

POST'ta body vardır — yeni kullanıcı bilgisi JSON olarak gider.

---

## 4. HTTP Metodları (Method)

| Method | Ne yapar? | Örnek | Günlük analoji |
|--------|-----------|-------|----------------|
| **GET** | Veri oku | Kullanıcı listesini al | Menüye bak |
| **POST** | Yeni veri oluştur | Yeni kullanıcı ekle | Sipariş ver |
| **PUT** | Tamamen güncelle | Tüm profili değiştir | Masayı baştan kur |
| **PATCH** | Kısmen güncelle | Sadece email değiştir | Sadece çayı değiştir |
| **DELETE** | Sil | Kullanıcıyı kaldır | Siparişi iptal et |

> **Önemli:** GET isteği veriyi **değiştirmemeli**. Sadece okumalı. Bu bir kuraldır.

---

## 5. HTTP Status Code (Durum Kodu)

Sunucunun cevabının **sonucu**:

| Kod | Anlam | Ne zaman? |
|-----|-------|-----------|
| **200** | OK — başarılı | GET başarılı, veri geldi |
| **201** | Created — oluşturuldu | POST ile yeni kayıt |
| **204** | No Content — gövde yok | DELETE başarılı |
| **400** | Bad Request — hatalı istek | JSON bozuk, alan eksik |
| **401** | Unauthorized — giriş yok | Token yok veya geçersiz |
| **403** | Forbidden — yetki yok | Giriş var ama admin değilsin |
| **404** | Not Found — bulunamadı | `/users/999` yok |
| **409** | Conflict — çakışma | Aynı email zaten kayıtlı |
| **422** | Unprocessable Entity | Validasyon hatası |
| **500** | Internal Server Error | Sunucu patladı (kod hatası) |
| **503** | Service Unavailable | Sunucu bakımda |

### Gruplar (ezber ipucu)

```
2xx = Her şey yolunda ✅
4xx = Senin hatan (istemci) ⚠️
5xx = Sunucunun hatası 🔥
```

---

## 6. HTTP Header (Başlıklar)

Header = istek/yanıt hakkında **ek bilgi**.

| Header | Ne için? |
|--------|----------|
| `Content-Type` | Body'nin formatı (`application/json`) |
| `Authorization` | Kimlik doğrulama token'ı |
| `Accept` | İstemci hangi format istiyor |
| `User-Agent` | Hangi tarayıcı/uygulama |
| `X-Request-ID` | İstek takip numarası |

Fiber'da header okuma (ileride):

```go
c.Get("Authorization")
c.Get("Content-Type")
```

---

## 7. HTTP Yanıtının Parçaları

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 45

{"id": 1, "name": "Ali", "email": "ali@mail.com"}
```

```
Status satırı  →  HTTP/1.1 200 OK
Header'lar     →  Content-Type, Content-Length
Body           →  JSON veri
```

---

## 8. Dene

### Alıştırma 1: Gerçek HTTP isteği gör

PowerShell'de (internet gerekir):

```powershell
curl -i https://httpbin.org/get
```

Çıktıda şunları bul:
- `HTTP/1.1 200` (status)
- `Content-Type:` (header)
- JSON body

### Alıştırma 2: POST at

```powershell
curl -i -X POST https://httpbin.org/post `
  -H "Content-Type: application/json" `
  -d '{"name": "Serhan", "rol": "ogrenci"}'
```

`-X POST` = method  
`-H` = header ekle  
`-d` = body (data)

### Alıştırma 3: Status code'ları gör

```powershell
# 404 almak için
curl -i https://httpbin.org/status/404

# 500 almak için
curl -i https://httpbin.org/status/500
```

Her birinde status satırına bak.

### Alıştırma 4: Tablo oluştur

`notlarim.txt`'ye şunu ekle:

```
GET    = oku
POST   = oluştur
PUT    = tam güncelle
PATCH  = kısmi güncelle
DELETE = sil

200 = OK
201 = Created
400 = Bad Request
401 = Unauthorized
404 = Not Found
500 = Server Error
```

---

## 9. Sık Yapılan Hatalar

| Hata | Doğrusu |
|------|---------|
| GET ile veri silmek | DELETE kullan |
| POST ile liste çekmek | GET kullan |
| 404 ile 500'i karıştırmak | 404 = kayıt yok, 500 = kod patladı |
| Body'yi GET'te göndermek | GET'te body kullanma; parametreleri URL'de ver: `/users?page=1` |
| Status code'u body'de tekrarlamak | HTTP zaten status veriyor; body'de `"status": 200` gereksiz tekrar |

---

## 10. Mini Quiz

**S1:** HTTP nedir? Tek cümle.

**S2:** Yeni kullanıcı oluşturmak için hangi method?

**S3:** 401 ile 403 arasındaki fark?

**S4:** `Content-Type: application/json` ne anlama gelir?

**S5:** Sunucu kodunda panic oldu, kullanıcı hangi status görür?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İstemci ve sunucu arasında veri alışverişi için kullanılan protokol/dil.

**C2:** POST

**C3:** 401 = kimlik doğrulama yok/geçersiz; 403 = kimlik var ama yetki yok.

**C4:** Gönderilen (veya beklenen) body formatının JSON olduğunu söyler.

**C5:** 500 Internal Server Error (düzgün error handler yoksa).

</details>

---

## 11. Ödev

Aşağıdaki senaryolar için **method + path + status code** yaz:

1. Tüm görevleri listele → ?
2. Yeni görev oluştur → ?
3. 5 numaralı görevi sil → ?
4. Olmayan görevi getir → hangi status?
5. Giriş yapmadan admin paneline gir → hangi status?

<details>
<summary>Ödev cevap anahtarı</summary>

1. `GET /tasks` → 200  
2. `POST /tasks` → 201  
3. `DELETE /tasks/5` → 204 veya 200  
4. `GET /tasks/999` → 404  
5. `GET /admin` → 401 veya 403  

</details>

---

## Sonraki Ders

→ [Ders 0.6 — JSON Nedir?](06-json-nedir.md) *(yakında)*

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
