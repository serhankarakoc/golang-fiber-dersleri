# Ek P — Ödev Projeleri Listesi (20 Küçük Proje)

📎 **Seviye:** Referans | **Ön koşul:** Bölüm 1–4

---

## 1. Bu Nedir?

TaskFlow öncesi veya paralel pratik için **20 küçük Go + Fiber projesi**. Her biri 2–8 saat arası.

---

## 2. Neden Lazım?

- Beceri pekiştirme
- Portfolyo çeşitliliği
- Capstone'a kademeli hazırlık

---

## 3. 20 Proje Listesi

| # | Proje | Süre | Öğrendiğin |
|---|-------|------|------------|
| 1 | **Hello API** | 1s | Fiber kurulum, GET / |
| 2 | **Kişisel bilgi API** | 2s | JSON response, struct |
| 3 | **Yapılacaklar (bellek)** | 2s | CRUD, slice map |
| 4 | **Sayaç API** | 2s | POST increment, mutex |
| 5 | **URL kısaltıcı** | 4s | POST create, GET redirect |
| 6 | **Hava durumu proxy** | 3s | External HTTP client |
| 7 | **Dosya yükleme (lokal)** | 4s | multipart, static serve |
| 8 | **Basit auth (API key)** | 3s | Middleware, header |
| 9 | **SQLite not defteri** | 5s | DB, migration |
| 10 | **Blog API (PostgreSQL)** | 6s | CRUD, pagination |
| 11 | **Kullanıcı kayıt/giriş** | 6s | bcrypt, JWT |
| 12 | **Rate limiter API** | 3s | Redis veya memory limiter |
| 13 | **Webhook alıcı** | 3s | POST body log, signature |
| 14 | **Health + metrics** | 4s | /health, /metrics Prometheus |
| 15 | **Config hot-reload** | 4s | fsnotify, env |
| 16 | **Graceful shutdown** | 2s | SIGTERM, drain |
| 17 | **Test coverage %80** | 4s | table-driven test |
| 18 | **Dockerize API** | 3s | Dockerfile, compose |
| 19 | **CI pipeline** | 3s | GitHub Actions |
| 20 | **Mini TaskFlow** | 8s | Workspace + task (MVP) |

### Proje 20 detay (Capstone öncesi)

```
Mini TaskFlow:
- JWT auth
- 1 workspace
- Task CRUD
- Durum: todo/done
- PostgreSQL + migration
- 5 integration test
```

### Zorluk yolu

```
1–5:   Fiber temel
6–10:  DB + HTTP client
11–15: Auth + middleware + Redis
16–20: Prod hazırlık → Capstone
```

---

## 4. Dene

Listeden bir proje seç; README + test + curl örnekleri ile tamamla.

---

## 5. Değerlendirme kriterleri

- [ ] `go test ./...` geçiyor
- [ ] README: kurulum + API örnekleri
- [ ] `.env.example` var
- [ ] Hata durumları HTTP kodu doğru
- [ ] En az 3 endpoint

---

## 7. Ödev

20 projeden **en az 5**'ini tamamla; GitHub'da `go-fiber-practice` reposu oluştur.

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
