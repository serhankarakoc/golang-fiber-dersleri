# Ders 4.1.4 — internal/ — dışa kapalı paketler

🟡 **Seviye:** Orta  
**Süre:** 25 dk  
**Ön koşul:** 4.1.3

---

## 1. Bu Nedir?

Go'da `internal/` klasörü, **yalnızca aynı modül ağacı içinden** import edilebilen paketler barındırır.

**Benzetme:** Şirket içi telefon rehberi — dışarıdan arayan numarayı bulamaz.

```
taskflow/internal/handler/  → sadece taskflow modülü import eder
taskflow/pkg/response/      → dış projeler de import edebilir
```

Go derleyicisi `internal` segmentini görünce import yolunu kısıtlar; bu bir **dil kuralıdır**.
Günlük hayat analojisi:

> Apartmanın **ortak depo odası** gibidir: her daire (process) aynı anahtarla (prefix) kutuya erişir. Prefix olmadan komşunun eşyasıyla karışırsın; `SharedStatePrefix` her uygulamanın kutusunu etiketler.


---

## 2. Neden Lazım?

TaskFlow'un handler ve repository kodunu dışarı açarsan API sözleşmesi olmadan başka projeler bağımlı olur. `internal/` ile uygulama çekirdeğini korursun; paylaşılacak minimum kod `pkg/` altında kalır.

---

## 3. Nasıl Yapılır?

```go
// internal/service/task_service.go
package service

import "github.com/you/taskflow/internal/repository"

type TaskService struct { repo repository.TaskRepository }

func NewTaskService(r repository.TaskRepository) *TaskService {
    return &TaskService{repo: r}
}
```

Dış modülden import **derleme hatası** verir:
```go
import "github.com/you/taskflow/internal/service" // not allowed
```

Paylaşılacak kod `pkg/response` altında:
```go
package response

type Envelope struct {
    Success bool        `json:"success"`
    Data    interface{} `json:"data,omitempty"`
}
```
### Üretim ipuçları

- Prefork modunda process-local map yeterli değil; `SharedState` veya Redis kullan.
- Prefix'e ortam adı ekle: `taskflow:prod:` vs `taskflow:staging:`.
- Service lifecycle: `OnInit` → bağlantı, `OnStop` → temiz kapanış.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-4-1-4 -Force
cd alistirmalar/ders-4-1-4
go mod init ders-4-1-4
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **dışa kapalı paketler** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Hata mesajını okumadan tekrar dene | Terminal'deki satır numarası ve stack trace'e git |
| Dokümantasyonu okumadan kopyala-yapıştır | Önce bu dersin adımlarını uygula, sonra özelleştir |
| Tüm kodu pkg/ altına koymak | Uygulama çekirdeği internal/, paylaşılan API pkg/ |
| internal/ ismini yanlış yerde kullanmak | Yol .../internal/... şeklinde olmalı |
| internal'da gereksiz export | Export edilen fonksiyonları bilinçli seç |
| Testlerin internal'a erişemeyeceğini sanmak | Aynı modül içi testler erişir |

---

## 6. Mini Quiz

**S1:** internal/ paketini kim import edebilir?

**S2:** pkg/ ile internal/ farkı?

**S3:** Bu kuralı kim uygular?

**S4:** Bu konuyu üretimde ilk nerede kullanırsın?

**S5:** Fiber v3 ile v2 arasındaki handler imza farkı?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Yalnızca aynı modül ağacındaki paketler
**C2:** pkg dışa açık; internal modül içine kapalı
**C3:** Go derleyicisi build zamanında

**C4:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.
**C5:** v3: `func(c fiber.Ctx) error`; v2 pointer kullanıyordu.

</details>

---

## 7. Ödev

TaskFlow'da `internal/auth` oluştur; JWT doğrulama burada kalsın. README'de hangi paketin neden dışarı açık olduğunu açıkla.

---

## Sonraki Ders

→ [Ders 4.1.5 — pkg/](01-05-pkg-paylasilabilir-paketler.md)

---

<!-- kalite-v2 -->
<!-- kalite-v3 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
