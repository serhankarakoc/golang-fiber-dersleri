#!/usr/bin/env python3
"""
Ders kalitesini Bölüm 0 standardına yükseltir.
Mevcut içeriği korur; analoji, üretim notları, test kodu, Dene adımları ve quiz ekler.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EGITIM = ROOT / "egitim"
SKIP = {"README.md", "ILERLEME.md"}
MARKER = "<!-- kalite-v2 -->"

# ─── Kategori tespiti ───────────────────────────────────────────

def detect_category(path: str, title: str, content: str) -> str:
    low_path = path.lower()
    for slug, cat in [
        ("sharedstorage", "state"), ("sharedstate", "state"), ("app-state", "state"),
        ("routechain", "route"), ("removeroute", "route"), ("onlisten", "hook"),
        ("acquireclient", "client"), ("bind-", "bind"), ("middleware", "middleware"),
        ("repository", "db"), ("postgres", "db"), ("redis", "db"), ("jwt", "middleware"),
        ("logger", "middleware"), ("cors", "middleware"),
    ]:
        if slug in low_path:
            return cat
    text = (path + " " + title + " " + content).lower()
    rules = [
        ("route", ("route", "routing", "group", "param", "constraint", "chain", "domain", "404", "405", "501", "removeroute", "rebuildtree", "head route")),
        ("hook", ("hook", "onlisten", "onshutdown", "startup", "prefork", "listenconfig")),
        ("ctx", ("ctx", "context", "locals", "cookie", "header", "body", "redirect", "sendstream", "sendfile", "attachment", "overrideparam", "redact", "drop", "fresh", "stale", "vary", "accept", "status", "format")),
        ("bind", ("bind", "binding", "validator", "multipart", "struct-tag", "embedded struct", "custombinder", "syncpool")),
        ("state", ("state", "storage", "shared", "service", "dependson", "oninit", "onstart", "app state")),
        ("client", ("client", "proxy", "retry", "lbclient", "hostclient", "acquireclient", "dialdualstack", "iterator")),
        ("middleware", ("middleware", "logger", "cors", "csrf", "jwt", "auth", "session", "cache", "limiter", "recover", "requestid", "responsetime", "helmet", "compress", "etag", "favicon", "envvar", "pprof", "basicauth", "keyauth", "encryptcookie", "idempotency", "earlydata", "paseto", "casbin", "healthcheck", "monitor", "sse", "adaptor", "circuit", "opentelemetry", "websocket", "socket")),
        ("api", ("rest", "crud", "endpoint", "pagination", "errorhandler", "swagger", "openapi", "hateoas", "envelope", "versiyonlama", "validation hata")),
        ("db", ("sql", "postgres", "redis", "migration", "repository", "transaction", "sqlc", "ent ", "connection pool", "n+1", "soft delete", "index", "pgx", "bcrypt", "argon2", "refresh token", "rbac", "oauth")),
        ("arch", ("clean", "internal", "pkg", "dependency injection", "wire", "fx", "makefile", "air ", "multipart upload", "s3", "minio", "path traversal")),
        ("perf", ("benchmark", "pprof", "syncpool", "simd", "k6", "vegeta", "tls", "mtls", "autotls", "graceful", "prometheus", "grafana", "sentry", "worker pool", "cron", "nats", "goroutine leak")),
        ("deploy", ("docker", "kubernetes", "ci", "github actions", "hpa", "ingress", "12-factor")),
        ("arch9", ("monolith", "mikroservis", "cqrs", "event-driven", "multi-tenant", "chaos", "grpc", "graphql")),
    ]
    for cat, keys in rules:
        if any(k in text for k in keys):
            return cat
    return "fiber"


# ─── Zenginleştirme içerikleri ──────────────────────────────────

ANALOGIES: dict[str, str] = {
    "route": (
        "\nGünlük hayat analojisi:\n\n"
        "> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) "
        "ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. "
        "Yanlış adres → 404; yanlış işlem türü → 405.\n"
    ),
    "hook": (
        "\nGünlük hayat analojisi:\n\n"
        "> Bir mağazanın **açılış/kapanış prosedürü** gibidir: kapıyı açmadan önce kasayı sayarsın (`OnPreStartup`), "
        "müşteri girince ışıkları yakarsın (`OnListen`), kapanışta alarmı kurarsın (`OnShutdown`). "
        "Hook'lar bu prosedürün kod karşılığıdır.\n"
    ),
    "ctx": (
        "\nGünlük hayat analojisi:\n\n"
        "> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, "
        "yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); "
        "aynı tepsi tüm middleware zincirinde el değiştirir.\n"
    ),
    "bind": (
        "\nGünlük hayat analojisi:\n\n"
        "> Banka **formu doldurma** gibidir: isim kutusuna sayı yazamazsın, zorunlu alan boş kalamaz. "
        "Binding, gelen HTTP verisini Go struct'ına otomatik ve kurallı şekilde aktarır; "
        "validator ise form görevlisidir — hatalı girişi geri çevirir.\n"
    ),
    "state": (
        "\nGünlük hayat analojisi:\n\n"
        "> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) "
        "kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; "
        "`SharedStatePrefix` her uygulamanın kutusunu etiketler.\n"
    ),
    "client": (
        "\nGünlük hayat analojisi:\n\n"
        "> Kurye şirketi gibidir: isteği paketler, adresi (URL) okur, zaman aşımında geri döner. "
        "`HostClient` tek adrese, `LBClient` birden fazla sunucuya yük dağıtır — "
        "tıpkı şubeler arası kurye ağı gibi.\n"
    ),
    "middleware": (
        "\nGünlük hayat analojisi:\n\n"
        "> Havaalanı **güvenlik kontrolü** gibidir: her yolcu (istek) X-ray'den (logger) geçer, "
        "bilet kontrol edilir (auth), tehlikeli eşya alınır (CORS/CSRF). "
        "Kontrol sırası yanlışsa ya herkes içeri girer ya da kimse geçemez.\n"
    ),
    "api": (
        "\nGünlük hayat analojisi:\n\n"
        "> Restoran **menüsü ve sipariş sistemi** gibidir: her yemek (kaynak) belirli kodla (`/tasks`) "
        "sipariş edilir; garson tutarlı cevap verir (HTTP status + JSON envelope). "
        "Menü değişince versiyon numarası (`/v1`) güncellenir.\n"
    ),
    "db": (
        "\nGünlük hayat analojisi:\n\n"
        "> Kütüphane **katalog + raflar** gibidir: migration katalog kartını günceller, "
        "repository kitabı raftan alır, transaction \"ya hepsini ödünç ver ya hiçbirini\" kuralını uygular. "
        "SQL injection, katalog yerine rastgele rafa koşmaktır.\n"
    ),
    "arch": (
        "\nGünlük hayat analojisi:\n\n"
        "> İnşaat **kat planı** gibidir: `cmd/` giriş kapısı, `internal/` daireler (dışarıdan erişilemez), "
        "`pkg/` ortak asansör. Her katın görevi bellidir; karışırsa bina çöker.\n"
    ),
    "perf": (
        "\nGünlük hayat analojisi:\n\n"
        "> Sporcu **antrenman günlüğü** gibidir: benchmark tur süresini ölçer, pprof hangi kasın yorulduğunu gösterir, "
        "TLS sertifikası kapıdaki güvenlik kilididir. Ölçmeden hızlandıramazsın.\n"
    ),
    "deploy": (
        "\nGünlük hayat analojisi:\n\n"
        "> Yemek **paket servis** gibidir: Dockerfile tarifi, docker-compose teslimat ekibi, "
        "Kubernetes şube ağı. Aynı yemek (binary) her şubede aynı tarifle üretilmeli.\n"
    ),
    "arch9": (
        "\nGünlük hayat analojisi:\n\n"
        "> Şirket organizasyonu gibidir: monolith tek binada her departman; mikroservis her departman ayrı ofiste. "
        "3 kişilik ekibe 10 ofis açmak (erken mikroservis) verimsizlik yaratır.\n"
    ),
    "fiber": (
        "\nGünlük hayat analojisi:\n\n"
        "> Express hızlı servis restoranı gibidir: sipariş (HTTP isteği) hızla alınır, "
        "mutfak (handler) hazırlar, garson (Fiber) sunar. Go'nun hızı + Express benzeri API = Fiber.\n"
    ),
}

PRODUCTION_TIPS: dict[str, str] = {
    "route": (
        "\n### Üretim ipuçları\n\n"
        "- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.\n"
        "- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.\n"
        "- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.\n"
    ),
    "hook": (
        "\n### Üretim ipuçları\n\n"
        "- `OnShutdown` içinde DB bağlantılarını ve worker'ları kapat; timeout koy.\n"
        "- `Listen` blocking'dir; goroutine içinde ikinci kez çağırma.\n"
        "- Startup banner'ına versiyon ve ortam bilgisi ekle (prod/staging ayırımı).\n"
    ),
    "ctx": (
        "\n### Üretim ipuçları\n\n"
        "- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.\n"
        "- Hassas alanları loglarken `Redact` kullan (token, parola).\n"
        "- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).\n"
    ),
    "bind": (
        "\n### Üretim ipuçları\n\n"
        "- `Bind` hatalarını 422 ile dön; ham Go hata metnini kullanıcıya gösterme.\n"
        "- Büyük body'lerde `BodyLimit` config ile koruma koy.\n"
        "- Struct tag'lerinde `validate:` kurallarını handler'dan önce çalıştır.\n"
    ),
    "state": (
        "\n### Üretim ipuçları\n\n"
        "- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.\n"
        "- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.\n"
        "- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.\n"
    ),
    "client": (
        "\n### Üretim ipuçları\n\n"
        "- Her istekte yeni client oluşturma; `AcquireClient` / pool kullan.\n"
        "- Outbound timeout her zaman tanımla; sonsuz bekleyen goroutine leak yapar.\n"
        "- Retry sadece idempotent isteklerde (GET); POST'ta dikkatli ol.\n"
    ),
    "middleware": (
        "\n### Üretim ipuçları\n\n"
        "- Sıra: `RequestID` → `Logger` → `Recover` → `CORS` → `Auth` → handler.\n"
        "- `/health` ve `/metrics` için auth/rate-limit muafiyeti düşün.\n"
        "- Middleware'de ağır iş yapma; async kuyruğa at.\n"
    ),
    "api": (
        "\n### Üretim ipuçları\n\n"
        "- Tutarlı hata envelope: `{success, error: {code, message}}`.\n"
        "- Pagination'da cursor tercih et; büyük offset'ler DB'yi yorar.\n"
        "- Breaking change → yeni API versiyonu; eskiyi deprecation header ile bildir.\n"
    ),
    "db": (
        "\n### Üretim ipuçları\n\n"
        "- Connection pool `MaxConns` değerini DB limitinin altında tut.\n"
        "- Migration'ları CI'da otomatik çalıştır; prod'da manuel onaylı.\n"
        "- Repository'de ham SQL; iş kuralı service katmanında kalsın.\n"
    ),
    "arch": (
        "\n### Üretim ipuçları\n\n"
        "- `internal/` dışa açılmasın; public API sadece HTTP endpoint.\n"
        "- Config tek yerden (`config.Load()`); magic string dağınıklığını önle.\n"
        "- Makefile ile `run`, `test`, `migrate` komutlarını standartlaştır.\n"
    ),
    "perf": (
        "\n### Üretim ipuçları\n\n"
        "- Benchmark'i CI'da regression eşiğiyle çalıştır.\n"
        "- pprof endpoint'ini prod'da auth arkasına al.\n"
        "- TLS 1.2 minimum; mümkünse 1.3 ve güçlü cipher suite.\n"
    ),
    "deploy": (
        "\n### Üretim ipuçları\n\n"
        "- Multi-stage Docker build; final image distroless/scratch olabilir.\n"
        "- Secret'ları image'a gömme; runtime env veya vault kullan.\n"
        "- Liveness ≠ readiness; DB hazır olmadan trafik alma.\n"
    ),
    "arch9": (
        "\n### Üretim ipuçları\n\n"
        "- Monolith'te modüler paketlerle başla; servis ayrımını ihtiyaç doğunca yap.\n"
        "- Event-driven'da idempotency key zorunlu.\n"
        "- Feature flag ile yeni mimariyi kademeli aç.\n"
    ),
    "fiber": (
        "\n### Üretim ipuçları\n\n"
        "- `fiber.New(fiber.Config{...})` ile `Immutable`, `BodyLimit`, `ErrorHandler` ayarla.\n"
        "- Handler imzası v3: `func(c fiber.Ctx) error` — pointer değil.\n"
        "- `app.Test()` ile sunucu açmadan HTTP testi yaz.\n"
    ),
}

TEST_CODE = '''### HTTP testi (`app.Test`)

Sunucuyu ayağa kaldırmadan handler'ı doğrula:

```go
func TestEndpoint(t *testing.T) {
    app := fiber.New()
    // route tanımını buraya kopyala

    req := httptest.NewRequest(http.MethodGet, "/", nil)
    resp, err := app.Test(req)
    if err != nil {
        t.Fatal(err)
    }
    if resp.StatusCode != http.StatusOK {
        t.Fatalf("beklenen 200, gelen %d", resp.StatusCode)
    }
}
```
'''

QUIZ_EXTRA: dict[str, list[tuple[str, str]]] = {
    "route": [
        ("Route constraint ne zaman devreye girer?", "Handler çalışmadan önce; parametre formatı uymazsa 404/400."),
        ("`RemoveRoute` sonrası ne yapmalısın?", "Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula."),
        ("Fiber v3'te wildcard parametre nasıl tanımlanır?", "`:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy."),
    ],
    "middleware": [
        ("Logger middleware neden en üstte olmalı?", "Tüm isteklerin izini tutar; altta kalırsa erken kesilen istekler loglanmaz."),
        ("`Next()` çağrılmazsa ne olur?", "Handler zinciri kesilir; istek yanıtsız kalabilir."),
        ("Recover middleware olmadan panic ne yapar?", "Tüm process çökebilir; tek istek tüm sunucuyu etkiler."),
    ],
    "db": [
        ("Parametreli sorgu neden şart?", "SQL injection saldırısını önler; kullanıcı girdisi SQL parçası olamaz."),
        ("Repository pattern'in amacı?", "DB erişimini iş kurallarından ayırır; testte mock'lanabilir."),
        ("Transaction ne zaman gerekir?", "Birden fazla yazma atomik olmalıysa (para transferi, sipariş+stok)."),
    ],
}

DEFAULT_QUIZ_EXTRA = [
    ("Bu konuyu üretimde ilk nerede kullanırsın?", "Gerçek API endpoint veya middleware zincirinde; alıştırmada değil."),
    ("Fiber v3 ile v2 arasındaki handler imza farkı?", "v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu."),
    ("Hata ayıklarken ilk bakacağın yer?", "Terminal logu + HTTP status + ilgili middleware çıktısı."),
]

EXTRA_ERRORS: dict[str, list[tuple[str, str]]] = {
    "route": [
        ("Aynı path'e çakışan route tanımlamak", "Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et"),
        ("Constraint regex'i aşırı karmaşık", "Basit constraint + handler içi ek doğrulama"),
    ],
    "middleware": [
        ("Auth'u Logger'dan önce koymak", "Önce RequestID+Logger; auth korunan route grubunda"),
        ("Middleware'de `c.Body()` tüketip handler'a bırakmamak", "Body bir kez okunur; kopyala veya Bind kullan"),
    ],
    "ctx": [
        ("Response yazdıktan sonra header eklemek", "Header'lar body'den önce set edilmeli"),
        ("Locals'a büyük struct koymak", "Sadece ID veya küçük veri; büyük payload service'e git"),
    ],
    "db": [
        ("N+1 sorgu (döngüde tek tek SELECT)", "JOIN veya `WHERE id IN (...)` ile toplu çek"),
        ("Migration dosyasını düzenleyip tekrar çalıştırmak", "Yeni migration ekle; eski dosyayı değiştirme"),
    ],
}

DEFAULT_ERRORS = [
    ("Dokümantasyonu okumadan kopyala-yapıştır", "Önce bu dersin adımlarını uygula, sonra özelleştir"),
    ("Hata mesajını okumadan tekrar dene", "Terminal'deki satır numarası ve stack trace'e git"),
]


def extract_title(content: str) -> str:
    m = re.match(r"# Ders [^\n]+ — (.+)", content)
    return m.group(1).strip() if m else "Konu"


def extract_num(content: str) -> str:
    m = re.match(r"# Ders ([0-9.]+[A-Z]?) —", content)
    return m.group(1) if m else "0.0"


def has_analogy(content: str) -> bool:
    return any(w in content.lower() for w in ("analoji", "günlük hayat", "gunluk hayat", "restoran", "garson", "postane", "havaalanı", "kütüphane"))


def count_quiz(content: str) -> int:
    return len(re.findall(r"\*\*S\d+:", content))


def count_code(content: str) -> int:
    return content.count("```") // 2


def dene_length(content: str) -> int:
    m = re.search(r"## 4\. Dene\n\n(.+?)(?=\n## |\n---|\Z)", content, re.S)
    return len(m.group(1).strip()) if m else 0


def build_dene(num: str, title: str, cat: str) -> str:
    slug = num.replace(".", "-")
    return (
        f"### Adım 1 — Klasör oluştur\n\n"
        f"```powershell\nmkdir alistirmalar/ders-{slug} -Force\ncd alistirmalar/ders-{slug}\ngo mod init ders-{slug}\n"
        f"go get github.com/gofiber/fiber/v3@latest\n```\n\n"
        f"### Adım 2 — Örneği yaz ve çalıştır\n\n"
        f"Bu dersteki **{title}** kodunu `main.go` veya `*_test.go` dosyasına kopyala.\n\n"
        f"```powershell\ngo run .\n# veya test için:\ngo test -v .\n```\n\n"
        f"### Adım 3 — Bilerek boz\n\n"
        f"- Import yolunu yanlış yap veya zorunlu bir config alanını sil.\n"
        f"- Terminal çıktısındaki hata mesajını kopyala; hangi satırda olduğunu not et.\n\n"
        f"### Adım 4 — Düzelt ve özetle\n\n"
        f"Hatayı gider. 3 cümleyle ne öğrendiğini yaz: (1) kavram, (2) hata nedeni, (3) üretimde dikkat edilecek nokta.\n"
    )


def needs_upgrade(content: str, path: str) -> bool:
    if MARKER in content:
        return False
    if "ekler" in path:
        return False
    if "bolum-00" in path:
        return False
    n = len(content.splitlines())
    if has_analogy(content) and n >= 130 and count_quiz(content) >= 5 and count_code(content) >= 2:
        return False
    return True


def upgrade(content: str, path: str) -> str:
    if not needs_upgrade(content, path):
        return content

    title = extract_title(content)
    num = extract_num(content)
    cat = detect_category(path, title, content)

    # 1. Analoji ekle (Bölüm 1)
    if not has_analogy(content):
        analogy = ANALOGIES.get(cat, ANALOGIES["fiber"])
        # İlk --- veya ## 2. öncesi ilk paragraftan sonra
        m = re.search(r"(## 1\. Bu Nedir\?\n\n)(.+?)(\n\n---|\n\n## 2\.)", content, re.S)
        if m:
            block = m.group(2).rstrip()
            if analogy.strip() not in block:
                block = block + analogy
            content = content[: m.start(2)] + block + content[m.end(2) :]

    # 2. Üretim ipuçları + test kodu (Bölüm 3 sonu)
    tips = PRODUCTION_TIPS.get(cat, PRODUCTION_TIPS["fiber"])
    extra_s3 = ""
    if count_code(content) < 2 and "app.Test" not in content:
        extra_s3 = "\n" + TEST_CODE
    if tips.strip() not in content:
        m = re.search(r"(## 3\. Nasıl[^\n]*\n\n)(.+?)(\n\n---\n\n## 4\. Dene)", content, re.S)
        if m and tips.strip() not in m.group(2):
            sec3 = m.group(2).rstrip() + tips + extra_s3
            content = content[: m.start(2)] + sec3 + content[m.end(2) :]

    # 3. Dene genişlet
    if dene_length(content) < 200:
        new_dene = build_dene(num, title, cat)
        content = re.sub(
            r"## 4\. Dene\n\n.+?(?=\n\n---\n\n## 5\.)",
            lambda _m: f"## 4. Dene\n\n{new_dene}",
            content,
            count=1,
            flags=re.S,
        )

    # 4. Hata tablosuna satır ekle
    extra_err = EXTRA_ERRORS.get(cat, DEFAULT_ERRORS)
    for h, c in extra_err:
        if h not in content:
            content = re.sub(
                r"(## 5\. Sık[^\n]*\n\n\| Hata \| Çözüm \|\n\|------\|-------\|\n)",
                rf"\1| {h} | {c} |\n",
                content,
                count=1,
            )

    # 5. Quiz S3-S5
    if count_quiz(content) < 5:
        extra_q = QUIZ_EXTRA.get(cat, DEFAULT_QUIZ_EXTRA)
        # mevcut son S numarasını bul
        existing = count_quiz(content)
        quiz_insert = ""
        ans_insert = ""
        for i, (q, a) in enumerate(extra_q[: 5 - existing], start=existing + 1):
            quiz_insert += f"\n\n**S{i}:** {q}"
            ans_insert += f"\n**C{i}:** {a}"
        if quiz_insert:
            content = re.sub(
                r"(## 6\. Mini Quiz\n\n(?:\*\*S\d+:.*?\n\n)+)",
                lambda m: m.group(1).rstrip() + quiz_insert + "\n\n",
                content,
                count=1,
                flags=re.S,
            )
            content = re.sub(
                r"(<summary>Cevap anahtarı[^<]*</summary>\n\n)(.+?)(\n\n</details>)",
                lambda m: m.group(1) + m.group(2).rstrip() + "\n" + ans_insert + m.group(3),
                content,
                count=1,
                flags=re.S,
            )

    # Marker
    if MARKER not in content:
        content = content.replace(
            "**Serhan KARAKOÇ**",
            f"{MARKER}\n\n**Serhan KARAKOÇ**",
            1,
        )

    return content


def main() -> None:
    upgraded = 0
    for p in sorted(EGITIM.rglob("*.md")):
        if p.name in SKIP:
            continue
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        old = p.read_text(encoding="utf-8")
        if not needs_upgrade(old, rel):
            continue
        new = upgrade(old, rel)
        if new != old:
            p.write_text(new, encoding="utf-8")
            upgraded += 1
    print(f"Yükseltilen ders: {upgraded}")


if __name__ == "__main__":
    main()
