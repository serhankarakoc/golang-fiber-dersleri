#!/usr/bin/env python3
"""Eğitim ders dosyalarını EGITIM.md müfredatına göre üretir."""
from __future__ import annotations
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EGITIM = ROOT / "egitim"

SIGNATURE = (
    "\n---\n\n**Serhan KARAKOÇ** · "
    "[GitHub](https://github.com/serhankarakoc) · "
    "[LinkedIn](https://www.linkedin.com/in/serhankarakoc/)\n"
)


def lesson(
    bolum: str,
    filename: str,
    num: str,
    title: str,
    level: str,
    prereq: str,
    sure: str,
    nedir: str,
    neden: str,
    nasil: str,
    dene: str,
    hatalar: list[tuple[str, str]],
    quiz: list[tuple[str, str]],
    odev: str,
    next_file: str | None,
    next_title: str | None,
) -> str:
    hata_tbl = "\n".join(f"| {h} | {c} |" for h, c in hatalar) or "| — | — |"
    quiz_items = "\n".join(f"**S{i}:** {q}" for i, (q, _) in enumerate(quiz, 1))
    quiz_ans = "\n".join(f"**C{i}:** {a}" for i, (_, a) in enumerate(quiz, 1))
    nxt = f"→ [{next_title}]({next_file})" if next_file else "→ Sonraki modül README"
    return f"""# Ders {num} — {title}

{level} **Seviye** | **Süre:** {sure} | **Ön koşul:** {prereq}

## 1. Bu Nedir?

{nedir}

## 2. Neden Lazım?

{neden}

## 3. Nasıl Yapılır?

{nasil}

## 4. Dene

{dene}

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
{hata_tbl}

## 6. Mini Quiz

{quiz_items}

<details>
<summary>Cevap anahtarı</summary>

{quiz_ans}

</details>

## 7. Ödev

{odev}

## Sonraki Ders

{nxt}
{SIGNATURE}"""


def write_lesson(folder: Path, filename: str, content: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / filename
    if path.exists() and path.stat().st_size > 500:
        return  # elle yazılmış dosyayı ezme
    path.write_text(content, encoding="utf-8")
    print(f"  wrote {path.relative_to(ROOT)}")


# ─── BÖLÜM 0 (kalan) ───────────────────────────────────────────────
BOLUM_00 = EGITIM / "bolum-00"

REMAINING_00 = [
    dict(
        filename="09-neden-go.md", num="0.9", title="Neden Go?",
        level="🟢", prereq="Ders 0.1–0.8", sure="~20 dk",
        nedir="**Go** (Golang), Google'ın 2009'da çıkardığı, basit ve hızlı bir programlama dilidir. C benzeri performans, Python benzeri okunabilirlik hedefler.",
        neden="Web API, CLI aracı, mikroservis için endüstride yaygın. Docker, Kubernetes, Terraform Go ile yazıldı. Bu eğitimde backend uzmanlığı hedefliyoruz.",
        nasil="""| Özellik | Go | Python | Node.js |
|---------|-----|--------|---------|
| Tip | Derlenen | Yorumlanan | Yorumlanan |
| Hız | Çok hızlı | Orta | Orta-iyi |
| Eşzamanlılık | Goroutine (gömülü) | async/await | event loop |
| Öğrenme | Basit sözdizimi | Kolay | Kolay |
| Deploy | Tek binary | Runtime gerekir | node gerekir |

Go'nun sloganı: *Don't communicate by sharing memory; share memory by communicating.*""",
        dene="3 dil karşılaştırma tablosunu kendi cümlelerinle `notlarim.txt`'ye yaz. Go'yu neden seçtiğini 5 madde listele.",
        hatalar=[("Go çok zor", "Basit yapısı var; sabırla modül modül gideceğiz"), ("Önce JS öğreneyim", "Bu eğitim doğrudan Go ile")],
        quiz=[("Go derlenen mi?", "Evet"), ("Goroutine ne?", "Hafif eşzamanlı çalışma birimi"), ("Tek binary avantajı?", "Deploy kolay, runtime gerekmez")],
        odev="Go ile yazılmış 3 ünlü projeyi araştır (Docker, K8s, Caddy). Listele.", next_file="10-neden-go-1-26.md", next_title="Ders 0.10",
    ),
    dict(
        filename="10-neden-go-1-26.md", num="0.10", title="Neden Go 1.26.4?",
        level="🟢", prereq="Ders 0.9", sure="~25 dk",
        nedir="**Go 1.26.4**, Go 1.26 serisinin güncel yama sürümüdür. Şubat 2026'da yayınlanan 1.26; performans, dil ve araçlarda büyük adım.",
        neden="Üretimde en güncel runtime ve güvenlik yamalarını kullanmak için 1.26.4 hedefliyoruz.",
        nasil="""### Öne çıkan özellikler ([Release Notes](https://go.dev/doc/go1.26))

1. **`new(expr)`** — `ptr := new(int64(300))` gibi ifade ile pointer
2. **Özyinelemeli generic** — tip kendi kendini constraint'te referans edebilir
3. **`errors.AsType`** — tip güvenli hata ayıklama
4. **Green Tea GC** — varsayılan; %10–40 GC overhead azalması
5. **`go fix`** — otomatik kod modernizasyonu
6. **Post-quantum TLS** — varsayılan güvenli anahtar değişimi
7. **SIMD, goroutine leak profili** — deneysel özellikler""",
        dene="`go version` çıktını not al. 1.26.x değilse Ders 0.13'te güncelleyeceğiz.",
        hatalar=[("1.25 yeter", "1.26.4 özelliklerini kaçırırsın"), ("Patch sürüm önemsiz", "Güvenlik yamaları patch'te gelir")],
        quiz=[("Green Tea GC ne?", "Yeni varsayılan çöp toplayıcı"), ("new(expr) ne kolaylaştırır?", "Opsiyonel pointer alan doldurma"), ("go fix ne yapar?", "Kodu modern Go idiomlarına günceller")],
        odev="go.dev/doc/go1.26 sayfasından 3 özellik seç, kendi cümlelerinle özetle.", next_file="11-neden-fiber-v3.md", next_title="Ders 0.11",
    ),
    dict(
        filename="11-neden-fiber-v3.md", num="0.11", title="Neden Fiber v3?",
        level="🟢", prereq="Ders 0.10", sure="~25 dk",
        nedir="**Fiber v3**, Go için Express.js tarzı web framework'üdür. [fasthttp](https://github.com/valyala/fasthttp) üzerine kurulu; yüksek performanslı HTTP sunucusu yazarsın.",
        neden="net/http'ten hızlı, öğrenmesi kolay API. v3 ile `Ctx` arayüzü, binding, generic helpers, 30+ middleware.",
        nasil="""| Özellik | Açıklama |
|---------|----------|
| Express benzeri | `app.Get()`, `app.Use()`, `c.Next()` |
| Performans | fasthttp tabanlı |
| v3 Ctx | Arayüz; `context.Context` entegrasyonu |
| Binding | `c.Bind()` ile JSON/form/query |
| Middleware | CORS, JWT, cache, rate limit... |

```go
app := fiber.New()
app.Get("/", func(c fiber.Ctx) error {
    return c.SendString("Merhaba")
})
app.Listen(":3000")
```""",
        dene="docs.gofiber.io sitesine gir, Middleware listesine göz at. 5 middleware adı yaz.",
        hatalar=[("Fiber = Go'nun yerine geçer", "Fiber HTTP katmanı; Go dili şart"), ("v2 dokümantasyonu", "v3 whats_new kullan")],
        quiz=[("Fiber ne üzerine?", "fasthttp"), ("c.Bind ne yapar?", "İstek verisini struct'a bağlar"), ("v3'te Ctx tipi?", "interface")],
        odev="Fiber vs net/http: 3 fark yaz.", next_file="12-fiber-v2-v3.md", next_title="Ders 0.12",
    ),
    dict(
        filename="12-fiber-v2-v3.md", num="0.12", title="Fiber v2 → v3 Geçiş Özeti",
        level="🟢", prereq="Ders 0.11", sure="~30 dk",
        nedir="Fiber v3 **major release** — kırılma değişiklikleri var. Eski v2 kodu doğrudan çalışmayabilir.",
        neden="Yeni projede v3 kullanacağız. v2 bilenler için farkları bilmek şart.",
        nasil="""### Önemli değişiklikler

| v2 | v3 |
|----|-----|
| `fiber.Ctx` struct | `fiber.Ctx` **interface** |
| `ListenTLS()` | `Listen()` + `ListenConfig.TLSConfig` |
| `Mount()` | `app.Use()` |
| `Prefork` config | `EnablePrefork` in ListenConfig |
| Handler `func(*fiber.Ctx)` | `func(fiber.Ctx) error` |

### Geçiş aracı

```bash
go install github.com/gofiber/cli/fiber@latest
fiber migrate --to v3
```

Detay: [docs.gofiber.io/whats_new](https://docs.gofiber.io/whats_new)""",
        dene="whats_new sayfasını aç, 'Breaking changes' bölümünden 3 madde not al.",
        hatalar=[("v2 import path aynı", "go.mod'da v3 sürümünü doğrula"), ("Ctx pointer", "v3'te `fiber.Ctx` interface, `*fiber.Ctx` değil")],
        quiz=[("Mount yerine ne?", "app.Use()"), ("Ctx v3'te ne?", "interface"), ("Migrate komutu?", "fiber migrate --to v3")],
        odev="v2'den v3'e 5 değişiklik tablosu oluştur.", next_file="13-ortam-kurulumu.md", next_title="Ders 0.13",
    ),
    dict(
        filename="13-ortam-kurulumu.md", num="0.13", title="Geliştirme Ortamı Kurulumu",
        level="🟢", prereq="Ders 0.2", sure="~45 dk",
        nedir="Go geliştirmek için bilgisayarına **Go derleyicisi**, **editör** ve yardımcı araçlar kurarsın.",
        neden="Kod yazmadan önce araçlar hazır olmalı. Eksik kurulum = ileride saatlerce hata.",
        nasil="""### 1. Go 1.26.4

1. [go.dev/dl](https://go.dev/dl/) → Windows amd64 MSI indir
2. Kur, terminali yeniden aç
3. Doğrula: `go version` → `go1.26.4` veya `go1.26.x`

### 2. VS Code (önerilen)

1. [code.visualstudio.com](https://code.visualstudio.com/) kur
2. Extension: **Go** (Google)
3. `gopls` otomatik kurulur

### 3. Yardımcı araçlar

```powershell
go install golang.org/x/tools/gopls@latest
go install github.com/go-delve/delve/cmd/dlv@latest
go install github.com/air-verse/air@latest
```

| Araç | Ne için? |
|------|----------|
| gopls | Kod tamamlama, hata gösterimi |
| dlv | Debugger (breakpoint) |
| air | Hot reload (kod değişince otomatik yeniden başlat) |

### 4. GoLand (alternatif)

JetBrains IDE — ücretli ama güçlü. Öğrenci lisansı var.""",
        dene="```powershell\ngo version\ngo env GOPATH GOROOT\ngopls version\n```\nÇıktıları kaydet.",
        hatalar=[("PATH'e eklenmedi", "Terminali kapat-aç; MSI PATH ekler"), ("GOPATH karışıklığı", "Go 1.26'da modül modu; GOPATH ikincil")],
        quiz=[("gopls ne?", "Go language server"), ("dlv ne?", "Debugger"), ("air ne?", "Hot reload aracı")],
        odev="Tüm araçları kur, `go version` ekran görüntüsü al.", next_file="14-ilk-go-dosyasi.md", next_title="Ders 0.14",
    ),
    dict(
        filename="14-ilk-go-dosyasi.md", num="0.14", title="İlk Go Dosyası: hello.go",
        level="🟢", prereq="Ders 0.13", sure="~30 dk",
        nedir="İlk Go programın: ekrana yazı basan birkaç satır kod.",
        neden="Derleme ve çalıştırma döngüsünü hissetmek için şart.",
        nasil="""`alistirmalar/hello` klasöründe:

```go
// hello.go — ilk program
package main

import "fmt"

func main() {
    fmt.Println("Merhaba, Go 1.26!")
    fmt.Println("Egitim: Serhan KARAKOC")
}
```

### Çalıştırma

```powershell
cd alistirmalar/hello
go run hello.go
```

### Derleme (exe oluştur)

```powershell
go build -o hello.exe hello.go
./hello.exe
```

| Komut | Ne yapar? |
|-------|-----------|
| `go run` | Derle + çalıştır (geçici) |
| `go build` | .exe üretir |
| `go install` | $GOPATH/bin'e koyar |""",
        dene="hello.go yaz, `go run` ve `go build` dene. İsmini çıktıya ekle.",
        hatalar=[("package main yok", "Çalıştırılabilir dosya package main olmalı"), ("func Main", "main küçük harf")],
        quiz=[("Çalıştırılabilir paket?", "main"), ("go run vs build?", "run geçici, build exe üretir"), ("fmt.Println ne yapar?", "Satır yazdırır")],
        odev="Programı değiştir: adın, bugünün tarihi, eğitim hedefin yazılsın.", next_file="15-proje-iskeleti.md", next_title="Ders 0.15",
    ),
    dict(
        filename="15-proje-iskeleti.md", num="0.15", title="Proje İskeleti ve Klasör Yapısı",
        level="🟢", prereq="Ders 0.14", sure="~35 dk",
        nedir="Profesyonel Go projeleri belirli klasör yapısı kullanır. Dağınık dosya = ileride kabus.",
        neden="TaskFlow API ve tüm eğitim projesi bu yapıda ilerleyecek.",
        nasil="""```
golang-fiber/
├── cmd/
│   └── api/
│       └── main.go          # Giriş noktası
├── internal/                # Dışa kapalı kod
│   ├── handler/
│   ├── service/
│   └── repository/
├── pkg/                     # Paylaşılabilir paketler
├── config/
├── migrations/
├── go.mod
├── go.sum
└── README.md
```

| Klasör | Anlam |
|--------|-------|
| `cmd/` | Çalıştırılabilir uygulamalar |
| `internal/` | Sadece bu modül kullanır |
| `pkg/` | Başkaları import edebilir |
| `config/` | Yapılandırma |

```powershell
cd "C:\\Users\\Pc\\Desktop\\golang fiber"
go mod init github.com/serhankarakoc/golang-fiber
mkdir cmd\\api, internal\\handler, internal\\service, config
```""",
        dene="Klasörleri oluştur, `go mod init` çalıştır, `go.mod` dosyasını aç ve incele.",
        hatalar=[("Her şey main.go'da", "Katmanlara ayır"), ("internal'i pkg sanmak", "internal dışa export edilemez")],
        quiz=[("cmd ne için?", "main/executable"), ("internal farkı?", "Dış import yasak"), ("go mod init ne?", "Modül başlatır")],
        odev="İskeleti oluştur, README'ye klasör açıklaması ekle. Git commit at.",
        next_file="../bolum-01/README.md", next_title="Bölüm 1",
    ),
]
