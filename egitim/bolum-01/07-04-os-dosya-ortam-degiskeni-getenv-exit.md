# Ders 1.7.4 — `os` — Dosya, Ortam Değişkeni, Getenv, Exit

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.7.3 — time](07-03-time-time-duration-parse-format-sleep-ticker.md)

---

## 1. Bu Nedir?

`os` paketi Go programının **işletim sistemiyle konuşmasını** sağlar: dosya okuma/yazma, ortam değişkenleri, çalışma dizini, process çıkışı.

Günlük hayattan örnek:

> Bilgisayarın dosya dolabı = dosya sistemi.  
> Yapışkan notlar masanın kenarında = ortam değişkenleri (`PORT=3000`).  
> `os.Exit` = "işim bitti, programı kapat" düğmesi.

```
os.Getenv("PORT")     →  ortam değişkeni oku
os.Open("config.txt") →  dosya aç
os.Exit(1)            →  hata koduyla çık
os.Stdout             →  standart çıktı
```

---

## 2. Neden Lazım?

| Senaryo | `os` fonksiyonu |
|---------|----------------|
| `.env` yerine ortam değişkeni | `Getenv`, `LookupEnv` |
| Config dosyası okuma | `ReadFile`, `Open` |
| Log dosyası yazma | `Create`, `OpenFile` |
| Çalışma dizini | `Getwd`, `Chdir` |
| Process sonlandırma | `Exit` |
| Args (flag ile birlikte) | `Args` |

Fiber uygulamasında `os.Getenv("PORT")` ile dinleme portu ayarlanır.

---

## 3. Nasıl Yapılır?

### os.Getenv ve LookupEnv

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	port := os.Getenv("PORT")
	if port == "" {
		port = "3000" // varsayılan
	}
	fmt.Println("Dinleme portu:", port)

	// Değişken var mı kontrol
	deger, varMi := os.LookupEnv("DATABASE_URL")
	if varMi {
		fmt.Println("DB URL bulundu")
	} else {
		fmt.Println("DB URL tanımlı değil")
	}
	_ = deger
}
```

### os.ReadFile ve os.WriteFile

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	// Yaz
	icerik := []byte("Merhaba Go!\n")
	err := os.WriteFile("test.txt", icerik, 0644)
	if err != nil {
		panic(err)
	}

	// Oku
	data, err := os.ReadFile("test.txt")
	if err != nil {
		panic(err)
	}
	fmt.Print(string(data))

	// Temizlik
	os.Remove("test.txt")
}
```

### os.Open — streaming okuma

```go
package main

import (
	"fmt"
	"io"
	"os"
)

func main() {
	f, err := os.Open("config.json")
	if err != nil {
		fmt.Println("Dosya yok:", err)
		return
	}
	defer f.Close()

	data, err := io.ReadAll(f)
	if err != nil {
		panic(err)
	}
	fmt.Println(string(data))
}
```

### os.Create ve os.OpenFile

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	// Sıfırdan oluştur (varsa üzerine yazar)
	f, err := os.Create("log.txt")
	if err != nil {
		panic(err)
	}
	defer f.Close()

	f.WriteString("2026-06-20 INFO sunucu başladı\n")

	// Bayraklarla aç: append modu
	f2, _ := os.OpenFile("log.txt", os.O_APPEND|os.O_WRONLY, 0644)
	defer f2.Close()
	f2.WriteString("2026-06-20 INFO istek alındı\n")
}
```

### os.Mkdir ve os.MkdirAll

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	// Tek dizin
	os.Mkdir("temp", 0755)

	// İç içe dizinler
	err := os.MkdirAll("data/logs/2026", 0755)
	if err != nil {
		panic(err)
	}
	fmt.Println("Dizinler oluşturuldu")

	os.RemoveAll("temp")
	os.RemoveAll("data")
}
```

### os.Getwd ve os.Args

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	wd, _ := os.Getwd()
	fmt.Println("Çalışma dizini:", wd)

	fmt.Println("Program adı:", os.Args[0])
	if len(os.Args) > 1 {
		fmt.Println("Argümanlar:", os.Args[1:])
	}
}
```

### os.Exit — dikkatli kullan

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintln(os.Stderr, "Kullanım: program <dosya>")
		os.Exit(1) // hata kodu
	}
	fmt.Println("Devam ediyor...")
	os.Exit(0) // başarı
}
```

`os.Exit` çağrıldığında `defer` fonksiyonları **çalışmaz** — bu önemli bir tuzak.

---

## 4. Dene

### Adım 1: Ortam değişkeni ile port

`alistirmalar/ders-1-7-4` klasöründe:

```powershell
$env:PORT="8080"
go run main.go
```

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	port := os.Getenv("PORT")
	if port == "" {
		port = "3000"
	}
	fmt.Printf("Sunucu :%s üzerinde başlayacak\n", port)
}
```

### Adım 2: Dosya oku/yaz döngüsü

Geçici dosya oluştur, içine JSON yaz, geri oku, sil.

### Adım 3: Exit kodu testi

`go run main.go` → exit 0; argümansız çalıştır → exit 1. PowerShell'de `$LASTEXITCODE` ile kontrol et.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Dosyayı `Close` etmemek | Kaynak sızıntısı; `defer f.Close()` |
| `Getenv` boş string = yok sanmak | Boş string geçerli değer olabilir; `LookupEnv` kullan |
| `os.Exit` sonrası defer beklemek | `Exit` defer'leri atlar; kritik temizlik öncesinde yap |
| Dosya izinlerini (`0644`) yok saymak | Güvenlik riski; minimum gerekli izin ver |
| Göreli yol ile çalışma dizini karışıklığı | `Getwd` ile kontrol et; `filepath` ile birleştir |

---

## 6. Mini Quiz

**S1:** `os.Getenv("YOK")` ne döndürür?

**S2:** `os.ReadFile` ile `os.Open` + `io.ReadAll` farkı nedir?

**S3:** `os.Exit(1)` çağrıldığında `defer` blokları çalışır mı?

**S4:** `os.MkdirAll` ne zaman `os.Mkdir` yerine kullanılır?

**S5:** `0644` dosya izni ne anlama gelir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Boş string `""` — hata değil.

**C2:** `ReadFile` tek seferde tüm dosyayı okur; `Open` streaming ve büyük dosyalar için.

**C3:** Hayır — `Exit` anında process sonlanır.

**C4:** İç içe dizin yapısı oluştururken (`a/b/c` gibi).

**C5:** Sahip okur+yazar, grup ve diğerleri sadece okur.

</details>

---

## 7. Ödev

**Görev:** Mini config yükleyici yaz:

- `CONFIG_PATH` ortam değişkeninden dosya yolu al (yoksa `config.txt`)
- Dosyayı `os.ReadFile` ile oku
- İçerik boşsa varsayılan `"port=3000"` kullan
- Port değerini parse edip yazdır

**Başarı kriteri:** Dosya yokken, boşken ve dolu iken doğru davranış.

---

## Sonraki Ders

→ [Ders 1.7.5 — `path/filepath` — platform bağımsız yol işlemleri](07-05-path-filepath-platform-bagimsiz-yol-islemleri.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
