# Ders 8.1 — Proje Tanımı, Gereksinimler, Kullanıcı Hikayeleri

🏆 **Seviye:** Uzman  
**Süre:** ~45 dakika  
**Ön koşul:** Bölüm 0–7 tamamlanmış olmalı

---

## 1. Bu Nedir?

**TaskFlow**, ekiplerin görevlerini workspace (çalışma alanı) bazında yönettiği bir REST API'dir. Trello/Linear benzeri ama bu eğitimde **sadece backend** yazıyoruz — frontend yok.

Proje tanımı üç katmandan oluşur:

| Katman | Ne içerir? | Örnek |
|--------|------------|-------|
| **Vizyon** | Ürünün tek cümlelik amacı | "Ekipler görevlerini güvenli ve izlenebilir şekilde yönetsin" |
| **Gereksinim** | Ölçülebilir teknik/ürün maddeleri | "JWT ile kimlik doğrulama zorunlu" |
| **Kullanıcı hikayesi** | Kullanıcı perspektifinden ihtiyaç | "Üye olarak görev oluşturabilmeliyim" |

Kullanıcı hikayesi formatı:

```
Bir [rol] olarak,
[hedef] istiyorum,
böylece [fayda].
```

Örnek:

> Bir **workspace üyesi** olarak, **görev durumunu todo → doing → done** olarak değiştirebilmek istiyorum, böylece ekip ilerlemeyi takip edebilir.
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

Capstone projesinde en büyük hata **kod yazmaya hemen başlamak**tır. Gereksinim olmadan:

- Gereksiz endpoint yazarsın
- RBAC kuralları tutarsız kalır
- Test senaryoları belirsizleşir
- Mülakatta "neden böyle tasarladın?" sorusuna cevap veremezsin

TaskFlow'u portfolyo projesi yapıyorsan, README'de **gereksinim listesi + kullanıcı hikayeleri** mülakatçıya ciddiyet gösterir.

### Fonksiyonel Gereksinimler (FR)

| ID | Gereksinim |
|----|------------|
| FR-01 | Kullanıcı kayıt ve giriş (JWT access + refresh token) |
| FR-02 | Workspace CRUD; üye davet ve rol atama |
| FR-03 | Task CRUD; durum makinesi: `todo` → `doing` → `done` |
| FR-04 | Label (etiket) ekleme ve göreve filtreleme |
| FR-05 | Task yorumları (comment) |
| FR-06 | Dosya eki yükleme (S3/MinIO) |
| FR-07 | Gerçek zamanlı bildirim (SSE) |
| FR-08 | Email bildirimi (background job) |

### Fonksiyonel Olmayan Gereksinimler (NFR)

| ID | Gereksinim |
|----|------------|
| NFR-01 | API yanıt süresi p95 < 200 ms (lokal) |
| NFR-02 | Tüm yazma işlemleri audit log'a düşer |
| NFR-03 | Rate limit: IP başına 100 istek/dk |
| NFR-04 | OpenAPI 3.1 dokümantasyonu |
| NFR-05 | Unit + integration test coverage ≥ %70 |

### Roller

| Rol | Yetki özeti |
|-----|-------------|
| **admin** | Workspace silme, üye rolü değiştirme |
| **member** | Task CRUD, yorum, dosya eki |
| **viewer** | Sadece okuma |

---

## 3. Nasıl Yapılır?

### Adım 1 — Proje klasörünü hazırla

```powershell
mkdir taskflow
cd taskflow
git init
```

### Adım 2 — `docs/requirements.md` oluştur

```markdown
# TaskFlow Gereksinimleri

## Vizyon
Ekiplerin görevlerini workspace bazında yönettiği, güvenli ve gözlemlenebilir REST API.

## Kullanıcı Hikayeleri

### US-01 Kayıt
Bir ziyaretçi olarak hesap oluşturabilmek istiyorum,
böylece workspace'lere katılabileyim.

### US-02 Workspace oluşturma
Bir kayıtlı kullanıcı olarak workspace oluşturabilmek istiyorum,
böylece ekibimi organize edebileyim.

### US-03 Görev yönetimi
Bir member olarak görev oluşturup durumunu değiştirebilmek istiyorum,
böylece iş akışını takip edebileyim.

### US-04 Bildirim
Bir member olarak görevime yorum yapıldığında bildirim almak istiyorum,
böylece güncellemeleri kaçırmayayım.

## Kabul Kriterleri (US-03 örneği)
- [ ] POST /workspaces/:id/tasks ile görev oluşturulur
- [ ] Durum sadece todo→doing→done sırasıyla değişir
- [ ] viewer rolü POST/PUT/DELETE yapamaz (403)
- [ ] Geçersiz geçiş 422 döner
```

### Adım 3 — MVP sınırını çiz

Capstone'da **MVP (Minimum Viable Product)** şu 8.1–8.9 derslerini kapsar:

```
Kayıt/Giriş → RBAC → Workspace → Task CRUD + durum makinesi
```

8.10–8.23 **genişletme** katmanıdır; MVP bitmeden SSE'ye atlama.

### Adım 4 — API sözleşmesi taslağı

```yaml
# docs/api-outline.yaml (taslak — 8.17'de tamamlanacak)
paths:
  /api/v1/auth/register:  { post: {} }
  /api/v1/auth/login:     { post: {} }
  /api/v1/workspaces:     { get: {}, post: {} }
  /api/v1/workspaces/{id}/tasks: { get: {}, post: {} }
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. `taskflow/docs/requirements.md` dosyasını yukarıdaki şablondan oluştur.
2. En az **8 kullanıcı hikayesi** yaz (FR tablosundaki her madde için bir tane).
3. Her hikayeye **3 kabul kriteri** ekle (checkbox formatında).
4. `notlarim/8.1.md` dosyasına şunu yaz: "MVP'de bilerek dışarıda bıraktığım 3 özellik" — örn. şifre sıfırlama, OAuth, çoklu dil.
5. Bir arkadaşına 2 dakikada TaskFlow'u anlat; anlamadığı noktayı gereksinime ekle.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| "Her şeyi yapacağım" listesi | MVP sınırı çiz; geri kalanı backlog |
| Kabul kriteri yazmamak | Her US için en az 3 ölçülebilir kriter |
| Rolleri sonraya bırakmak | FR-02'de admin/member/viewer'ı baştan tanımla |
| Teknik detayı gereksinime karıştırmak | "PostgreSQL kullan" NFR; "görev kaydedilsin" FR |
| Kullanıcı hikayesinde "sistem" rolü | Gerçek rol kullan: admin, member, viewer |

---

## 6. Mini Quiz

**S1:** Fonksiyonel (FR) ile fonksiyonel olmayan (NFR) gereksinim farkı nedir?

**S2:** TaskFlow'da `viewer` rolü task oluşturabilir mi? Neden?

**S3:** Kabul kriteri neden önemlidir?

**S4:** MVP kapsamında hangi derslere kadar gelinmeli?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** FR ürün davranışı ("görev oluştur"); NFR kalite kısıtı ("p95 < 200ms").

**C2:** Hayır. viewer salt okunur; POST/PUT/DELETE 403 döner.

**C3:** "Bitti" tanımını netleştirir; test ve code review için ölçüt sağlar.

**C4:** 8.1–8.9 (kayıt, RBAC, workspace, task CRUD + durum makinesi).

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

`taskflow/docs/requirements.md` dosyasını tamamla:

- 1 vizyon cümlesi
- 8+ kullanıcı hikayesi
- Her hikaye için 3 kabul kriteri
- FR ve NFR tabloları (en az 5'er madde)
- MVP / Backlog ayrımı

Commit mesajı: `docs: add TaskFlow requirements (ders 8.1)`

---

## Sonraki Ders

→ [Ders 8.2 — Mimari diyagram ve ER şeması](08-02-mimari-diyagram-ve-er-semasi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
