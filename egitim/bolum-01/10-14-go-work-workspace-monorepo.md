# Ders 1.10.14 — go work — workspace (monorepo)

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Modül:** Modül 1.10 — Test, Araçlar ve Modernizasyon

---

## 1. Bu Nedir?

**Go workspace** (`go work`), birden fazla Go modülünü **aynı geliştirme ortamında** birlikte düzenlemeni sağlar. Monorepo veya çoklu modül projelerinde `replace` hack'ine gerek kalmadan local modüller birbirini görür.

```bash
go work init ./api ./worker ./shared
go work use ./cli
go work sync
```

Oluşan `go.work` dosyası:

```
go 1.25.0

use (
    ./api
    ./worker
    ./shared
)
```

`go build`, `go test`, `go run` workspace kökünden tüm `use` modüllerine uygulanır.

Analoji: Her modül ayrı **daire** (go.mod); workspace **apartman yönetimi** — komşular birbirinin kapısını (import path) local'de açık tutar.

---

## 2. Neden Lazım?

- **Microservice + shared lib**: `shared` değişince `api`'yi publish etmeden test edersin.
- **replace yerine temiz akış**: go.mod'a geçici `replace ../shared` yazmazsın.
- **Tek komutla CI**: `go test ./...` workspace root'tan tüm modülleri tarar.

Fiber monorepo'sunda (api, worker, pkg/auth) workspace yaygın kalıptır.

---

## 3. Nasıl Yapılır?

### Dizin yapısı

```
monorepo/
├── go.work
├── shared/
│   ├── go.mod          # module example.com/shared
│   └── greet/greet.go
└── api/
    ├── go.mod          # module example.com/api
    └── main.go
```

### shared/greet/greet.go

```go
package greet

func Merhaba(ad string) string {
    return "Merhaba, " + ad
}
```

### api/main.go

```go
package main

import (
    "fmt"
    "example.com/shared/greet"
)

func main() {
    fmt.Println(greet.Merhaba("Go"))
}
```

### Workspace kurulumu

```bash
cd monorepo/shared && go mod init example.com/shared
cd ../api && go mod init example.com/api
cd .. && go work init ./shared ./api
cd api && go get example.com/shared@v0.0.0
go work sync
go run ./api/
```

Local geliştirmede workspace, `shared`'daki değişikliği anında `api`'ye yansıtır.

### go.work vs go.mod replace

| | `go.work` | `replace` in go.mod |
|---|-----------|---------------------|
| Commit | Genelde `.gitignore` (kişisel) veya ekip kararı | Modül dosyasında kalıcı risk |
| Amaç | Local multi-module dev | Geçici/fork yönlendirme |
| Publish | go.mod temiz kalır | Yanlışlıkla publish edilebilir |

### .gitignore önerisi

Ekip publish edilen modüllerde `go.work` kişisel tutulabilir; monorepo'da commit de edilir — proje politikasına bağlı.
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

1. İki modüllü minimal monorepo oluştur (`shared` + `api`).
2. `go work init` ile workspace kur; `go run ./api/` doğrula.
3. `shared` içinde string değiştir; `api` yeniden derlemeden sonucu gör.
4. `go work use -drop ./shared` ile modül çıkar; build hatasını gözlemle.
5. `go work sync` ile go.mod/go.sum tutarlılığını kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| go.work commit etmeden ekip kayması | Herkes farklı replace | Monorepo'da go.work versiyonla |
| Module path uyumsuzluğu | import çözülmez | go.mod module path'leri tutarlı |
| Workspace dışında build | Eski versiyon çekilir | README'de `go work` talimatı |
| go.work + vendor karışımı | Karmaşık | Tek strateji seç |
| use path yanlış | Modül bulunamaz | Göreli `./modul` path |

---

## 6. Mini Quiz

**S1:** `go work init` ne oluşturur?  
**S2:** Workspace'in replace'e avantajı nedir?  
**S3:** `go work sync` ne yapar?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `go.work` dosyası — birlikte geliştirilecek modül listesi (`use`).  
**C2:** go.mod'u kirletmeden local modül geliştirme; publish riski azalır.  
**C3:** Workspace modüllerinin go.mod bağımlılıklarını senkronize eder.

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

- Üç modüllü workspace (shared, api, cli) kur; cli shared'ı import etsin.
- Bir modülde test yaz; workspace root'tan `go test ./...` çalıştır.
- go.work'un commit edilip edilmeyeceğine dair kısa karar notu yaz.
- Commit mesajı: `ders 1.10.14: go work monorepo ornegi`

---

## Sonraki Ders

→ [Ders 1.11.1 — Functional options pattern](11-01-functional-options-pattern.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
