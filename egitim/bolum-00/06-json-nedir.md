# Ders 0.6 — JSON Nedir?

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 0.5 (HTTP)

---

## 1. Bu Nedir?

**JSON** (JavaScript Object Notation), verileri **metin** olarak yazmanın evrensel yoludur. İnsan okuyabilir, bilgisayar parse edebilir.

Günlük hayat analojisi:

> JSON = **standart doldurulmuş form**.  
> Her satırda alan adı ve değeri yazar: `"ad": "Serhan"`.

```json
{
  "ad": "Serhan",
  "yas": 30,
  "aktif": true,
  "roller": ["admin", "yazar"]
}
```

### Temel yapı taşları

| Sembol | Adı | Örnek |
|--------|-----|-------|
| `{}` | Nesne (object) | `{"id": 1}` |
| `[]` | Dizi (array) | `[1, 2, 3]` |
| `"..."` | String (metin) | `"merhaba"` |
| `true/false` | Boolean | `true` |
| `null` | Boş / yok | `null` |
| Sayı | Number | `42`, `3.14` |

---

## 2. Neden Lazım?

HTTP dersinde öğrendin: istemci ve sunucu konuşur. **Ne konuşurlar?** Çoğu modern API'de cevap: **JSON**.

```
İstemci  →  POST /users  +  JSON body
Sunucu   →  201 Created  +  JSON body
```

Fiber'da ileride:
- `c.JSON(...)` → JSON yanıt dönersin
- `c.Bind()` → gelen JSON'u Go struct'ına okursun

JSON bilmezsen API yazamaz, Postman'de body okuyamazsın.

---

## 3. JSON Kuralları (Ezberle)

1. **Anahtarlar çift tırnakta** → `"name"` ✅ · `name` ❌
2. **String değerler çift tırnakta** → `"Ali"` ✅ · `'Ali'` ❌
3. **Sayılar tırnaksız** → `30` ✅ · `"30"` (string olur, farklı tip)
4. **Son elemandan sonra virgül YOK** (trailing comma yasak)
5. **Yorum satırı YOK** (`//` veya `/* */` kullanamazsın)
6. **UTF-8** karakter desteklenir → `"şehir": "İstanbul"` ✅

### Geçerli vs geçersiz

```json
// ❌ GEÇERSİZ — yorum satırı JSON'da yok
{
  ad: "X",           // ❌ anahtar tırnaksız
  'soyad': 'Y',      // ❌ tek tırnak
  "yas": 25,         // ✅
}
```

```json
{
  "ad": "Serhan",
  "yas": 30
}
```

---

## 4. API'de Sık Görülen JSON Kalıpları

### Tek kayıt (object)

```json
{
  "id": 1,
  "email": "serhan@mail.com",
  "created_at": "2026-06-20T10:00:00Z"
}
```

### Liste (array of objects)

```json
[
  {"id": 1, "title": "Fiber öğren"},
  {"id": 2, "title": "Go test yaz"}
]
```

### Hata yanıtı (envelope)

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Email zorunludur"
  }
}
```

### İç içe nesne

```json
{
  "user": {
    "id": 5,
    "profile": {
      "avatar": "https://cdn.example.com/a.jpg"
    }
  }
}
```

---

## 5. Dene

### Alıştırma 1: Dosyaya yaz ve oku

PowerShell (`golang fiber` klasöründe):

```powershell
@'
{
  "proje": "golang-fiber-egitim",
  "ders": 0.6,
  "tamamlandi": false
}
'@ | Out-File -Encoding utf8 ornek.json

Get-Content ornek.json
```

### Alıştırma 2: Postman'de JSON body

1. Postman aç → POST → `https://httpbin.org/post`
2. Body → **raw** → **JSON**
3. Yapıştır:

```json
{
  "gorev": "JSON ogren",
  "oncelik": 1
}
```

4. **Send** → Response'ta gönderdiğin JSON'u `json` alanında görürsün.

### Alıştırma 3: 3 örnek tasarla

`notlarim.txt`'ye yaz:

1. **Kullanıcı** JSON'u (id, ad, email)
2. **Görev listesi** JSON'u (dizi)
3. **Hata** JSON'u (success: false, message)

---

## 6. Sık Yapılan Hatalar

| Hata | Neden yanlış? | Doğrusu |
|------|---------------|---------|
| `{ad: "x"}` | Anahtar tırnaksız | `{"ad": "x"}` |
| `{'a': 1}` | Tek tırnak | Çift tırnak |
| `{"a": 1,}` | Trailing comma | Virgülü kaldır |
| JSON'a `// yorum` | JSON yorum desteklemez | Ayrı dokümana yaz |
| Tarihi sayı sanmak | `"2026-06-20"` string'dir | ISO string veya epoch bilinçli kullan |

---

## 7. Mini Quiz

**S1:** JSON'da dizi hangi sembolle başlar?

**S2:** `null` ne anlama gelir?

**S3:** `{"yas": "30"}` ile `{"yas": 30}` arasındaki fark nedir?

**S4:** API'ler neden XML yerine çoğunlukla JSON kullanır?

**S5:** Trailing comma neden hata verir?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `[`

**C2:** Değer yok / bilinçli olarak boş.

**C3:** İlkinde `yas` string, ikincisinde number (sayı) tipindedir.

**C4:** Daha hafif, okunması kolay, JavaScript ve çoğu dilde native destek.

**C5:** JSON standardı buna izin vermez; parser hata döner.

</details>

---

## 8. Ödev

TaskFlow görev API'si için şu alanları içeren **geçerli** bir JSON yaz:

- `id` (number)
- `title` (string)
- `status` (`todo` | `doing` | `done`)
- `created_at` (ISO tarih string)
- `tags` (string dizisi)
- `assignee` (iç içe: `id`, `name` veya `null`)

Dosyayı `alistirmalar/ders-0-6/gorev.json` olarak kaydet. [jsonlint.com](https://jsonlint.com) ile doğrula.

---

## Sonraki Ders

→ [Ders 0.7 — REST API Kavramı](07-rest-api.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
