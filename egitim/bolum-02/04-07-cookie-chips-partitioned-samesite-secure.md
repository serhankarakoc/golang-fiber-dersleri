# Ders 2.4.7 — Cookie: CHIPS, Partitioned, SameSite, Secure

🟢 **Seviye:** Başlangıç  
**Süre:** 35 dk  
**Ön koşul:** 2.4.6

---

## 1. Bu Nedir?

Modern tarayıcılar üçüncü parti cookie'leri kısıtlar. Fiber v3 `Partitioned` (CHIPS) ve `SameSite`/`Secure` bayraklarını destekler.

| Bayrak | Amaç |
|---|---|
| `Secure` | Yalnızca HTTPS |
| `SameSite` | CSRF azaltma |
| `Partitioned` | CHIPS — iframe/3P izolasyonu |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Cross-site embed senaryolarında cookie'nin çalışmaması en sık konfigürasyon hatasıdır.
CHIPS, üçüncü parti bağlamda kontrollü cookie taşımayı mümkün kılar.

---

## 3. Nasıl Yapılır?

```go
c.Cookie(&fiber.Cookie{
    Name:        "pref",
    Value:       "dark",
    Secure:      true,
    SameSite:    "Lax",
    Partitioned: true, // CHIPS
    Path:        "/",
})
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.

### HTTP testi (`app.Test`)

Sunucuyu ayağa kaldırmadan handler'ı doğrula:

```go
func TestEndpoint(t *testing.T) {
    app := fiber.New()
    // route tanımını buraya kopyala

    req := httptest.NewRequest(http.MethodGet, "/", nil)
    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != http.StatusOK {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }
}
```


---

## 4. Dene

1. HTTPS olmadan `Secure:true` cookie dene; tarayıcı davranışını gözlemle.
2. `SameSite=Strict` ile cross-site POST'ta cookie gönderilmediğini test et.
3. Partitioned cookie'nin destekleyen tarayıcıda `Partitioned` attribute'unu incele.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| HTTP üzerinde Secure cookie beklemek | Prod'da TLS zorunlu; dev'de proxy TLS kullan |
| SameSite=None without Secure | Tarayıcılar None için Secure ister |

---

## 6. Mini Quiz

**S1:** CHIPS hangi alanla ayarlanır?

**S2:** CSRF için hangi SameSite?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `Partitioned: true`
**C2:** Genelde `Lax` veya `Strict`

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

Embed senaryosu için Partitioned cookie ve normal cookie'yi yan yana test edip fark tablosu çıkar.

---

## Sonraki Ders

→ [Ders 2.4.8 — Generic helpers](04-08-generic-helpers-fiber-params-t-fiber-query-t-fiber-get-t-fiber-convert.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
