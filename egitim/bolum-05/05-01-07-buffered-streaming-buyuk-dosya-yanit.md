# Ders 5.1.7 — Buffered streaming — büyük dosya/yanıt

🔴 **Seviye:** İleri  
**Süre:** ~40 dk  
**Ön koşul:** Ders 5.1.6; 2.4.15

---

## 1. Bu Nedir?

**Buffered streaming**, büyük yanıtları bellekte biriktirmeden parça parça göndermektir. Fiber v3'te `SendStream`, `SendStreamWriter` ve `SendFile` bu ihtiyacı karşılar.

1 GB CSV'yi `[]byte` olarak üretmek OOM riski taşır; stream ile sabit bellek kullanırsın.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

Performans ve ölçeklenebilirlik için:

- Export, log tail, video chunk, AI token stream
- TTFB (Time To First Byte) iyileşir — istemci erken veri alır
- Reverse proxy timeout'larında tam buffer bekleme riski azalır

---

## 3. Nasıl Yapılır?

### SendStreamWriter

```go
app.Get("/export.csv", func(c fiber.Ctx) error {
    c.Set("Content-Type", "text/csv")
    return c.SendStreamWriter(func(w *bufio.Writer) {
        w.WriteString("id,name\n")
        for i := 0; i < 100_000; i++ {
            fmt.Fprintf(w, "%d,urun-%d\n", i, i)
            if i%1000 == 0 {
                w.Flush() // periyodik flush — TTFB için
            }
        }
        w.Flush()
    })
})
```

### io.Reader ile SendStream

```go
app.Get("/file", func(c fiber.Ctx) error {
    f, err := os.Open("large.bin")
    if err != nil {
        return err
    }
    defer f.Close()
    return c.SendStream(f)
})
```

### SendFile + range

```go
app.Get("/video/:name", func(c fiber.Ctx) error {
    return c.SendFile("./static/"+c.Params("name"), fiber.SendFile{
        Compress: false,
    })
})
```

| API | Kullanım |
|-----|----------|
| `SendStreamWriter` | Programatik üretim, flush kontrolü |
| `SendStream` | Mevcut io.Reader |
| `SendFile` | Disk dosyası, byte-range |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. 100k satırlık CSV'yi stream ile üret; `curl -N` ile chunk gecikmesini gör.
2. Aynı veriyi `[]byte` biriktirip gönder — bellek farkını `pprof heap` ile karşılaştır.
3. Flush aralığını 100 vs 1000 satır yap; TTFB farkını not al.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Flush etmeden buffer'da tutmak | Gerçek zamanlı akış için periyodik flush |
| Stream bitmeden connection kapatmak | Writer callback tamamlanana kadar bekle |
| Compress + stream uyumsuzluğu | Büyük binary'de compress kapatmayı değerlendir |
| Context cancel'i stream'de yok saymak | c.Context().Done() ile kes |

---

## 6. Mini Quiz

**S1:** SendStreamWriter ne zaman?

**S2:** Flush neden önemli?

**S3:** SendFile avantajı?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Programatik, kontrollü chunk üretiminde
**C2:** Buffer dolmadan istemciye veri gitmesi için
**C3:** OS sendfile, byte-range desteği

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

10.000 satırlık CSV'yi SendStreamWriter ile üret; bellek profilini poolsuz buffer yaklaşımıyla karşılaştır.

---

## Sonraki Ders

→ [Ders 5.1.8 — Connection pooling ve keep-alive](05-01-08-connection-pooling-ve-keep-alive.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
