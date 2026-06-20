# Ders 1.3.3 — Boş Arayüz: `any` / `interface{}`

🟡 **Seviye:** Orta  
**Süre:** ~35 dakika  
**Ön koşul:** [Ders 1.3.2 — Arayüz (interface)](03-02-arayuz-interface-go-nun-ortuk-implicit-arayuz-modeli.md)

---

## 1. Bu Nedir?

**Boş arayüz**, hiç metod gerektirmeyen arayüzdür. Go'daki **her tip** otomatik olarak boş arayüzü karşılar.

```go
var x any           // Go 1.18+ — önerilen yazım
var y interface{}   // Eski yazım — hâlâ geçerli, aynı şey
```

İkisi **tamamen eşdeğerdir**. `any` sadece `interface{}` için tanımlanmış bir takma addır:

```go
type any = interface{}
```

Günlük hayattan örnek:

> **Boş arayüz** = "her şeyi kabul eden kutu".  
> Sayı, metin, struct, slice — hepsi sığar.  
> Ama kutudan çıkarırken **ne olduğunu kontrol etmen** gerekir (tip assertion — sonraki ders).

```
any / interface{}  →  metod şartı yok  →  tüm tipler uygun
int, string, User  →  hepsi any'ye atanabilir
```

---

## 2. Neden Lazım?

Boş arayüz şu durumlarda kullanılır:

- **JSON decode** — alan tipi önceden bilinmiyor (`map[string]any`)
- **Generic olmayan** eski kod — farklı tipleri aynı yerde tutma
- **fmt.Println** — `func Println(a ...any)` her şeyi yazdırır
- **Reflection** — `reflect.TypeOf(v any)`

Modern Go'da (1.18+) gerçek **generics** tercih edilir; `any` her yerde kullanmak tip güvenliğini düşürür. Ama JSON, log ve standart kütüphane hâlâ `any` kullanır — bilmek zorundasın.

---

## 3. Nasıl Yapılır?

### Temel kullanım

```go
package main

import "fmt"

func main() {
	var deger any

	deger = 42
	fmt.Println(deger) // 42

	deger = "Merhaba"
	fmt.Println(deger) // Merhaba

	deger = []int{1, 2, 3}
	fmt.Println(deger) // [1 2 3]
}
```

### Fonksiyon parametresi

```go
func Yazdir(v any) {
	fmt.Printf("Tip: %T, Değer: %v\n", v, v)
}

func main() {
	Yazdir(100)
	Yazdir(true)
	Yazdir(struct{ Ad string }{Ad: "Ali"})
}
```

### JSON ile birlikte

```go
package main

import (
	"encoding/json"
	"fmt"
)

func main() {
	ham := `{"ad":"Ayşe","yas":28,"aktif":true}`

	var sonuc map[string]any
	json.Unmarshal([]byte(ham), &sonuc)

	fmt.Println(sonuc["ad"])    // Ayşe
	fmt.Println(sonuc["yas"])   // 28 — ama tip float64! (JSON sayıları)
	fmt.Printf("%T\n", sonuc["yas"]) // float64
}
```

JSON'dan gelen sayılar `float64` olur — bu sık karşılaşılan bir detay.

### Slice of any

```go
kayitlar := []any{
	"metin",
	42,
	true,
	map[string]string{"sehir": "İstanbul"},
}
```

### any'den gerçek tipe geçiş

Boş arayüzden değer almak için **tip assertion** gerekir (Ders 1.3.4):

```go
var v any = "Go"
s := v.(string)       // "Go"
// i := v.(int)       // panic!
s2, ok := v.(string)  // güvenli: s2="Go", ok=true
```

### any vs generics — ne zaman hangisi?

| Durum | Tercih |
|-------|--------|
| JSON, fmt, reflect | `any` (standart kütüphane böyle) |
| Kendi fonksiyonun — tip biliniyor | Generics `[T any]` |
| Gerçekten her tip gelebilir | `any` + type switch |

---

## 4. Dene

### Adım 1: Karışık veri deposu

`alistirmalar/ders-1-3-3` klasöründe:

```go
package main

import "fmt"

func main() {
	veri := map[string]any{
		"urun":  "Laptop",
		"fiyat": 25999.90,
		"stok":  12,
	}

	for anahtar, deger := range veri {
		fmt.Printf("%s → %v (%T)\n", anahtar, deger, deger)
	}
}
```

Her alanın `%T` ile gerçek tipini not et.

### Adım 2: JSON decode

Yukarıdaki JSON örneğini çalıştır. `yas` alanını `int` sanıp `sonuc["yas"] + 1` dene — ne oluyor?

### Adım 3: any → string

```go
var v any = 42
s, ok := v.(string)
fmt.Println(s, ok) // ne yazdırır?
```

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Her yerde `any` kullanmak | Generics veya concrete tip daha güvenli |
| JSON sayısını `int` sanmak | `json.Unmarshal` → `map[string]any` sayıları `float64` yapar |
| Tip assertion yapmadan kullanmak | `any` üzerinde tip-spesifik işlem yapılamaz |
| `interface{}` ile `any` farklı sanmak | Aynı tip; modern kodda `any` yaz |
| nil `any` ile nil concrete karıştırmak | `var a any = (*int)(nil)` — a nil değildir! |

---

## 6. Mini Quiz

**S1:** `any` ile `interface{}` arasındaki ilişki nedir?

**S2:** Neden `json.Unmarshal` sonucu `map[string]any` kullanır?

**S3:** `any` içindeki değeri kullanmadan önce ne yapmalısın?

**S4:** JSON'dan gelen `"yas": 28` değerinin Go'daki tipi nedir?

**S5:** Yeni bir fonksiyon yazıyorsun, parametre `int` veya `float64` olabilir — `any` mi generics mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** `any`, `interface{}` için type alias; tamamen aynı tip.

**C2:** JSON'daki alan tipleri derleme zamanında bilinmez; her şeyi tutabilmek için.

**C3:** Tip assertion (`v.(T)`) veya type switch ile gerçek tipi doğrula.

**C4:** `float64` — JSON number varsayılanı.

**C5:** Generics (`func Sum[T constraints.Integer](a, b T)`) — tip güvenliği korunur.

</details>

---

## 7. Ödev

**Görev:** `PrintDetails(v any)` fonksiyonu yaz:

- Değerin tipini (`%T`) ve içeriğini yazdır
- `string`, `int`, `bool` için ek açıklama satırı ekle (type switch — bir sonraki derste detay, şimdilik if/ assertion ile de olur)
- En az 4 farklı tip ile test et

**Başarı kriteri:** Yanlış tip assertion yapınca panic olmaması için `ok` formunu kullan.

---

## Sonraki Ders

→ [Ders 1.3.4 — Tip assertion: `v, ok := x.(Type)`](03-04-tip-assertion-v-ok-x-type.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
