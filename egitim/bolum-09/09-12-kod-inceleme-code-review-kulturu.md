# Ders 9.12 — Kod İnceleme (Code Review) Kültürü

🏆 **Seviye:** Uzman  
**Süre:** ~40 dakika  
**Ön koşul:** Bölüm 8 capstone

---

## 1. Bu Nedir?

**Code review**, bir geliştiricinin kodunu başka birinin incelemesidir. Amaç: hata yakalama, bilgi paylaşımı, standart tutarlılığı.

İyi review **kod hakkında**, kötü review **kişi hakkında** konuşur.
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- TaskFlow RBAC bypass gibi güvenlik hataları tek gözle kaçar
- Junior → senior bilgi transferi
- Teknik borç erken yakalanır
- Takım sahiplenme hissi

---

## 3. Nasıl Yapılır?

### PR boyutu

| Boyut | Satır | Review kalitesi |
|-------|-------|-----------------|
| İdeal | < 400 | Yüksek |
| Kabul edilebilir | 400–800 | Orta |
| Çok büyük | > 800 | Böl, ayrı PR |

### Review checklist (TaskFlow)

- [ ] Auth/RBAC her endpoint'te doğru mu?
- [ ] SQL injection riski? (parametreli sorgu)
- [ ] Hata mesajları bilgi sızdırıyor mu?
- [ ] Test var mı? Happy + sad path?
- [ ] Migration backward-compatible mı?
- [ ] Log'da secret/PII var mı?
- [ ] Breaking API değişikliği dokümante mi?

### Yorum formatı (Conventional Comments)

```
suggestion: Burada tenant filtresi eksik — cross-tenant risk.
question: Neden cache invalidate burada değil?
nitpick: Değişken adı `ws` yerine `workspace` okunabilir.
praise: Durum makinesi testleri kapsamlı, güzel.
```

### Reviewer davranışı

- 24 saat içinde ilk yanıt
- En az bir onay (approve) veya değişiklik isteği
- Otomatik nitpick'te blocking yapma
- "LGTM" yerine neyi onayladığını kısaca yaz

### Yazar davranışı

- PR açıklaması: ne, neden, nasıl test edildi
- `< 400` satır hedefle
- Draft PR erken feedback için
- Review yorumuna commit veya açıklama ile cevap

### Go/Fiber spesifik bakılacaklar

```go
// Kötü — context leak
go func() { db.Query(ctx, ...) }() // ctx request bitince iptal

// İyi
go func() {
    bgCtx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
    defer cancel()
    db.Query(bgCtx, ...)
}()
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. TaskFlow'da bilerek RBAC bypass PR'ı aç (eğitim).
2. Checklist ile review yap; en az 5 madde bul.
3. Conventional comment formatında 3 yorum yaz.
4. Kendi PR'ına self-review (24 saat sonra taze göz).

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Kişisel saldırı | Kodu eleştir, kişiyi değil |
| Rubber stamp (görmeden onay) | Checklist zorunlu |
| Scope creep review | "Ayrı PR" de |
| Günler bekleyen review | SLA: 24h ilk yanıt |
| Tartışmayı PR'da uzatma | Huddle/slack, PR'da özet |

---

## 6. Mini Quiz

**S1:** İdeal PR boyutu?

**S2:** `suggestion` vs `nitpick` farkı?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı</summary>

**C1:** < 400 satır değişiklik.

**C2:** Suggestion iyileştirme önerisi; nitpick stil, blocking değil.

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

`docs/code-review-checklist.md` oluştur; TaskFlow'a özel 15 madde.

---

## Sonraki Ders

→ [Ders 9.13 — Teknik borç yönetimi](09-13-teknik-borc-yonetimi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
