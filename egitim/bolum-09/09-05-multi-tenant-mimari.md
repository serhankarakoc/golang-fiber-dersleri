# Ders 9.5 — Multi-Tenant Mimari

🏆 **Seviye:** Uzman  
**Süre:** ~50 dakika  
**Ön koşul:** Ders 8.8

---

## 1. Bu Nedir?

**Multi-tenancy**, tek uygulama örneğinin birden fazla müşteriye (tenant) hizmet vermesidir.

TaskFlow'da **workspace = soft tenant** sınırı var. Gerçek SaaS'ta **organization/tenant** katmanı eklenir.

### Üç model

| Model | Açıklama | İzolasyon | Maliyet |
|-------|----------|-----------|---------|
| **Shared DB, shared schema** | `tenant_id` kolonu | Düşük | Düşük |
| **Shared DB, separate schema** | `tenant_a.tasks` | Orta | Orta |
| **Separate DB** | Tenant başına DB | Yüksek | Yüksek |
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- SaaS ekonomisi: tek deploy, çok müşteri
- Veri izolasyonu compliance (GDPR, müşteri A müşteri B verisini görmemeli)
- Tenant bazlı özelleştirme ve faturalandırma

---

## 3. Nasıl Yapılır?

### Shared schema (TaskFlow yaklaşımı)

```sql
-- Her sorguya workspace_id (tenant) filtresi
SELECT * FROM tasks WHERE workspace_id = $1 AND id = $2;
```

### Tenant context middleware

```go
func TenantContext(c fiber.Ctx) error {
    tenantID := c.Params("workspaceID") // veya subdomain'den
    c.Locals("tenantID", tenantID)
    return c.Next()
}
```

### Repository'de zorunlu filtre

```go
func (r *TaskRepo) FindByID(ctx context.Context, tenantID, taskID uuid.UUID) (*domain.Task, error) {
    // ASLA sadece taskID ile sorgulama — tenant bypass riski
    row := r.pool.QueryRow(ctx, `
        SELECT ... FROM tasks
        WHERE workspace_id = $1 AND id = $2
    `, tenantID, taskID)
}
```

### Subdomain tenant

```
acme.taskflow.com  → tenant: acme
beta.taskflow.com  → tenant: beta
```

```go
func TenantFromHost(c fiber.Ctx) error {
    host := c.Hostname()
    tenant := strings.Split(host, ".")[0]
    c.Locals("tenantSlug", tenant)
    return c.Next()
}
```

### Row Level Security (PostgreSQL)

```sql
ALTER TABLE tasks ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON tasks
    USING (workspace_id = current_setting('app.tenant_id')::uuid);
```

```go
// Her connection'da
_, _ = pool.Exec(ctx, "SET app.tenant_id = $1", tenantID)
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-5 -Force
cd alistirmalar/ders-9-5
go mod init ders-9-5
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Multi-Tenant Mimari** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Tenant filtresini unutmak | Repository base query helper |
| Global cache key | Cache key'e tenant_id ekle |
| Admin cross-tenant erişim | Super-admin ayrı rol + audit |
| Noisy neighbor | Tenant bazlı rate limit |
| Test'te tek tenant | Multi-tenant integration test |

---

## 6. Mini Quiz

**S1:** TaskFlow workspace multi-tenant sayılır mı?

**S2:** RLS avantajı?

**S3:** Cache key neden tenant içermeli?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Evet, soft tenant; workspace veri sınırı.

**C2:** DB seviyesinde izolasyon; uygulama hatasına karşı son savunma.

**C3:** Tenant A verisi Tenant B'ye cache'ten sızmasın.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

Tenant-aware repository base + cross-tenant erişim testi (403/404).

---

## Sonraki Ders

→ [Ders 9.6 — Plugin / extension mimarisi](09-06-plugin-extension-mimarisi.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
