#!/usr/bin/env python3
"""curriculum_data_2.py dosyasını EGITIM.md satırlarından üretir (tek seferlik)."""
from __future__ import annotations
import re
import unicodedata
from pathlib import Path

OUT = Path(__file__).parent / "curriculum_data_2.py"


def slugify(title: str) -> str:
    t = re.sub(r"\*\*|`|\[|\]|\(|\)|/|—|–|·|\+|\*", " ", title)
    t = t.strip().lower()
    tr = str.maketrans("çğıöşü", "cgiosu")
    t = t.translate(tr)
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if c.isalnum() or c in " -")
    t = re.sub(r"\s+", "-", t.strip())
    t = re.sub(r"-+", "-", t)
    return t[:60].rstrip("-")


def entry(bolum: str, num: str, title: str, level: str, modul: str) -> dict:
    clean = re.sub(r"\*\*", "", title).strip()
    return {
        "bolum": bolum,
        "num": num,
        "title": clean,
        "level": level,
        "modul": modul,
        "slug": slugify(clean),
    }


def main() -> None:
    items: list[dict] = []

    # Bölüm 5 — Modül 5.1–5.5 (🔴)
    b5 = [
        ("5.1", "Modül 5.1 — Performans ve Ölçekleme", "🔴", [
            "5.1.1", "Fiber benchmark — `go test -bench`",
            "5.1.2", "`pprof` middleware — CPU/memory analizi",
            "5.1.3", "**Prefork** modu (`EnablePrefork`)",
            "5.1.4", "**SharedState** ile prefork-safe durum",
            "5.1.5", "`Immutable` config — bellek kopyalama",
            "5.1.6", "`sync.Pool` — Fiber'ın dahili kullanımı",
            "5.1.7", "**Buffered streaming** — büyük dosya/yanıt",
            "5.1.8", "Connection pooling ve keep-alive",
            "5.1.9", "Load testing: `k6`, `vegeta`",
            "5.1.10", "Go 1.26 SIMD — vektör işlemleri (deneysel)",
        ]),
        ("5.2", "Modül 5.2 — TLS, Ağ ve Dinleme", "🔴", [
            "5.2.1", "`ListenConfig` — tüm alanlar",
            "5.2.2", "TLS manuel yapılandırma — `TLSConfig`",
            "5.2.3", "**AutoTLS / ACME** — Let's Encrypt otomatik sertifika",
            "5.2.4", "TLS minimum versiyon (`TLSMinVersion`)",
            "5.2.5", "Mutual TLS (mTLS)",
            "5.2.6", "**UNIX socket** — `NetworkUnix`, `UnixSocketFileMode`",
            "5.2.7", "**TrustedOrigins** — `https://*.example.com`",
            "5.2.8", "Proxy arkasında çalışma — `X-Forwarded-*`",
            "5.2.9", "**Graceful shutdown** — `ShutdownWithContext`, timeout",
            "5.2.10", "**SendEarlyHints** (HTTP 103)",
        ]),
        ("5.3", "Modül 5.3 — Gözlemlenebilirlik (Observability)", "🔴", [
            "5.3.1", "Yapılandırılmış loglama — `slog` + Fiber logger",
            "5.3.2", "Log seviyeleri ve correlation ID",
            "5.3.3", "**OpenTelemetry** — trace, metric, log",
            "5.3.4", "Prometheus metrik endpoint'i",
            "5.3.5", "Grafana dashboard (temel)",
            "5.3.6", "Dağıtık izleme (distributed tracing)",
            "5.3.7", "Sentry ile hata raporlama",
            "5.3.8", "Go 1.26 goroutine leak profili",
        ]),
        ("5.4", "Modül 5.4 — Gerçek Zamanlı İletişim", "🔴", [
            "5.4.1", "SSE (Server-Sent Events) — tek yönlü akış",
            "5.4.2", "WebSocket — çift yönlü iletişim",
            "5.4.3", "Socket.io — event-based iletişim",
            "5.4.4", "Chat uygulaması örneği",
            "5.4.5", "Bildirim sistemi örneği",
        ]),
        ("5.5", "Modül 5.5 — Arka Plan İşleri (Background Jobs)", "🔴", [
            "5.5.1", "Goroutine ile basit job",
            "5.5.2", "Worker pool pattern",
            "5.5.3", "`context` ile job iptali",
            "5.5.4", "Cron job: `robfig/cron`",
            "5.5.5", "Message queue: NATS / RabbitMQ (giriş)",
            "5.5.6", "Email gönderme job'u örneği",
        ]),
    ]
    for _mid, modul, lvl, rows in b5:
        for i in range(0, len(rows), 2):
            items.append(entry("05", rows[i], rows[i + 1], lvl, modul))

    b6 = [
        ("6.1", "`app.Test()` ve **TestConfig** — sunucu olmadan test", "🟡"),
        ("6.2", "Test timeout ve `-race` bayrağı", "🟡"),
        ("6.3", "Handler birim testi — örneklerle", "🟡"),
        ("6.4", "Middleware birim testi", "🟡"),
        ("6.5", "Service katmanı testi — mock repository", "🟡"),
        ("6.6", "Integration test — testcontainers + PostgreSQL", "🔴"),
        ("6.7", "HTTP test — `httptest` + Fiber", "🟡"),
        ("6.8", "E2E test stratejisi", "🔴"),
        ("6.9", "Test coverage hedefi (%80+)", "🟡"),
        ("6.10", "Mock desenleri — interface mock", "🟡"),
        ("6.11", "Fuzzing (`go test -fuzz`)", "🔴"),
        ("6.12", "Benchmark test — handler performansı", "🔴"),
        ("6.13", "`golangci-lint` yapılandırması", "🟡"),
        ("6.14", "Pre-commit hook — format + lint + test", "🟡"),
        ("6.15", "GitHub Actions CI pipeline", "🔴"),
        ("6.16", "Dependabot / `govulncheck` — güvenlik taraması", "🔴"),
    ]
    for num, title, lvl in b6:
        items.append(entry("06", num, title, lvl, "Bölüm 6 — Test, Kalite ve CI/CD"))

    b7 = [
        ("7.1", "12-factor app prensipleri", "🟡"),
        ("7.2", "Dockerfile — multi-stage build, distroless", "🔴"),
        ("7.3", "`.dockerignore` ve image boyutu optimizasyonu", "🔴"),
        ("7.4", "Docker Compose — API + PostgreSQL + Redis", "🔴"),
        ("7.5", "Ortam ayrımı: dev / staging / prod", "🔴"),
        ("7.6", "Secret yönetimi — env, Vault, Docker secrets", "🔴"),
        ("7.7", "Health check — liveness, readiness, startup", "🔴"),
        ("7.8", "Kubernetes temelleri — Deployment, Service, Ingress", "🔴"),
        ("7.9", "Horizontal Pod Autoscaler (HPA)", "🏆"),
        ("7.10", "Log rotasyonu ve merkezi log (Loki/ELK)", "🔴"),
        ("7.11", "Rate limiting ve DDoS koruması", "🔴"),
        ("7.12", "OWASP API Security Top 10 checklist", "🔴"),
        ("7.13", "Go 1.26 post-quantum TLS", "🔴"),
        ("7.14", "`GOMAXPROCS`, resource limit, ulimit", "🔴"),
        ("7.15", "Zero-downtime deployment stratejisi", "🏆"),
        ("7.16", "Backup ve disaster recovery (temel)", "🔴"),
    ]
    for num, title, lvl in b7:
        items.append(entry("07", num, title, lvl, "Bölüm 7 — Üretim Ortamına Hazırlık"))

    b8 = [
        "Proje tanımı, gereksinimler, kullanıcı hikayeleri",
        "Mimari diyagram ve ER şeması",
        "Proje iskeleti oluşturma",
        "PostgreSQL migration'ları",
        "Config ve environment yönetimi",
        "Kullanıcı kayıt/giriş (JWT + refresh token)",
        "RBAC — admin, member, viewer rolleri",
        "Workspace (çalışma alanı) CRUD",
        "Task (görev) CRUD + durum makinesi (todo → doing → done)",
        "Etiket (label) ve filtreleme",
        "Yorum (comment) sistemi",
        "Dosya eki yükleme (S3/MinIO)",
        "Bildirim sistemi (SSE)",
        "Email bildirimi (background job)",
        "Rate limiting + cache + CORS + CSRF",
        "Audit log — kim ne yaptı?",
        "OpenAPI/Swagger dokümantasyonu",
        "Unit + integration test suite",
        "GitHub Actions CI",
        "Docker Compose ile çalıştırma",
        "Performans benchmark ve optimizasyon",
        "Kubernetes manifest'leri (bonus)",
        "v2 → v3 geçiş senaryosu (bonus)",
    ]
    for i, title in enumerate(b8, 1):
        items.append(entry("08", f"8.{i}", title, "🏆", "Bölüm 8 — Capstone Proje: TaskFlow API"))

    b9 = [
        "Monolith vs mikroservis — ne zaman hangisi?",
        "API Gateway pattern",
        "Event-driven architecture — NATS, Pub/Sub",
        "CQRS temelleri",
        "Multi-tenant mimari",
        "Plugin/extension mimarisi",
        "Feature flag yönetimi",
        "Blue-green ve canary deployment",
        "Chaos engineering temelleri",
        "gRPC + Fiber birlikte kullanım",
        "GraphQL gateway (opsiyonel)",
        "Kod inceleme (code review) kültürü",
        "Teknik borç yönetimi",
        "Performans bütçesi (performance budget)",
        "Güvenlik denetimi (security audit) checklist",
        "Kapasite planlama (capacity planning)",
        "İleri düzey debugging — race, deadlock, memory leak",
        "Go runtime tuning — GC, GOGC, GOMEMLIMIT",
        "Fiber kaynak kodunu okuma rehberi",
        "Açık kaynak katkısı — Fiber'a PR gönderme",
    ]
    for i, title in enumerate(b9, 1):
        items.append(entry("09", f"9.{i}", title, "🏆", "Bölüm 9 — Uzmanlık ve Mimari"))

    ekler = [
        ("A", "Go 1.26.4 sürüm notları özeti"),
        ("B", "Fiber v3 API migration referansı (v2 → v3 tam tablo)"),
        ("C", "Middleware karar ağacı — hangi middleware ne zaman?"),
        ("D", "HTTP durum kodu rehberi (örneklerle)"),
        ("E", "Proje klasör yapısı şablonu (kopyala-yapıştır)"),
        ("F", "`.env` örnek dosyası"),
        ("G", "`docker-compose.yml` şablonu"),
        ("H", "`Makefile` şablonu"),
        ("I", "`.golangci.yml` şablonu"),
        ("J", "GitHub Actions CI şablonu"),
        ("K", "Faydalı kaynaklar ve dokümantasyon linkleri"),
        ("L", "Sık karşılaşılan hatalar ve çözümleri (50+ madde)"),
        ("M", "Terimler sözlüğü (TR/EN) — 100+ terim"),
        ("N", "Postman collection şablonu"),
        ("O", "Mini quiz cevap anahtarı"),
        ("P", "Ödev projeleri listesi (20 küçük proje)"),
    ]
    for letter, title in ekler:
        items.append(entry("ekler", letter, title, "📎", "Ekler"))

    lines = ['"""Bölüm 5–9 ve Ekler (A–P) müfredat listesi — EGITIM.md\'den."""', "", "CURRICULUM_2 = ["]
    for it in items:
        lines.append("    {")
        lines.append(f'        "bolum": "{it["bolum"]}",')
        lines.append(f'        "num": "{it["num"]}",')
        lines.append(f'        "title": {it["title"]!r},')
        lines.append(f'        "level": "{it["level"]}",')
        lines.append(f'        "modul": {it["modul"]!r},')
        lines.append(f'        "slug": "{it["slug"]}",')
        lines.append("    },")
    lines.append("]")
    lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {len(items)} entries to {OUT}")


if __name__ == "__main__":
    main()
