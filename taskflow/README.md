# TaskFlow API — Capstone İskeleti

Bölüm 8 eğitiminin çalışan başlangıç projesi.

## Hızlı başlangıç

```powershell
cd taskflow
copy .env.example .env
make run
```

- Health: http://localhost:3000/api/v1/health
- Version: http://localhost:3000/api/v1/version

## Test

```powershell
make test
```

## Yapı

```
taskflow/
├── cmd/api/main.go       # Giriş noktası
├── internal/
│   ├── config/           # Ortam yapılandırması
│   └── handler/          # HTTP handler'lar
├── Makefile
└── .env.example
```

Ders rehberi: [egitim/bolum-08/](../egitim/bolum-08/)

**Serhan KARAKOÇ**
