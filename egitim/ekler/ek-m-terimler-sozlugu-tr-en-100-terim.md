# Ek M — Terimler Sözlüğü (TR ↔ EN, 100 Terim)

📎 **Seviye:** Referans | **Ön koşul:** Yok

---

## 1. Bu Nedir?

Go, Fiber, HTTP, veritabanı ve DevOps alanında **100 temel terim** Türkçe açıklama + İngilizce karşılık.

---

## 2. Neden Lazım?

- İngilizce dokümantasyon okurken hızlı referans
- Mülakat ve teknik yazışma tutarlılığı
- Eğitim boyunca karşılaşılan kavramların özeti

---

## 3. 100 Terim Tablosu

| # | EN | TR | Kısa açıklama |
|---|-----|-----|---------------|
| 1 | API | Uygulama Programlama Arayüzü | Yazılımların konuşma sözleşmesi |
| 2 | REST | Temsili Durum Transferi | HTTP tabanlı API stili |
| 3 | Endpoint | Uç nokta | Belirli URL + method kombinasyonu |
| 4 | HTTP | Köprü Metin Aktarım Protokolü | Web iletişim protokolü |
| 5 | JSON | JavaScript Nesne Gösterimi | Veri değişim formatı |
| 6 | JWT | JSON Web Token | İmzalı kimlik token'ı |
| 7 | Middleware | Ara katman yazılımı | İstek/yanıt pipeline'ı |
| 8 | Handler | İşleyici | HTTP isteğini işleyen fonksiyon |
| 9 | Router | Yönlendirici | URL → handler eşlemesi |
| 10 | CRUD | Oluştur/Oku/Güncelle/Sil | Temel veri işlemleri |
| 11 | ORM | Nesne-İlişkisel Eşleme | DB ↔ struct dönüşümü |
| 12 | Migration | Göç / şema versiyonlama | DB şema değişiklik dosyası |
| 13 | Schema | Şema | Veritabanı yapısı tanımı |
| 14 | Index | İndeks | Sorgu hızlandırma yapısı |
| 15 | Foreign Key | Yabancı anahtar | Tablolar arası ilişki |
| 16 | Primary Key | Birincil anahtar | Satır benzersiz kimliği |
| 17 | UUID | Evrensel benzersiz kimlik | 128-bit ID formatı |
| 18 | Transaction | İşlem | Atomik DB operasyon grubu |
| 19 | Connection Pool | Bağlantı havuzu | Yeniden kullanılan DB bağlantıları |
| 20 | Query | Sorgu | Veritabanından veri isteme |
| 21 | RBAC | Rol Tabanlı Erişim Kontrolü | Role göre yetkilendirme |
| 22 | Authentication | Kimlik doğrulama | Sen kimsin? |
| 23 | Authorization | Yetkilendirme | Ne yapabilirsin? |
| 24 | bcrypt | bcrypt | Şifre hash algoritması |
| 25 | CORS | Kaynaklar Arası Paylaşım | Cross-origin izin politikası |
| 26 | CSRF | Siteler Arası İstek Sahteciliği | Cross-site request forgery |
| 27 | XSS | Siteler Arası Betik | Cross-site scripting |
| 28 | SQL Injection | SQL enjeksiyonu | Kötü niyetli SQL |
| 29 | IDOR | Güvensiz doğrudan nesne referansı | Başkasının kaynağına erişim |
| 30 | Rate Limiting | Hız sınırlama | İstek frekansı kontrolü |
| 31 | Cache | Önbellek | Sık veriyi hızlı saklama |
| 32 | Redis | Redis | Bellek içi veri deposu |
| 33 | SSE | Sunucu Gönderimli Olaylar | Server-Sent Events |
| 34 | WebSocket | Web soketi | Çift yönlü gerçek zamanlı kanal |
| 35 | Pub/Sub | Yayınla/Abone ol | Mesaj dağıtım modeli |
| 36 | Queue | Kuyruk | Asenkron iş sırası |
| 37 | Background Job | Arka plan işi | HTTP dışı async görev |
| 38 | Webhook | Web kancası | HTTP callback bildirimi |
| 39 | S3 | Basit Depolama Servisi | Object storage standardı |
| 40 | MinIO | MinIO | S3 uyumlu açık kaynak depolama |
| 41 | Presigned URL | Önceden imzalı URL | Süreli dosya erişim linki |
| 42 | Docker | Docker | Container platformu |
| 43 | Container | Konteyner | İzole çalışma ortamı |
| 44 | Image | İmaj | Container şablonu |
| 45 | Docker Compose | Docker Compose | Çoklu container orkestrasyon |
| 46 | Kubernetes | Kubernetes | Container cluster yönetimi |
| 47 | Pod | Pod | K8s'te en küçük deploy birimi |
| 48 | Deployment | Dağıtım | K8s replica yönetimi |
| 49 | Ingress | Giriş | K8s dış trafik yönlendirme |
| 50 | CI/CD | Sürekli Entegrasyon/Dağıtım | Otomatik build-test-deploy |
| 51 | Pipeline | Boru hattı | CI adımlar zinciri |
| 52 | Lint | Lint | Statik kod analizi |
| 53 | Unit Test | Birim testi | Tek fonksiyon testi |
| 54 | Integration Test | Entegrasyon testi | Bileşenler birlikte test |
| 55 | E2E Test | Uçtan uca test | Tam sistem testi |
| 56 | Coverage | Kapsam | Testin kod oranı |
| 57 | Benchmark | Kıyaslama | Performans ölçümü |
| 58 | Profiling | Profilleme | CPU/bellek analizi |
| 59 | pprof | pprof | Go profil aracı |
| 60 | Race Condition | Yarış durumu | Eşzamanlı erişim hatası |
| 61 | Deadlock | Kilitlenme | Karşılıklı bekleme |
| 62 | Memory Leak | Bellek sızıntısı | Serbest bırakılmayan bellek |
| 63 | Goroutine | Goroutine | Go hafif eşzamanlılık birimi |
| 64 | Channel | Kanal | Goroutine iletişimi |
| 65 | Mutex | Mutex | Karşılıklı dışlama kilidi |
| 66 | Context | Bağlam | İptal/timeout taşıyıcı |
| 67 | GC | Çöp toplayıcı | Garbage collector |
| 68 | GOGC | GOGC | GC tetikleme oranı env |
| 69 | GOMEMLIMIT | GOMEMLIMIT | Bellek soft limit env |
| 70 | Monolith | Monolit | Tek parça uygulama |
| 71 | Microservice | Mikroservis | Küçük bağımsız servis |
| 72 | API Gateway | API ağ geçidi | Tek giriş noktası |
| 73 | BFF | Backend for Frontend | İstemciye özel backend |
| 74 | CQRS | Komut Sorgu Sorumluluk Ayrımı | Read/write model ayrımı |
| 75 | Event Sourcing | Olay kaynaklama | Durum = olay dizisi |
| 76 | Multi-tenant | Çok kiracılı | Tek uygulama çok müşteri |
| 77 | Tenant | Kiracı | Müşteri/organizasyon sınırı |
| 78 | Feature Flag | Özellik bayrağı | Runtime özellik aç/kapa |
| 79 | Blue-Green Deploy | Mavi-yeşil dağıtım | İki ortam anında geçiş |
| 80 | Canary Deploy | Kanarya dağıtımı | Kademeli trafik kaydırma |
| 81 | Chaos Engineering | Kaos mühendisliği | Kontrollü arıza enjeksiyonu |
| 82 | SLA | Hizmet Seviyesi Anlaşması | Uptime/latency taahhüdü |
| 83 | SLO | Hizmet Seviyesi Hedefi | İç performans hedefi |
| 84 | Observability | Gözlemlenebilirlik | Log/metric/trace |
| 85 | Structured Logging | Yapılandırılmış loglama | JSON format log |
| 86 | Audit Log | Denetim kaydı | Kim ne yaptı logu |
| 87 | OpenAPI | OpenAPI | API spesifikasyon standardı |
| 88 | Swagger | Swagger | OpenAPI UI aracı |
| 89 | gRPC | gRPC | Protobuf RPC framework |
| 90 | Protobuf | Protobuf | Binary serileştirme formatı |
| 91 | GraphQL | GraphQL | İstemci tanımlı sorgu dili |
| 92 | NATS | NATS | Mesaj broker |
| 93 | HPA | Yatay Pod Otomatik Ölçekleyici | K8s CPU bazlı scale |
| 94 | Technical Debt | Teknik borç | Ertelenmiş kalite maliyeti |
| 95 | ADR | Mimari Karar Kaydı | Architecture Decision Record |
| 96 | Code Review | Kod incelemesi | Peer review süreci |
| 97 | Idempotent | İdempotent | Tekrar çağrı aynı sonuç |
| 98 | State Machine | Durum makinesi | Geçerli durum geçişleri |
| 99 | Presigned / Immutable | Değişmez | Fiber: buffer kopyalama modu |
| 100 | Capstone | Capstone projesi | Müfredat kapanış projesi |

---

## 4. Dene

Rastgele 10 terim seç; İngilizce tanım yazmadan Türkçe açıkla.

---

## 7. Ödev

Eksik bildiğin 20 terimi flashcard yap.

---

## Sonraki Ek

→ [Ek N — Postman collection şablonu](ek-n-postman-collection-sablonu.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
