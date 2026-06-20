# Ders 1.11.9 — CGO temelleri — Go + C (giriş seviyesi)

🔴 **Seviye:** İleri  
**Süre:** ~45 dakika  
**Modül:** Modül 1.11 — İleri Go Desenleri

---

## 1. Bu Nedir?

**Cgo**, Go kodunun **C kodunu çağırmasına** izin verir. Dosyada özel yorum bloğu ve `import "C"` kullanılır; Go toolchain C derleyicisi (gcc, clang) ile birlikte çalışır.

```go
/*
#include <stdio.h>
#include <stdlib.h>

void merhaba() {
    printf("C'den merhaba\n");
}
*/
import "C"

func main() {
    C.merhaba()
}
```

```bash
go build   # arka planda C derlemesi yapilir
```

Analoji: Go evinin **kapı komşusu C** — ortak duvar (bellek/FFI) üzerinden konuşursun; dil kuralları farklı, dikkat gerekir.

---

## 2. Neden Lazım?

**Ne zaman:**

- Mevcut C/C++ kütüphanesi (OpenSSL, SQLite C API, sistem SDK)
- OS seviyesi API henüz Go'da yok
- Performans kritik küçük C kernel (nadir)

**Ne zaman değil:**

- Saf Go alternatifi varsa (`database/sql`, `crypto/*`)
- Cross-compile kolaylığı önemliyse (cgo `CGO_ENABLED=0` ile kapanır)
- Fiber HTTP servisi gibi tipik backend — **cgo gereksiz**

Cgo maliyeti: yavaş build, GC ile C bellek etkileşimi, taşınabilirlik kaybı.

---

## 3. Nasıl Yapılır?

### Basit C fonksiyonu

```go
// cgo/merhaba.go
package main

/*
#include <stdio.h>
void yaz(const char* s) {
    printf("%s\n", s);
}
*/
import "C"
import "unsafe"

func main() {
    msg := C.CString("Go -> C")
    defer C.free(unsafe.Pointer(msg))
    C.yaz(msg)
}
```

`C.CString` heap'te C string allocate eder — **`defer C.free` zorunlu** (memory leak).

### C'den int döndürme

```go
/*
int topla(int a, int b) { return a + b; }
*/
import "C"

func ToplaGo(a, b int) int {
    return int(C.topla(C.int(a), C.int(b)))
}
```

### //export — Go'yu C'ye açma

```go
/*
#include <stdint.h>
*/
import "C"

//export Carp
func Carp(a, b C.int) C.int {
    return a * b
}
func main() {}
```

```bash
go build -buildmode=c-shared -o libcalc.so
```

C tarafından `Carp` çağrılabilir — ileri konu.

### CGO_ENABLED ve cross-compile

```bash
CGO_ENABLED=0 go build   # saf Go, cgo yok
CGO_ENABLED=1 go build   # C derleyici gerekir
```

Docker/static binary için genelde `CGO_ENABLED=0` tercih edilir.

### Güvenli sınır

| Yap | Yapma |
|-----|-------|
| `C.CString` + `defer C.free` | C pointer'ı Go'da uzun sakla |
| Minimal C shim | Büyük C++ template header |
| Pure Go alternatifini ara | Her şeyi cgo ile |
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

1. `cgo-demo` modülünde yukarıdaki `yaz` örneğini derle ve çalıştır.
2. `ToplaGo(3, 4)` sonucunu test et.
3. `C.CString` without `free` — leak'i `go test`/profil ile konsept olarak tartış (kısa ömürlü programda fark edilmez).
4. `CGO_ENABLED=0` ile build dene; cgo dosyası varsa hata alırsın — not al.
5. Aynı işi saf Go ile yaz; build süresi farkını gözlemle.

---

## 5. Sık Yapılan Hatalar

| Hata | Neden yanlış | Doğru yaklaşım |
|------|--------------|----------------|
| C.free unutmak | Memory leak | Her CString için defer free |
| Go pointer'ı C'ye uzun süre | GC hareket ettirir | cgo kurallarına uy |
| Windows'ta gcc yok | Build fail | MinGW veya WSL |
| cgo her yerde | Build/deploy cehennem | Son çare |
| C++ header doğrudan | cgo C odaklı | C wrapper yaz |

---

## 6. Mini Quiz

**S1:** cgo hangi import ile aktif olur?  
**S2:** `C.CString` sonrası neden `C.free` gerekir?  
**S3:** Fiber API projesinde cgo tipik mi?

**S4:** Route constraint ne zaman devreye girer?

**S5:** `RemoveRoute` sonrası ne yapmalısın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** `import "C"` — hemen üstünde C kod/yorum bloğu.  
**C2:** C heap'te allocate edilir; Go GC yönetmez.  
**C3:** Hayır; saf Go yeterli; cgo opsiyonel/ nadir.

**C4:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C5:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.

</details>

---

## 7. Ödev

- C'de `int fact(int n)` yaz; Go'dan factorial hesapla.
- cgo kullanan ve kullanmayan build süresini karşılaştır (kaba).
- "Projemde cgo gerekir mi?" karar ağacı (5 soru) yaz.
- Commit mesajı: `ders 1.11.9: cgo giris ornegi`

---

## Sonraki Ders

→ [Bölüm 2 — Ders 2.1.1 — Fiber nedir? fasthttp vs net/http](../bolum-02/01-01-fiber-nedir-fasthttp-vs-net-http.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
