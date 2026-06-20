# Bölüm 4 — API Geliştirme ve Veritabanı

Toplam **57** ders. Sırayla ilerle.

| # | Ders | Dosya | Seviye | Modül |
|---|------|-------|--------|-------|
| 4.1.1 | Katmanlı mimari: handler → service → repository → DB | [01-01-katmanli-mimari-handler-service-repository-db.md](01-01-katmanli-mimari-handler-service-repository-db.md) | 🟡 | Modül 4.1 |
| 4.1.2 | Standard Go Project Layout | [01-02-standard-go-project-layout.md](01-02-standard-go-project-layout.md) | 🟡 | Modül 4.1 |
| 4.1.3 | cmd/api/main.go — giriş noktası | [01-03-cmd-api-main-go-giris-noktasi.md](01-03-cmd-api-main-go-giris-noktasi.md) | 🟡 | Modül 4.1 |
| 4.1.4 | internal/ — dışa kapalı paketler | [01-04-internal-disa-kapali-paketler.md](01-04-internal-disa-kapali-paketler.md) | 🟡 | Modül 4.1 |
| 4.1.5 | pkg/ — paylaşılabilir paketler | [01-05-pkg-paylasilabilir-paketler.md](01-05-pkg-paylasilabilir-paketler.md) | 🟡 | Modül 4.1 |
| 4.1.6 | Konfigürasyon: env, .env, config struct, validation | [01-06-konfigurasyon-env-env-config-struct-validation.md](01-06-konfigurasyon-env-env-config-struct-validation.md) | 🟡 | Modül 4.1 |
| 4.1.7 | Dependency injection — manuel wiring | [01-07-dependency-injection-manuel-wiring.md](01-07-dependency-injection-manuel-wiring.md) | 🟡 | Modül 4.1 |
| 4.1.8 | google/wire veya uber/fx (opsiyonel) | [01-08-google-wire-veya-uber-fx-opsiyonel.md](01-08-google-wire-veya-uber-fx-opsiyonel.md) | 🟡 | Modül 4.1 |
| 4.1.9 | Makefile — make run, make test, make build | [01-09-makefile-make-run-make-test-make-build.md](01-09-makefile-make-run-make-test-make-build.md) | 🟡 | Modül 4.1 |
| 4.1.10 | air — hot reload geliştirme | [01-10-air-hot-reload-gelistirme.md](01-10-air-hot-reload-gelistirme.md) | 🟡 | Modül 4.1 |
| 4.2.1 | REST prensipleri — kaynak, temsil, durumsuzluk | [02-01-rest-prensipleri-kaynak-temsil-durumsuzluk.md](02-01-rest-prensipleri-kaynak-temsil-durumsuzluk.md) | 🟡 | Modül 4.2 |
| 4.2.2 | HTTP durum kodları — ne zaman 200, 201, 400, 401, 403, 404, 409, 422, 500? | [02-02-http-durum-kodlari-ne-zaman-200-201-400-401-403-404-409-422-500.md](02-02-http-durum-kodlari-ne-zaman-200-201-400-401-403-404-409-422-500.md) | 🟡 | Modül 4.2 |
| 4.2.3 | Tutarlı yanıt formatı (envelope): { success, data, error, meta } | [02-03-tutarli-yanit-formati-envelope-success-data-error-meta.md](02-03-tutarli-yanit-formati-envelope-success-data-error-meta.md) | 🟡 | Modül 4.2 |
| 4.2.4 | API versiyonlama: /v1/, /v2/ veya header | [02-04-api-versiyonlama-v1-v2-veya-header.md](02-04-api-versiyonlama-v1-v2-veya-header.md) | 🟡 | Modül 4.2 |
| 4.2.5 | Sayfalama: ?page=1&limit=20, cursor-based pagination | [02-05-sayfalama-page-1-limit-20-cursor-based-pagination.md](02-05-sayfalama-page-1-limit-20-cursor-based-pagination.md) | 🟡 | Modül 4.2 |
| 4.2.6 | Filtreleme ve sıralama: ?sort=created_at&order=desc | [02-06-filtreleme-ve-siralama-sort-created-at-order-desc.md](02-06-filtreleme-ve-siralama-sort-created-at-order-desc.md) | 🟡 | Modül 4.2 |
| 4.2.7 | CRUD endpoint'leri — kullanıcı yönetimi örneği | [02-07-crud-endpoint-leri-kullanici-yonetimi-ornegi.md](02-07-crud-endpoint-leri-kullanici-yonetimi-ornegi.md) | 🟡 | Modül 4.2 |
| 4.2.8 | ErrorHandler — merkezi hata yönetimi | [02-08-errorhandler-merkezi-hata-yonetimi.md](02-08-errorhandler-merkezi-hata-yonetimi.md) | 🟡 | Modül 4.2 |
| 4.2.9 | fiber.NewError, fiber.NewErrorf | [02-09-fiber-newerror-fiber-newerrorf.md](02-09-fiber-newerror-fiber-newerrorf.md) | 🟡 | Modül 4.2 |
| 4.2.10 | Validation hataları → 422 Unprocessable Entity | [02-10-validation-hatalari-422-unprocessable-entity.md](02-10-validation-hatalari-422-unprocessable-entity.md) | 🟡 | Modül 4.2 |
| 4.2.11 | Redirect API ve flash mesajlar | [02-11-redirect-api-ve-flash-mesajlar.md](02-11-redirect-api-ve-flash-mesajlar.md) | 🟡 | Modül 4.2 |
| 4.2.12 | Content negotiation ve Accept header | [02-12-content-negotiation-ve-accept-header.md](02-12-content-negotiation-ve-accept-header.md) | 🟡 | Modül 4.2 |
| 4.2.13 | HATEOAS temelleri (opsiyonel) | [02-13-hateoas-temelleri-opsiyonel.md](02-13-hateoas-temelleri-opsiyonel.md) | 🟡 | Modül 4.2 |
| 4.2.14 | API dokümantasyonu — Swagger/OpenAPI | [02-14-api-dokumantasyonu-swagger-openapi.md](02-14-api-dokumantasyonu-swagger-openapi.md) | 🟡 | Modül 4.2 |
| 4.3.1 | SQL temelleri — SELECT, INSERT, UPDATE, DELETE, JOIN | [03-01-sql-temelleri-select-insert-update-delete-join.md](03-01-sql-temelleri-select-insert-update-delete-join.md) | 🟡 | Modül 4.3 |
| 4.3.2 | PostgreSQL kurulumu (Docker ile) | [03-02-postgresql-kurulumu-docker-ile.md](03-02-postgresql-kurulumu-docker-ile.md) | 🟡 | Modül 4.3 |
| 4.3.3 | database/sql + pgx — bağlantı, pool | [03-03-database-sql-pgx-baglanti-pool.md](03-03-database-sql-pgx-baglanti-pool.md) | 🟡 | Modül 4.3 |
| 4.3.4 | Migration: golang-migrate veya goose | [03-04-migration-golang-migrate-veya-goose.md](03-04-migration-golang-migrate-veya-goose.md) | 🟡 | Modül 4.3 |
| 4.3.5 | Repository pattern — SQL sorguları | [03-05-repository-pattern-sql-sorgulari.md](03-05-repository-pattern-sql-sorgulari.md) | 🟡 | Modül 4.3 |
| 4.3.6 | Transaction: Begin, Commit, Rollback | [03-06-transaction-begin-commit-rollback.md](03-06-transaction-begin-commit-rollback.md) | 🟡 | Modül 4.3 |
| 4.3.7 | sqlc — SQL'den tip güvenli Go kodu | [03-07-sqlc-sql-den-tip-guvenli-go-kodu.md](03-07-sqlc-sql-den-tip-guvenli-go-kodu.md) | 🟡 | Modül 4.3 |
| 4.3.8 | ent — schema-first ORM (alternatif) | [03-08-ent-schema-first-orm-alternatif.md](03-08-ent-schema-first-orm-alternatif.md) | 🟡 | Modül 4.3 |
| 4.3.9 | Connection pool ayarları | [03-09-connection-pool-ayarlari.md](03-09-connection-pool-ayarlari.md) | 🟡 | Modül 4.3 |
| 4.3.10 | N+1 sorgu problemi ve çözümü | [03-10-n-1-sorgu-problemi-ve-cozumu.md](03-10-n-1-sorgu-problemi-ve-cozumu.md) | 🟡 | Modül 4.3 |
| 4.3.11 | Soft delete pattern | [03-11-soft-delete-pattern.md](03-11-soft-delete-pattern.md) | 🟡 | Modül 4.3 |
| 4.3.12 | Index ve sorgu optimizasyonu (temel) | [03-12-index-ve-sorgu-optimizasyonu-temel.md](03-12-index-ve-sorgu-optimizasyonu-temel.md) | 🟡 | Modül 4.3 |
| 4.4.1 | Redis kurulumu (Docker) | [04-01-redis-kurulumu-docker.md](04-01-redis-kurulumu-docker.md) | 🟡 | Modül 4.4 |
| 4.4.2 | go-redis client | [04-02-go-redis-client.md](04-02-go-redis-client.md) | 🟡 | Modül 4.4 |
| 4.4.3 | Cache-aside pattern | [04-03-cache-aside-pattern.md](04-03-cache-aside-pattern.md) | 🟡 | Modül 4.4 |
| 4.4.4 | Fiber cache middleware + Redis storage | [04-04-fiber-cache-middleware-redis-storage.md](04-04-fiber-cache-middleware-redis-storage.md) | 🟡 | Modül 4.4 |
| 4.4.5 | Session store olarak Redis | [04-05-session-store-olarak-redis.md](04-05-session-store-olarak-redis.md) | 🟡 | Modül 4.4 |
| 4.4.6 | Rate limiter store olarak Redis | [04-06-rate-limiter-store-olarak-redis.md](04-06-rate-limiter-store-olarak-redis.md) | 🟡 | Modül 4.4 |
| 4.4.7 | TTL ve invalidation stratejileri | [04-07-ttl-ve-invalidation-stratejileri.md](04-07-ttl-ve-invalidation-stratejileri.md) | 🟡 | Modül 4.4 |
| 4.5.1 | Kayıt (register) — parola hash (bcrypt/argon2) | [05-01-kayit-register-parola-hash-bcrypt-argon2.md](05-01-kayit-register-parola-hash-bcrypt-argon2.md) | 🔴 | Modül 4.5 |
| 4.5.2 | Giriş (login) — JWT token üretimi | [05-02-giris-login-jwt-token-uretimi.md](05-02-giris-login-jwt-token-uretimi.md) | 🔴 | Modül 4.5 |
| 4.5.3 | Token yenileme (refresh token) | [05-03-token-yenileme-refresh-token.md](05-03-token-yenileme-refresh-token.md) | 🔴 | Modül 4.5 |
| 4.5.4 | Middleware ile route koruma | [05-04-middleware-ile-route-koruma.md](05-04-middleware-ile-route-koruma.md) | 🔴 | Modül 4.5 |
| 4.5.5 | Rol tabanlı erişim (RBAC) — admin/user | [05-05-rol-tabanli-erisim-rbac-admin-user.md](05-05-rol-tabanli-erisim-rbac-admin-user.md) | 🔴 | Modül 4.5 |
| 4.5.6 | Kaynak bazlı yetkilendirme | [05-06-kaynak-bazli-yetkilendirme.md](05-06-kaynak-bazli-yetkilendirme.md) | 🔴 | Modül 4.5 |
| 4.5.7 | API key yönetimi | [05-07-api-key-yonetimi.md](05-07-api-key-yonetimi.md) | 🔴 | Modül 4.5 |
| 4.5.8 | OAuth2 temelleri (opsiyonel) | [05-08-oauth2-temelleri-opsiyonel.md](05-08-oauth2-temelleri-opsiyonel.md) | 🔴 | Modül 4.5 |
| 4.6.1 | Multipart upload — c.Bind() ile dosya | [06-01-multipart-upload-c-bind-ile-dosya.md](06-01-multipart-upload-c-bind-ile-dosya.md) | 🟡 | Modül 4.6 |
| 4.6.2 | Dosya boyutu limiti | [06-02-dosya-boyutu-limiti.md](06-02-dosya-boyutu-limiti.md) | 🟡 | Modül 4.6 |
| 4.6.3 | MIME type doğrulama | [06-03-mime-type-dogrulama.md](06-03-mime-type-dogrulama.md) | 🟡 | Modül 4.6 |
| 4.6.4 | Güvenli dosya adı (path traversal koruması) | [06-04-guvenli-dosya-adi-path-traversal-korumasi.md](06-04-guvenli-dosya-adi-path-traversal-korumasi.md) | 🟡 | Modül 4.6 |
| 4.6.5 | S3/MinIO ile dosya depolama | [06-05-s3-minio-ile-dosya-depolama.md](06-05-s3-minio-ile-dosya-depolama.md) | 🟡 | Modül 4.6 |
| 4.6.6 | SendFile ile dosya sunumu | [06-06-sendfile-ile-dosya-sunumu.md](06-06-sendfile-ile-dosya-sunumu.md) | 🟡 | Modül 4.6 |

← [Eğitim ana sayfa](../README.md) · [EGITIM.md](../../EGITIM.md)
---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)