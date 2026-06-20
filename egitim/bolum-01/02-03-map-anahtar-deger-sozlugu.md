# Ders 1.2.3 — map: Anahtar-Değer Sözlüğü

🟢 **Seviye:** Başlangıç  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.2.2 — Slice](02-02-slice-dinamik-liste-append-copy-dilimleme.md)

---

## 1. Bu Nedir?

**map**, anahtar (key) ile değere (value) hızlı erişim sağlayan hash tablosudur.

```go
yaslar := map[string]int{
    "Ali":  25,
    "Ayşe": 30,
}
fmt.Println(yaslar["Ali"]) // 25
```

Anahtar tipi **comparable** olmalı (==, != ile karşılaştırılabilir). Slice, map, func anahtar olamaz.

Günlük hayattan örnek:

> Telefon rehberi düşün.  
> **İsim** = anahtar, **numara** = değer.  
> "Ali'nin numarası ne?" → anında bulursun — tüm listeyi taramana gerek yok.

---

## 2. Neden Lazım?

- Kullanıcı ID → kullanıcı objesi
- HTTP header'ları: `map[string]string`
- Cache, sayaç, gruplama
- JSON object → `map[string]any` veya struct

Fiber handler'ında query param veya config map'leri sık görülür.

---

## 3. Nasıl Yapılır?

### Oluşturma

```go
package main

import "fmt"

func main() {
	// make ile (yazılabilir)
	m1 := make(map[string]int)
	m1["Go"] = 2009

	// Literal
	m2 := map[string]string{
		"host": "localhost",
		"port": "8080",
	}

	// var ile — nil map (YAZILAMAZ)
	var m3 map[string]int
	fmt.Println(m3 == nil) // true
	// m3["x"] = 1 // panic!
}
```

### Okuma, yazma, silme

```go
package main

import "fmt"

func main() {
	puanlar := make(map[string]int)

	puanlar["Ali"] = 85
	puanlar["Ayşe"] = 92

	fmt.Println(puanlar["Ali"]) // 85

	// Olmayan anahtar — zero value döner
	fmt.Println(puanlar["Mehmet"]) // 0 (hata değil!)

	delete(puanlar, "Ali")
	fmt.Println(len(puanlar)) // 1
}
```

### comma ok — anahtar var mı?

```go
package main

import "fmt"

func main() {
	puanlar := map[string]int{"Ali": 85}

	puan, ok := puanlar["Ali"]
	if ok {
		fmt.Println("Ali'nin puanı:", puan)
	}

	_, varMi := puanlar["Mehmet"]
	fmt.Println("Mehmet var mı?", varMi) // false
}
```

### range ile gezme

```go
package main

import "fmt"

func main() {
	config := map[string]string{
		"DB_HOST": "localhost",
		"DB_PORT": "5432",
		"APP_ENV": "dev",
	}

	for anahtar, deger := range config {
		fmt.Printf("%s = %s\n", anahtar, deger)
	}
	// Sıra rastgele — garanti yok
}
```

### Sayaç map

```go
package main

import "fmt"

func main() {
	kelimeSay := make(map[string]int)
	kelimeler := []string{"go", "fiber", "go", "api", "go"}

	for _, k := range kelimeler {
		kelimeSay[k]++
	}
	fmt.Println(kelimeSay) // map[api:1 fiber:1 go:3]
}
```

### map içinde map

```go
package main

import "fmt"

func main() {
	roller := map[string]map[string]bool{
		"admin": {"read": true, "write": true, "delete": true},
		"guest": {"read": true, "write": false},
	}
	fmt.Println(roller["guest"]["write"]) // false
}
```

---

## 4. Dene

### Adım 1: Kelime frekansı

Yukarıdaki sayaç örneğini genişlet; en çok tekrar edeni bul.

### Adım 2: ok ile güvenli okuma

```go
if puan, ok := puanlar["Mehmet"]; ok {
	fmt.Println(puan)
} else {
	fmt.Println("Kullanıcı bulunamadı")
}
```

### Adım 3: nil map panic

```go
var m map[string]int
// m["a"] = 1 // panic — önce make
m = make(map[string]int)
m["a"] = 1 // OK
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| nil map'e yazmak | Panic — önce `make` veya literal. |
| Olmayan anahtarı 0 sanmak | int zero value 0; `ok` ile kontrol et. |
| Map sırasına güvenmek | range sırası rastgele. |
| Slice'ı map anahtarı yapmak | Derleme hatası — comparable değil. |
| Concurrent yazma (ileri) | Map thread-safe değil; `sync.Map` veya mutex. |

---

## 6. Mini Quiz

**S1:** nil map'e yazınca ne olur?

**S2:** Olmayan anahtar okununca int map'te ne döner?

**S3:** Anahtarın varlığını nasıl kontrol edersin?

**S4:** Map elemanları sıralı mı gezilir?

**S5:** `[]int` map anahtarı olabilir mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Panic (assignment to entry in nil map).

**C2:** 0 (zero value) — bu "puan 0" mı "yok mu" ayırt edilemez; `ok` kullan.

**C3:** `deger, ok := m[key]`

**C4:** Hayır — hash map, sıra garantisi yok.

**C5:** Hayır — slice comparable değil.

</details>

---

## 7. Ödev

**Görev:** "Mini Sözlük Uygulaması"

1. `map[string]string` ile EN→TR kelime sözlüğü (en az 5 kelime).
2. `Cevir(sozluk map[string]string, kelime string) (string, bool)` fonksiyonu.
3. Kelime frekans sayacı — bir paragraftaki kelimeleri say.
4. nil map vs `make` farkını kodla göster.

**Başarı kriteri:** comma ok kullanılmış, frekans sayacı çalışıyor, nil map panic dokümante edilmişse ödev tamam.

---

## Sonraki Ders

→ [Ders 1.2.4 — Struct: Alan Etiketleri (tags)](02-04-struct-kendi-tipini-tanimla-alan-etiketleri-tags.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
