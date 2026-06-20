# Ders 0.4 — İnternet Nasıl Çalışır?

🟢 **Seviye:** Başlangıç  
**Süre:** ~25 dakika  
**Ön koşul:** Ders 0.1–0.3

---

## 1. Bu Nedir?

**İnternet**, dünyadaki bilgisayarların birbirine bağlandığı dev bir ağdır.

Günlük hayat analojisi:

> **Posta sistemi** gibi düşün.  
> Sen İstanbul'dan Ankara'ya mektup gönderirsin.  
> Mektubun üzerinde **gönderen adresi** ve **alıcı adresi** yazar.  
> İnternette de bilgisayarların birer **adresi** (IP) vardır.

Web sitesi açtığında bilgisayarın (istemci) bir sunucuya "bu sayfayı ver" der. Sunucu cevap döner.

---

## 2. Neden Lazım?

Fiber ile **web sunucusu** yazacağız. Sunucu = istekleri dinleyen ve yanıt veren program.

İnterneti anlamadan:
- "İstek nereden geliyor?" sorusunu cevaplayamazsın
- "Neden localhost:3000?" mantığını kavrayamazsın
- Deploy edince neden "erişilemiyor" hatası aldığını bilmezsin

---

## 3. Temel Kavramlar

### İstemci (Client) ve Sunucu (Server)

| Rol | Kim? | Ne yapar? |
|-----|------|-----------|
| **İstemci** | Tarayıcı, mobil uygulama, Postman | İstek gönderir |
| **Sunucu** | Go + Fiber programın | İsteği alır, işler, yanıt döner |

```
[Telefon/Tarayıcı]  ----istek---->  [Sunucu (Go+Fiber)]
[Telefon/Tarayıcı]  <---yanıt-----  [Sunucu (Go+Fiber)]
```

---

### IP Adresi

Her cihazın ağdaki adresi.

- `192.168.1.5` → evdeki bilgisayar (yerel)
- `142.250.185.78` → Google sunucusu (genel)

---

### Domain (Alan Adı)

IP'leri ezberlemek zor. Bu yüzden isim kullanırız:

- `google.com` → bir IP'ye yönlendirilir
- `github.com` → GitHub sunucularına gider

**DNS** = telefon rehberi. `github.com` yazınca hangi IP olduğunu söyler.

---

### Port

Bir sunucuda birden fazla program çalışabilir. **Port** = hangi kapıdan gireceğin.

| Port | Yaygın kullanım |
|------|-----------------|
| 80 | HTTP (web) |
| 443 | HTTPS (güvenli web) |
| 3000 | Geliştirme sunucusu (Fiber varsayılan örnek) |
| 5432 | PostgreSQL veritabanı |

`localhost:3000` demek:
- `localhost` = kendi bilgisayarın
- `3000` = 3000 numaralı kapı

---

### İstek → Yanıt Döngüsü

```
1. Kullanıcı tarayıcıda github.com yazar
2. DNS, IP adresini bulur
3. Tarayıcı sunucuya HTTP isteği gönderir
4. Sunucu HTML/JSON hazırlar
5. Tarayıcı alır ve ekranda gösterir
```

Bu döngü saniyenin küçük bir parçasında olur.

---

### Diyagram

```mermaid
sequenceDiagram
    participant K as Kullanici (Tarayici)
    participant D as DNS
    participant S as Sunucu (Go+Fiber)

    K->>D: github.com IP nedir?
    D->>K: 140.82.121.3
    K->>S: GET / (HTTP istegi)
    S->>K: 200 OK + HTML/JSON
```

---

## 4. Dene

### Alıştırma 1: localhost'u anla

Tarayıcıda şunu aç:

```
http://localhost
```

Muhtemelen boş veya hata — henüz sunucu çalışmıyor. Normal.

`localhost` = `127.0.0.1` = "bu bilgisayar".

### Alıştırma 2: DNS'i gör

PowerShell'de:

```powershell
nslookup github.com
```

Bir veya birden fazla IP adresi görürsün. DNS çalışıyor demek.

### Alıştırma 3: Port kavramı

Şunu düşün ve yaz:

```
http://localhost:3000/users
 │        │      │    └── yol (path)
 │        │      └─────── port
 │        └────────────── kendi bilgisayarim
 └─────────────────────── protokol (HTTP)
```

Bu yapıyı `notlarim.txt`'ye kaydet.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| "İnternet = Wi-Fi" | Wi-Fi bağlantı yolu; internet global ağ |
| "Sunucu = sadece uzak makine" | Kendi bilgisayarında da sunucu çalıştırırsın (localhost) |
| "Domain = sunucu" | Domain sadece isim; arkada IP ve port var |
| "Port yazmazsam da olur" | Geliştirmede `:3000` gibi portlar şart |
| "İstemci ve sunucu aynı şey" | Tarayıcı istemci; Go programın sunucu |

---

## 6. Mini Quiz

**S1:** İstemci ve sunucu arasındaki fark nedir?

**S2:** `localhost` ne demek?

**S3:** Port 3000 ne işe yarar?

**S4:** DNS'in görevi nedir?

**S5:** `http://localhost:3000/api` adresini parçala: protokol, host, port, path?

<details>
<summary>Cevap anahtarı</summary>

**C1:** İstemci istek gönderir; sunucu isteği alıp yanıt üretir.

**C2:** Kendi bilgisayarın (127.0.0.1).

**C3:** O portta çalışan programa trafiği yönlendirir; geliştirmede Fiber gibi uygulamalar genelde 3000 kullanır.

**C4:** Domain adını (ör. github.com) IP adresine çevirir.

**C5:** Protokol: `http` · Host: `localhost` · Port: `3000` · Path: `/api`

</details>

---

## 7. Ödev

Bir kağıda veya dosyaya şu senaryoyu çiz veya yaz:

> "Kullanıcı telefonundan `api.taskflow.com/users` adresine gidiyor. Adım adım ne oluyor?"

En az 5 adım yaz. DNS, istemci, sunucu, yanıt kelimelerini kullan.

---

## Sonraki Ders

→ [Ders 0.5 — HTTP Protokolü](05-http-protokolu.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
