# Ders 0.7 — REST API Kavramı

🟢 **Seviye:** Başlangıç  
**Süre:** ~35 dakika  
**Ön koşul:** Ders 0.5 (HTTP), 0.6 (JSON)

---

## 1. Bu Nedir?

**REST API**, internet üzerinden veri alışverişi için yaygın bir **tasarım tarzı**dır (mimari değil, kural seti).

Günlük hayat analojisi:

> Banka şubesinde her işlem **belirli bir pencereden** yapılır:  
> - Hesap sorgula → 3 numara  
> - Para yatır → 5 numara  
> REST'te bu pencereler **endpoint** (yol) olarak adlandırılır: `/users`, `/tasks`

**CRUD** = Create, Read, Update, Delete (Oluştur, Oku, Güncelle, Sil)

---

## 2. Neden Lazım?

Fiber ile yazacağın sunucu bir **REST API** olacak. Kuralları bilmezsen:

- `GET /deleteUser/5` gibi kötü tasarım yaparsın
- Frontend geliştiricisi API'ni anlayamaz
- Aynı iş için farklı URL'ler kullanırsın → kaos

REST tutarlılık sağlar. Dünya standartına yakın API = herkes kolay kullanır.

---

## 3. REST'in 5 Temel İlkesi (Basit)

| İlke | Ne demek? | Örnek |
|------|-----------|-------|
| **Kaynak (Resource)** | Her şey bir isimle temsil edilir | `users`, `tasks`, `orders` |
| **Endpoint (Yol)** | Kaynağa erişim adresi | `/users`, `/users/42` |
| **HTTP Method** | Ne yapacağını method söyler | GET=oku, POST=oluştur |
| **Durumsuz (Stateless)** | Sunucu oturum hafızası tutmaz | Kimlik JWT/header ile taşınır |
| **Temsil (JSON)** | Veri JSON ile gider gelir | `{"id":1,"name":"Ali"}` |

---

## 4. CRUD → HTTP Eşlemesi

| İşlem | HTTP Method | Endpoint örneği | Başarılı status |
|-------|-------------|-----------------|-----------------|
| Listele | `GET` | `/users` | 200 |
| Tek kayıt | `GET` | `/users/5` | 200 |
| Oluştur | `POST` | `/users` | 201 |
| Tam güncelle | `PUT` | `/users/5` | 200 |
| Kısmi güncelle | `PATCH` | `/users/5` | 200 |
| Sil | `DELETE` | `/users/5` | 204 |

### İyi vs kötü tasarım

```
✅ GET    /users          → kullanıcıları listele
✅ GET    /users/5        → 5 numaralı kullanıcı
✅ POST   /users          → yeni kullanıcı (body'de JSON)
✅ DELETE /users/5        → 5'i sil

❌ GET    /getAllUsers
❌ GET    /users/delete/5
❌ POST   /createNewUser
```

**Kural:** URL'de **fiil (get, create, delete) kullanma**. İsim (users, tasks) kullan; fiili HTTP method belirlesin.

---

## 5. Gerçek API Örneği: TaskFlow

```
GET    /api/v1/tasks              → görev listesi
GET    /api/v1/tasks/12           → tek görev
POST   /api/v1/tasks              → yeni görev
PATCH  /api/v1/tasks/12           → durum güncelle (todo→doing)
DELETE /api/v1/tasks/12           → görev sil
GET    /api/v1/tasks?status=todo  → filtreleme (query param)
```

### POST örneği (istemci gönderir)

```json
{
  "title": "Fiber middleware ogren",
  "status": "todo"
}
```

### Yanıt (sunucu döner)

```json
{
  "success": true,
  "data": {
    "id": 12,
    "title": "Fiber middleware ogren",
    "status": "todo",
    "created_at": "2026-06-20T12:00:00Z"
  }
}
```

---

## 6. Dene

### Alıştırma 1: Endpoint tablosu

Kağıda veya `notlarim.txt`'ye doldur:

| Endpoint | Method | Ne yapar? | Status |
|----------|--------|-----------|--------|
| /tasks | GET | | |
| /tasks | POST | | |
| /tasks/1 | GET | | |
| /tasks/1 | DELETE | | |
| /tasks/999 | GET (yok) | | |

<details>
<summary>Cevap</summary>

GET 200 · POST 201 · GET 200 · DELETE 204 · GET 404

</details>

### Alıştırma 2: httpbin ile REST simülasyonu

```powershell
# READ (GET)
curl -i https://httpbin.org/get

# CREATE (POST)
curl -i -X POST https://httpbin.org/post -H "Content-Type: application/json" -d "{\"title\":\"test\"}"

# DELETE simülasyonu (httpbin status)
curl -i -X DELETE https://httpbin.org/delete
```

---

## 7. Sık Yapılan Hatalar

| Hata | Doğrusu |
|------|---------|
| GET ile veri silmek | DELETE kullan |
| POST ile liste çekmek | GET kullan |
| Her endpoint farklı JSON yapısı | Tutarlı envelope: `{success, data, error}` |
| `/api/getUserById?id=5` | `/api/users/5` |
| Status'u sadece body'de yazmak | HTTP status code kullan (404, 201...) |

---

## 8. Mini Quiz

**S1:** CRUD'un açılımı?

**S2:** Yeni kayıt oluşturmak hangi method?

**S3:** Stateless ne demek?

**S4:** `/users/10` ve `GET` birlikte ne yapar?

**S5:** Neden URL'de `createUser` yazmıyoruz?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Create, Read, Update, Delete

**C2:** POST

**C3:** Sunucu istekler arası oturum durumu saklamaz; her istek bağımsızdır

**C4:** 10 numaralı kullanıcıyı okur (varsa 200 + JSON)

**C5:** REST'te eylem HTTP method ile belirtilir; URL sadece kaynak adı taşır

</details>

---

## 9. Ödev

**Mini REST API tasarımı** — Kitap kütüphanesi:

Tasarla (kod yazma, sadece tablo + örnek JSON):

| # | Endpoint | Method | Açıklama |
|---|----------|--------|----------|
| 1 | /books | GET | |
| 2 | /books | POST | |
| 3 | /books/:id | GET | |
| 4 | /books/:id | DELETE | |

Her biri için örnek JSON (POST body veya GET yanıtı) yaz. `alistirmalar/ders-0-7/rest-tasarim.md` olarak kaydet.

---

## Sonraki Ders

→ [Ders 0.8 — Postman ve curl](08-postman-curl.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
