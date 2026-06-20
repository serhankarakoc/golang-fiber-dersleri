# Ders 4.1.9 — Makefile — make run, make test, make build

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.1.8

---

## 1. Bu Nedir?

**Makefile**, tekrarlayan geliştirme komutlarını kısa alias'lara bağlar: `make run`, `make test`, `make migrate`.

TaskFlow ekibi aynı komutları kullanır; README'de uzun go/docker komutları yazmaya gerek kalmaz.
Günlük hayat analojisi:

> Kütüphane **katalog + raflar** gibidir: migration katalog kartını günceller, repository kitabı raftan alır, transaction "ya hepsini ödünç ver ya hiçbirini" kuralını uygular. SQL injection, katalog yerine rastgele rafa koşmaktır.


---

## 2. Neden Lazım?

Yeni geliştirici 'nasıl çalıştırırım?' sorusuna tek cevap: `make run`. CI pipeline da aynı hedefleri çağırır — dev ve CI tutarlı kalır.

---

## 3. Nasıl Yapılır?

```makefile
# Makefile
.PHONY: run test build migrate docker-up lint

run:
	go run ./cmd/api

test:
	go test ./... -count=1 -race

build:
	CGO_ENABLED=0 go build -o bin/taskflow ./cmd/api

migrate:
	migrate -path migrations -database "$(DATABASE_URL)" up

docker-up:
	docker compose up -d

lint:
	golangci-lint run ./...

dev: docker-up
	sleep 2
	$(MAKE) migrate
	$(MAKE) run
```
### Üretim ipuçları

- Connection pool `MaxConns` değerini DB limitinin altında tut.
- Migration'ları CI'da otomatik çalıştır; prod'da manuel onaylı.
- Repository'de ham SQL; iş kuralı service katmanında kalsın.

### HTTP testi (`app.Test`)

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


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-1-9 -Force
cd alistirmalar/ders-4-1-9
go mod init ders-4-1-9
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **make run, make test, make build** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

```powershell
go run .
# veya test için:
go test -v .
```

### Adım 3 — Bilerek boz

- Import yolunu yanlış yap veya zorunlu bir config alanını sil.
- Terminal çıktısındaki hata mesajını kopyala; hangi satırda olduğunu not et.

### Adım 4 — Düzelt ve özetle

Hatayı gider. 3 cümleyle ne öğrendiğini yaz: (1) kavram, (2) hata nedeni, (3) üretimde dikkat edilecek nokta.


---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Migration dosyasını düzenleyip tekrar çalıştırmak | Yeni migration ekle; eski dosyayı değiştirme |
| N+1 sorgu (döngüde tek tek SELECT) | JOIN veya `WHERE id IN (...)` ile toplu çek |
| Tab yerine space kullanmak | Makefile'da satır başı TAB zorunlu |
| Windows'ta make yok sanmak | choco install make veya WSL kullan |
| Secret'ı Makefile'a yazmak | DATABASE_URL ortam değişkeninden gelsin |
| .PHONY unutmak | Dosya adı çakışmasını önler |

---

## 6. Mini Quiz

**S1:** .PHONY ne işe yarar?

**S2:** make dev neden faydalı?

**S3:** CI'da Makefile kullanılır mı?

**S4:** Parametreli sorgu neden şart?

**S5:** Repository pattern'in amacı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Hedefin dosya adı olmadığını belirtir
**C2:** Docker + migrate + run tek komutta
**C3:** Evet, tutarlılık için

**C4:** SQL injection saldırısını önler; kullanıcı girdisi SQL parçası olamaz.
**C5:** DB erişimini iş kurallarından ayırır; testte mock'lanabilir.

</details>

---

## 7. Ödev

`make seed` hedefi ekle: test kullanıcıları ve görevler eklesin. `make help` ile tüm hedefleri listele.

---

## Sonraki Ders

→ [Ders 4.1.10 — air](01-10-air-hot-reload-gelistirme.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
