# Ders 5.2.6 — UNIX socket — `NetworkUnix`, `UnixSocketFileMode`

🔴 **Seviye:** İleri  
**Süre:** ~40 dk  
**Ön koşul:** Ders 5.2.5

---

## 1. Bu Nedir?

**UNIX domain socket**, aynı makinede process'ler arası iletişim için TCP'ye alternatif düşük gecikmeli kanaldır. Fiber v3'te `fiber.Config.NetworkUnix` ve `UnixSocketFileMode` ile yapılandırılır.

Nginx → Fiber arasında localhost TCP yerine socket dosyası (`/var/run/app.sock`) kullanılabilir.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Performans ve güvenlik:

- TCP overhead yok (aynı host)
- Firewall'da port açmadan internal iletişim
- Dosya izinleri ile erişim kontrolü (0660 + grup)

---

## 3. Nasıl Yapılır?

### Fiber UNIX socket

```go
const sockPath = "/var/run/myapp.sock"

app := fiber.New(fiber.Config{
    NetworkUnix:         sockPath,
    UnixSocketFileMode:  0660,
})

// Eski socket dosyasını temizle
_ = os.Remove(sockPath)

app.Get("/health", func(c fiber.Ctx) error {
    return c.SendString("ok")
})

log.Fatal(app.Listen("")) // addr boş — NetworkUnix kullanılır
```

### nginx upstream

```nginx
upstream fiber_backend {
    server unix:/var/run/myapp.sock;
}
```

### İzinler

```bash
chown app:nginx /var/run/myapp.sock
chmod 660 /var/run/myapp.sock
```

| Alan | Açıklama |
|------|----------|
| `NetworkUnix` | Socket dosya yolu |
| `UnixSocketFileMode` | os.FileMode (ör. 0660) |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-5-2-6 -Force
cd alistirmalar/ders-5-2-6
go mod init ders-5-2-6
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **`NetworkUnix`, `UnixSocketFileMode`** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Eski socket dosyası temizlenmiyor | Startup'ta os.Remove |
| 0777 izin prod'da | Minimal grup izni |
| Windows'ta UNIX socket beklemek | Linux/macOS odaklı özellik |
| Listen addr ile karıştırmak | NetworkUnix set edilince addr boş olabilir |

---

## 6. Mini Quiz

**S1:** NetworkUnix ne?

**S2:** UnixSocketFileMode ne?

**S3:** nginx nasıl bağlanır?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** UNIX domain socket dosya yolu
**C2:** Socket dosyası izin bitleri
**C3:** unix:/path upstream

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Docker + nginx + Fiber UNIX socket minimal compose taslağı (README adımları).

---

## Sonraki Ders

→ [Ders 5.2.7 — TrustedOrigins — `https://*.example.com`](05-02-07-trustedorigins-https-examplecom.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
