# Bölüm 5 — İleri Seviye Go + Fiber

| # | Ders | Dosya |
|---|------|-------|
| 5.1.1 | Fiber benchmark — `go test -bench` | [05-01-01-fiber-benchmark-go-test-bench.md](05-01-01-fiber-benchmark-go-test-bench.md) |
| 5.1.2 | `pprof` middleware — CPU/memory analizi | [05-01-02-pprof-middleware-cpu-memory-analizi.md](05-01-02-pprof-middleware-cpu-memory-analizi.md) |
| 5.1.3 | Prefork modu (`EnablePrefork`) | [05-01-03-prefork-modu-enableprefork.md](05-01-03-prefork-modu-enableprefork.md) |
| 5.1.4 | SharedState ile prefork-safe durum | [05-01-04-sharedstate-ile-prefork-safe-durum.md](05-01-04-sharedstate-ile-prefork-safe-durum.md) |
| 5.1.5 | `Immutable` config — bellek kopyalama | [05-01-05-immutable-config-bellek-kopyalama.md](05-01-05-immutable-config-bellek-kopyalama.md) |
| 5.1.6 | `sync.Pool` — Fiber'ın dahili kullanımı | [05-01-06-syncpool-fiberin-dahili-kullanimi.md](05-01-06-syncpool-fiberin-dahili-kullanimi.md) |
| 5.1.7 | Buffered streaming — büyük dosya/yanıt | [05-01-07-buffered-streaming-buyuk-dosya-yanit.md](05-01-07-buffered-streaming-buyuk-dosya-yanit.md) |
| 5.1.8 | Connection pooling ve keep-alive | [05-01-08-connection-pooling-ve-keep-alive.md](05-01-08-connection-pooling-ve-keep-alive.md) |
| 5.1.9 | Load testing: `k6`, `vegeta` | [05-01-09-load-testing-k6-vegeta.md](05-01-09-load-testing-k6-vegeta.md) |
| 5.1.10 | Go 1.26 SIMD — vektör işlemleri (deneysel) | [05-01-10-go-126-simd-vektor-islemleri-deneysel.md](05-01-10-go-126-simd-vektor-islemleri-deneysel.md) |
| 5.2.1 | `ListenConfig` — tüm alanlar | [05-02-01-listenconfig-tum-alanlar.md](05-02-01-listenconfig-tum-alanlar.md) |
| 5.2.2 | TLS manuel yapılandırma — `TLSConfig` | [05-02-02-tls-manuel-yapilandirma-tlsconfig.md](05-02-02-tls-manuel-yapilandirma-tlsconfig.md) |
| 5.2.3 | AutoTLS / ACME — Let's Encrypt otomatik sertifika | [05-02-03-autotls-acme-lets-encrypt-otomatik-sertifika.md](05-02-03-autotls-acme-lets-encrypt-otomatik-sertifika.md) |
| 5.2.4 | TLS minimum versiyon (`TLSMinVersion`) | [05-02-04-tls-minimum-versiyon-tlsminversion.md](05-02-04-tls-minimum-versiyon-tlsminversion.md) |
| 5.2.5 | Mutual TLS (mTLS) | [05-02-05-mutual-tls-mtls.md](05-02-05-mutual-tls-mtls.md) |
| 5.2.6 | UNIX socket — `NetworkUnix`, `UnixSocketFileMode` | [05-02-06-unix-socket-networkunix-unixsocketfilemode.md](05-02-06-unix-socket-networkunix-unixsocketfilemode.md) |
| 5.2.7 | TrustedOrigins — `https://*.example.com` | [05-02-07-trustedorigins-https-examplecom.md](05-02-07-trustedorigins-https-examplecom.md) |
| 5.2.8 | Proxy arkasında çalışma — `X-Forwarded-*` | [05-02-08-proxy-arkasinda-calisma-x-forwarded.md](05-02-08-proxy-arkasinda-calisma-x-forwarded.md) |
| 5.2.9 | Graceful shutdown — `ShutdownWithContext`, timeout | [05-02-09-graceful-shutdown-shutdownwithcontext-timeout.md](05-02-09-graceful-shutdown-shutdownwithcontext-timeout.md) |
| 5.2.10 | SendEarlyHints (HTTP 103) | [05-02-10-sendearlyhints-http-103.md](05-02-10-sendearlyhints-http-103.md) |
| 5.3.1 | Yapılandırılmış loglama — `slog` + Fiber logger | [05-03-01-yapilandirilmis-loglama-slog-fiber-logger.md](05-03-01-yapilandirilmis-loglama-slog-fiber-logger.md) |
| 5.3.2 | Log seviyeleri ve correlation ID | [05-03-02-log-seviyeleri-ve-correlation-id.md](05-03-02-log-seviyeleri-ve-correlation-id.md) |
| 5.3.3 | OpenTelemetry — trace, metric, log | [05-03-03-opentelemetry-trace-metric-log.md](05-03-03-opentelemetry-trace-metric-log.md) |
| 5.3.4 | Prometheus metrik endpoint'i | [05-03-04-prometheus-metrik-endpointi.md](05-03-04-prometheus-metrik-endpointi.md) |
| 5.3.5 | Grafana dashboard (temel) | [05-03-05-grafana-dashboard-temel.md](05-03-05-grafana-dashboard-temel.md) |
| 5.3.6 | Dağıtık izleme (distributed tracing) | [05-03-06-dagitik-izleme-distributed-tracing.md](05-03-06-dagitik-izleme-distributed-tracing.md) |
| 5.3.7 | Sentry ile hata raporlama | [05-03-07-sentry-ile-hata-raporlama.md](05-03-07-sentry-ile-hata-raporlama.md) |
| 5.3.8 | Go 1.26 goroutine leak profili | [05-03-08-go-126-goroutine-leak-profili.md](05-03-08-go-126-goroutine-leak-profili.md) |
| 5.4.1 | SSE (Server-Sent Events) — tek yönlü akış | [05-04-01-sse-server-sent-events-tek-yonlu-akis.md](05-04-01-sse-server-sent-events-tek-yonlu-akis.md) |
| 5.4.2 | WebSocket — çift yönlü iletişim | [05-04-02-websocket-cift-yonlu-iletisim.md](05-04-02-websocket-cift-yonlu-iletisim.md) |
| 5.4.3 | Socket.io — event-based iletişim | [05-04-03-socketio-event-based-iletisim.md](05-04-03-socketio-event-based-iletisim.md) |
| 5.4.4 | Chat uygulaması örneği | [05-04-04-chat-uygulamasi-ornegi.md](05-04-04-chat-uygulamasi-ornegi.md) |
| 5.4.5 | Bildirim sistemi örneği | [05-04-05-bildirim-sistemi-ornegi.md](05-04-05-bildirim-sistemi-ornegi.md) |
| 5.5.1 | Goroutine ile basit job | [05-05-01-goroutine-ile-basit-job.md](05-05-01-goroutine-ile-basit-job.md) |
| 5.5.2 | Worker pool pattern | [05-05-02-worker-pool-pattern.md](05-05-02-worker-pool-pattern.md) |
| 5.5.3 | `context` ile job iptali | [05-05-03-context-ile-job-iptali.md](05-05-03-context-ile-job-iptali.md) |
| 5.5.4 | Cron job: `robfig/cron` | [05-05-04-cron-job-robfig-cron.md](05-05-04-cron-job-robfig-cron.md) |
| 5.5.5 | Message queue: NATS / RabbitMQ (giriş) | [05-05-05-message-queue-nats-rabbitmq-giris.md](05-05-05-message-queue-nats-rabbitmq-giris.md) |
| 5.5.6 | Email gönderme job'u örneği | [05-05-06-email-gonderme-jobu-ornegi.md](05-05-06-email-gonderme-jobu-ornegi.md) |

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
