# Bölüm 8 — Capstone Proje: TaskFlow API

TaskFlow, Go 1.26.4 + Fiber v3 + PostgreSQL ile geliştirilen üretim kalitesinde ekip görev yönetimi REST API'sidir. 23 ders boyunca sıfırdan tam stack uygulama inşa edersin.

## Ön Koşul

Bölüm 0–7 tamamlanmış olmalı. Go, Fiber, middleware, veritabanı, test ve deploy temellerini biliyor olmalısın.

## Ders Listesi

| # | Ders | Dosya |
|---|------|-------|
| 8.1 | Proje tanımı, gereksinimler, kullanıcı hikayeleri | [08-01](08-01-proje-tanimi-gereksinimler-kullanici-hikayeleri.md) |
| 8.2 | Mimari diyagram ve ER şeması | [08-02](08-02-mimari-diyagram-ve-er-semasi.md) |
| 8.3 | Proje iskeleti oluşturma | [08-03](08-03-proje-iskeleti-olusturma.md) |
| 8.4 | PostgreSQL migration'ları | [08-04](08-04-postgresql-migrationlari.md) |
| 8.5 | Config ve environment yönetimi | [08-05](08-05-config-ve-environment-yonetimi.md) |
| 8.6 | Kullanıcı kayıt/giriş (JWT + refresh token) | [08-06](08-06-kullanici-kayit-giris-jwt-refresh-token.md) |
| 8.7 | RBAC — admin, member, viewer rolleri | [08-07](08-07-rbac-admin-member-viewer-rolleri.md) |
| 8.8 | Workspace (çalışma alanı) CRUD | [08-08](08-08-workspace-calisma-alani-crud.md) |
| 8.9 | Task CRUD + durum makinesi | [08-09](08-09-task-gorev-crud-durum-makinesi-todo-doing-done.md) |
| 8.10 | Etiket (label) ve filtreleme | [08-10](08-10-etiket-label-ve-filtreleme.md) |
| 8.11 | Yorum (comment) sistemi | [08-11](08-11-yorum-comment-sistemi.md) |
| 8.12 | Dosya eki yükleme (S3/MinIO) | [08-12](08-12-dosya-eki-yukleme-s3-minio.md) |
| 8.13 | Bildirim sistemi (SSE) | [08-13](08-13-bildirim-sistemi-sse.md) |
| 8.14 | Email bildirimi (background job) | [08-14](08-14-email-bildirimi-background-job.md) |
| 8.15 | Rate limiting + cache + CORS + CSRF | [08-15](08-15-rate-limiting-cache-cors-csrf.md) |
| 8.16 | Audit log — kim ne yaptı? | [08-16](08-16-audit-log-kim-ne-yapti.md) |
| 8.17 | OpenAPI/Swagger dokümantasyonu | [08-17](08-17-openapi-swagger-dokumantasyonu.md) |
| 8.18 | Unit + integration test suite | [08-18](08-18-unit-integration-test-suite.md) |
| 8.19 | GitHub Actions CI | [08-19](08-19-github-actions-ci.md) |
| 8.20 | Docker Compose ile çalıştırma | [08-20](08-20-docker-compose-ile-calistirma.md) |
| 8.21 | Performans benchmark ve optimizasyon | [08-21](08-21-performans-benchmark-ve-optimizasyon.md) |
| 8.22 | Kubernetes manifest'leri (bonus) | [08-22](08-22-kubernetes-manifestleri-bonus.md) |
| 8.23 | v2 → v3 geçiş senaryosu (bonus) | [08-23](08-23-v2-v3-gecis-senaryosu-bonus.md) |

## MVP vs Tam Proje

| Aşama | Dersler | Çıktı |
|-------|---------|-------|
| MVP | 8.1–8.9 | Auth + RBAC + Workspace + Task |
| Genişletme | 8.10–8.16 | Label, Comment, File, SSE, Email, Güvenlik |
| Üretim | 8.17–8.21 | Docs, Test, CI, Docker, Perf |
| Bonus | 8.22–8.23 | K8s, v2→v3 |

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
