# Ders 1.4.2 — Özyinelemeli Generic Tipler — Kendi Kendine Referans Veren Constraint

🟡 **Seviye:** Orta  
**Süre:** ~40 dakika  
**Ön koşul:** [Ders 1.4.1 — `new(expr)`](04-01-new-expr-ifade-ile-pointer-olusturma-go-1-26.md)

---

## 1. Bu Nedir?

Go 1.26 ile **generic tip constraint'leri kendi kendine referans verebilir**. Yani bir arayüz, tanımlandığı tip parametresine geri bakabilir.

```go
// Go 1.26 — artık derlenir
type Adder[A Adder[A]] interface {
	Add(other A) A
}
```

Bu, "A tipi kendi türünden bir argüman alan ve yine kendi türünü döndüren `Add` metoduna sahip olmalı" der.

Go 1.25 ve öncesinde bu **derleme hatası** verirdi:

```
invalid recursive type: Adder refers to itself
```

Günlük hayattan örnek:

> **Özyinelemeli constraint** = "Bu işi sadece kendi türünle yapabilirsin" kuralı.  
> Elma + elma = elma. Armut karıştırılamaz.  
> Metod imzası `Add(A) A` — hem girdi hem çıktı aynı concrete tip.

```
Adder[A Adder[A]]  →  A, Adder constraint'ini karşılamalı
                     →  Add(A) A metodu şart
```

---

## 2. Neden Lazım?

Önceki Go sürümlerinde şu pattern'ler **imkansızdı**:

- "Kendi türüyle karşılaştırılabilir" tipler (`Ordered[T]`)
- "Kendi türünden çocukları olan" ağaç düğümleri
- Fluent API: `Builder` metodları `*Builder` döndürür
- CRDT / AST gibi homojen recursive yapılar

Go 1.26 bu kısıtlamayı kaldırır. Resmi release notes'taki `Adder` örneği:

```go
type Adder[A Adder[A]] interface {
	Add(A) A
}

func algo[A Adder[A]](x, y A) A {
	return x.Add(y)
}
```

---

## 3. Nasıl Yapılır?

### Resmi Adder örneği — tam kod

```go
package main

import "fmt"

type Adder[A Adder[A]] interface {
	Add(other A) A
}

type Sayi int

func (s Sayi) Add(other Sayi) Sayi {
	return s + other
}

func algo[A Adder[A]](x, y A) A {
	return x.Add(y)
}

func main() {
	sonuc := algo(Sayi(10), Sayi(25))
	fmt.Println(sonuc) // 35
}
```

### Ordered — karşılaştırılabilir tipler

```go
type Ordered[T Ordered[T]] interface {
	Less(other T) bool
}

type Skor int

func (s Skor) Less(other Skor) bool {
	return s < other
}

func Min[T Ordered[T]](a, b T) T {
	if a.Less(b) {
		return a
	}
	return b
}

func main() {
	fmt.Println(Min(Skor(85), Skor(92))) // 85
}
```

### Ağaç düğümü — recursive yapı

```go
type Node[N Node[N]] interface {
	Merge(other N) N
	Children() []N
}

type ASTNode struct {
	Tag      string
	Children []ASTNode
}

func (n ASTNode) Merge(other ASTNode) ASTNode {
	return ASTNode{Tag: n.Tag + "+" + other.Tag}
}

func (n ASTNode) Children() []ASTNode {
	return n.Children
}

func Walk[N Node[N]](n N, visit func(N)) {
	visit(n)
	for _, child := range n.Children() {
		Walk(child, visit)
	}
}
```

### Generic container ile birlikte

```go
type Tree[T Ordered[T]] struct {
	root T
}

func (t *Tree[T]) Insert(v T) {
	if v.Less(t.root) {
		// sola ekle — basitleştirilmiş
	}
}
```

Constraint hem kendi kendine referans verir hem başka constraint'lerle birleşir.

### Go 1.25 vs Go 1.26

| Go 1.25 | Go 1.26 |
|---------|---------|
| `type Adder[A Adder[A]]` → hata | Derlenir |
| `any` + type assertion workaround | Tip güvenli constraint |
| Spec kuralları karmaşık | Spec sadeleşti |

---

## 4. Dene

### Adım 1: Sayi toplama

`alistirmalar/ders-1-4-2` klasöründe resmi `Adder` + `Sayi` örneğini çalıştır.

### Adım 2: String birleştirme

```go
type Metin string

func (m Metin) Add(other Metin) Metin {
	return m + " " + other
}

func main() {
	fmt.Println(algo(Metin("Go"), Metin("1.26")))
}
```

### Adım 3: Min fonksiyonu

`Skor` tipi ile `Min` fonksiyonunu test et — küçük olanı döndürmeli.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| Go 1.25'te denemek | Özyinelemeli constraint Go 1.26 özelliği |
| Metod imzasının uymaması | `Add(A) A` — parametre ve dönüş aynı concrete tip olmalı |
| Her yerde recursive constraint kullanmak | Çoğu kod için basit constraint yeterli |
| `Adder[A]` ile `Adder[A Adder[A]]` karıştırmak | İkinci form self-reference içerir |
| Pointer receiver tutarsızlığı | Metod seti constraint ile eşleşmeli |

---

## 6. Mini Quiz

**S1:** Go 1.26'da özyinelemeli generic tip ne anlama gelir?

**S2:** `type Adder[A Adder[A]] interface` satırındaki `Adder[A]` neyi ifade eder?

**S3:** `algo[A Adder[A]]` fonksiyonu ne garanti eder?

**S4:** Go 1.25'te bu pattern neden derlenmezdi?

**S5:** `Ordered[T Ordered[T]]` tipik kullanım alanı nedir?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Generic constraint'in kendi tip parametresine referans verebilmesi.

**C2:** A tipinin Adder constraint'ini karşılaması şartı — self-referential kısıt.

**C3:** x ve y aynı concrete tip; x.Add(y) çağrılabilir ve A döner.

**C4:** Spec, generic tipin kendi type parameter list'inde kendine referans vermesini yasaklıyordu.

**C5:** Karşılaştırma/sıralama — tip kendi türüyle Less(other T) bool implement etmeli.

</details>

---

## 7. Ödev

**Görev:** `Combiner[C Combiner[C]]` arayüzü tanımla:

```go
type Combiner[C Combiner[C]] interface {
	Combine(other C) C
}
```

- `Fiyat` struct'ı (int64 kuruş) implement etsin — toplama yapsın
- `Etiket` struct'ı (string) implement etsin — birleştirme yapsın
- Generic `MergeAll[C Combiner[C]](items []C) C` fonksiyonu yaz

**Başarı kriteri:** Her iki concrete tip ile `MergeAll` çalışsın; tip güvenliği korunsun.

---

## Sonraki Ders

→ [Ders 1.4.3 — `errors.AsType` — tip güvenli hata ayıklama](04-03-errors-astype-tip-guvenli-hata-ayiklama.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
