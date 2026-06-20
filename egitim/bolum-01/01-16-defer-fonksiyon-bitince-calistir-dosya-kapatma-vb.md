# Ders 1.1.16 — defer — Fonksiyon Bitince Çalıştır

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** [Ders 1.1.15 — Anonim Fonksiyonlar ve Closure](01-15-anonim-fonksiyonlar-ve-closure.md)

---

## 1. Bu Nedir?

**defer**, bir fonksiyonun **return etmeden hemen önce** çalıştırılacak ifadeyi planlar. "Şimdi değil, çıkarken yap" demektir.

```go
func oku() {
    f, _ := os.Open("dosya.txt")
    defer f.Close() // fonksiyon bitince kapat
    // ... dosyayı oku ...
}
```

Günlük hayattan örnek:

> Otel odası düşün.  
> Girişte "çıkarken anahtarı resepsiyona bırak" dersin — hemen bırakmazsın.  
> **defer** = çıkış kapısına yapıştırılmış not: "Gitmeden önce bunu yap."

LIFO sırası: Birden fazla defer varsa **son eklenen önce** çalışır (yığın/stack gibi).

---

## 2. Neden Lazım?

- Dosya, bağlantı, kilit **kapatma** — hata olsa bile
- Mutex unlock
- Trace/log bitişi
- Panic recovery (ileri konu)

Go'da `try/finally` yok — **defer + error return** bu rolü üstlenir.

---

## 3. Nasıl Yapılır?

### Temel defer

```go
package main

import "fmt"

func main() {
	fmt.Println("Başla")
	defer fmt.Println("Defer 1")
	defer fmt.Println("Defer 2")
	fmt.Println("Bitir")
}
// Çıktı:
// Başla
// Bitir
// Defer 2  ← son eklenen önce
// Defer 1
```

### Dosya kapatma kalıbı

```go
package main

import (
	"fmt"
	"os"
)

func dosyaOku(path string) error {
	f, err := os.Open(path)
	if err != nil {
		return err
	}
	defer f.Close() // return veya panic'te de çalışır

	// dosya işlemleri...
	fmt.Println("Dosya açık, okunuyor...")
	return nil
}

func main() {
	_ = dosyaOku("ornek.txt")
}
```

### Defer argümanları — hemen değerlendirilir

```go
package main

import "fmt"

func main() {
	x := 10
	defer fmt.Println("defer x =", x) // x=10 anında yakalanır
	x = 20
	fmt.Println("main x =", x)
}
// main x = 20
// defer x = 10
```

Closure ile güncel değer:

```go
func main() {
	x := 10
	defer func() {
		fmt.Println("defer x =", x) // return anındaki x
	}()
	x = 20
}
// defer x = 20
```

### defer + named return

```go
package main

import "fmt"

func ornek() (sonuc int) {
	defer func() {
		sonuc++ // return değerini defer değiştirebilir
	}()
	return 5
}

func main() {
	fmt.Println(ornek()) // 6
}
```

### Mutex unlock

```go
package main

import (
	"fmt"
	"sync"
)

var mu sync.Mutex
var sayac int

func arttir() {
	mu.Lock()
	defer mu.Unlock()
	sayac++
}

func main() {
	var wg sync.WaitGroup
	for i := 0; i < 100; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			arttir()
		}()
	}
	wg.Wait()
	fmt.Println(sayac) // 100
}
```

---

## 4. Dene

### Adım 1: Sıra deneyi

Üç defer ekle; LIFO sırasını gözlemle.

### Adım 2: Hata yolunda defer

```go
func islem() error {
	defer fmt.Println("Temizlik yapıldı")
	return fmt.Errorf("bir hata")
}
// Hata dönse bile defer çalışır
```

### Adım 3: defer in loop (dikkat!)

```go
for i := 0; i < 3; i++ {
	defer fmt.Println(i) // hepsi fonksiyon sonunda — 2, 1, 0
}
```

Döngüde defer birikir — genelde kaçınılır.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| defer'in hemen çalıştığını sanmak | Fonksiyon return/panic anında çalışır. |
| defer argümanının güncel değeri sanmak | Argümanlar defer **anında** değerlendirilir. |
| Döngü içinde defer kullanmak | Tüm defer'ler fonksiyon sonunda birikir — dosya sızıntısı. |
| defer f.Close() sonrası f kullanmak | Close sonrası okuma hatası — defer sırasına dikkat. |
| defer ile performans (aşırı) | Normal kullanımda ihmal edilebilir; sıkı döngüde inline close. |

---

## 6. Mini Quiz

**S1:** defer ne zaman çalışır?

**S2:** İki defer varsa hangisi önce çalışır?

**S3:** `defer fmt.Println(x)` — x ne zaman değerlendirilir?

**S4:** Fonksiyon hata return etse defer çalışır mı?

**S5:** defer'in Go'daki en yaygın kullanımı nedir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Çevreleyen fonksiyon return veya panic etmeden hemen önce.

**C2:** Son eklenen (LIFO / stack sırası).

**C3:** defer satırı çalıştığı anda (o anki değer).

**C4:** Evet.

**C5:** Kaynak temizliği (dosya kapatma, mutex unlock, bağlantı kapatma).

</details>

---

## 7. Ödev

**Görev:** "Güvenli Kaynak Yöneticisi"

1. `calistir()` fonksiyonu: üç defer ile "Adım 1/2/3 temizlik" yazdır; sırayı gözlemle.
2. Sahte dosya struct'ı (`type Dosya struct { Ad string }`) + `Kapat()` metodu — defer ile kapat.
3. defer anında vs closure defer farkını gösteren iki örnek yaz.
4. Döngüde defer yapmanın neden tehlikeli olduğunu 2 cümleyle açıkla.

**Başarı kriteri:** LIFO sırası doğru gösterilmiş, dosya defer örneği var, anında vs closure farkı kodlanmışsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.2.1 — Diziler (array) — Sabit Boyut](02-01-diziler-array-sabit-boyut.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
