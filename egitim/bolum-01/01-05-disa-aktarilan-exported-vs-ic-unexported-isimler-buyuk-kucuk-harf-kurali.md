# Ders 1.1.5 — Exported vs Unexported — Büyük/Küçük Harf Kuralı

🟢 **Seviye:** Başlangıç  
**Süre:** ~25 dakika  
**Ön koşul:** [Ders 1.1.4 — Paketler, import, main](01-04-paketler-import-main-paketi-package-isimlendirme.md)

---

## 1. Bu Nedir?

Go'da bir ismin **paket dışından görünüp görünmemesi**, sadece **ilk harfin büyük mü küçük mü** olduğuyla belirlenir. Bu, Go'nun erişim kontrol sisteminin tamamıdır — `public`, `private` anahtar kelimesi yoktur.

Günlük hayattan örnek:

> Bir ofis düşün.  
> **Exported (büyük harf)** = resepsiyondaki isim levhası — dışarıdan gelen herkes görür (`GetUser`).  
> **Unexported (küyük harf)** = sadece iç odadaki çalışanların bildiği nickname (`getUser`, `dbConn`).

```
GetBalance   →  Exported  (dışarıdan çağrılabilir)
getBalance   →  Unexported (sadece aynı paket içi)
User         →  Exported struct
userCache    →  Unexported değişken
```

### Kural (tek cümle)

> **İlk harf büyükse exported; küçükse unexported.**

Bu kural **fonksiyon, değişken, struct, alan, sabit, tip** için geçerlidir.

---

## 2. Neden Lazım?

API ve kütüphane yazarken hangi fonksiyonların dış dünyaya açık olacağını bilmen gerekir. Fiber handler'larında `handler.GetUser` exported olur; veritabanı bağlantı detayı `db.pool` unexported kalır.

Go'nun felsefesi: **Az yüzey, net sınır.** Dışarıya sadece gerekli olanı aç; iç detayı gizle. Bu sayede paket içi refactor dış kodu kırmaz.

---

## 3. Nasıl Yapılır?

### Proje kurulumu

```powershell
mkdir C:\Users\Pc\Desktop\export-dersi
cd C:\Users\Pc\Desktop\export-dersi
go mod init egitim/export-dersi
mkdir banka
```

### banka/hesap.go — karışık exported/unexported

```go
package banka

// Hesap exported struct — dışarıdan oluşturulabilir.
type Hesap struct {
	Sahip string  // exported alan
	bakiye int    // unexported alan — dışarıdan okunamaz/yazılamaz
}

// YeniHesap exported constructor.
func YeniHesap(sahip string, baslangic int) *Hesap {
	return &Hesap{
		Sahip:  sahip,
		bakiye: baslangic,
	}
}

// Bakiye exported getter — bakiyeye kontrollü erişim.
func (h *Hesap) Bakiye() int {
	return h.bakiye
}

// ParaYatir exported method.
func (h *Hesap) ParaYatir(tutar int) {
	if tutar > 0 {
		h.bakiye += tutar
	}
}

// paraCek unexported — sadece paket içi kullanım için.
func (h *Hesap) paraCek(tutar int) bool {
	if tutar <= 0 || tutar > h.bakiye {
		return false
	}
	h.bakiye -= tutar
	return true
}

// Transfer exported — paraCek'i içeriden kullanır.
func (h *Hesap) Transfer(hedef *Hesap, tutar int) bool {
	if !h.paraCek(tutar) {
		return false
	}
	hedef.ParaYatir(tutar)
	return true
}
```

### main.go — dışarıdan erişim

```go
package main

import (
	"fmt"

	"egitim/export-dersi/banka"
)

func main() {
	ali := banka.YeniHesap("Ali", 1000)
	ayse := banka.YeniHesap("Ayşe", 500)

	fmt.Println("Ali bakiye:", ali.Bakiye())
	fmt.Println("Sahip:", ali.Sahip)

	// ali.bakiye = 999999        // DERLEME HATASI: bakiye unexported
	// ali.paraCek(100)           // DERLEME HATASI: paraCek unexported

	basarili := ali.Transfer(ayse, 300)
	fmt.Println("Transfer başarılı:", basarili)
	fmt.Println("Ali:", ali.Bakiye(), "Ayşe:", ayse.Bakiye())
}
```

```powershell
go run .
```

### Struct alanlarında export

JSON API için struct:

```go
type Kullanici struct {
	ID       int    `json:"id"`        // exported → JSON'da görünür
	Ad       string `json:"ad"`
	sifreHash string               // unexported → json.Marshal atlar
}
```

Dış paket `k.SifreHash` okuyamaz — güvenlik.

### Aynı pakette unexported erişim

`banka/rapor.go`:

```go
package banka

func ToplamBakiye(hesaplar []*Hesap) int {
	toplam := 0
	for _, h := range hesaplar {
		toplam += h.bakiye // unexported alana AYNI paketten erişim OK
	}
	return toplam
}
```

### Exported vs unexported özet tablo

| İsim | Exported? | Kim erişir? |
|------|-----------|-------------|
| `GetUser` | Evet | Her import eden paket |
| `getUser` | Hayır | Sadece tanımlandığı paket |
| `User.Name` | Evet (Name) | Herkes |
| `User.name` | Hayır | Sadece aynı paket |
| `ErrNotFound` | Evet | Herkes (hata sabiti) |

---

## 4. Dene

### Adım 1: Bilerek hata yap

`main.go`'da yorum satırlarını aç:

```go
ali.bakiye = 0
```

Terminaldeki hatayı oku:

```
ali.bakiye undefined (cannot refer to unexported field bakiye)
```

### Adım 2: Exported getter ekle

`banka` paketine `func (h *Hesap) SahipAdi() string` ekle (zaten `Sahip` exported — bu alıştırma için wrapper yaz).

### Adım 3: JSON denemesi

```go
import "encoding/json"

k := struct {
	Ad    string
	email string
}{Ad: "Test", email: "gizli@test.com"}

b, _ := json.Marshal(k)
fmt.Println(string(b)) // {"Ad":"Test"} — email yok
```

### Adım 4: İsimlendirme alışkanlığı

Kendi paketinde:
- Dış API: `CreateOrder`, `FindUser`
- İç yardımcı: `validateInput`, `parseToken`

Listeyi not defterine yaz.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| "Go'da private yok, her şey açık" | Unexported = paket-private. Küçük harf yeterli. |
| Struct alanlarını hep exported yapmak | `password`, `token` gibi alanlar unexported kalmalı. |
| Test için unexported'a erişmeye çalışmak | Test dosyası `package banka` (aynı paket) veya export edilmiş API test edilir. |
| `json` tag ile unexported alanı açmak | Tag export etmez; alan yine marshal edilmez. |
| Türkçe karakterle export (`Açık`) | Geçerli ama dış API'de İngilizce tercih edilir; ekip standardına uy. |

---

## 6. Mini Quiz

**S1:** `func save()` exported mı?

**S2:** Farklı paketten `h.bakiye` okumak neden hata verir?

**S3:** Unexported fonksiyon ne zaman kullanılır?

**S4:** `type user struct` exported mı? Dışarıdan `user` tipi kullanılabilir mi?

**S5:** Aynı paketteki iki dosyada biri diğerinin unexported fonksiyonunu çağırabilir mi?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Hayır; küçük harfle başlıyor → unexported.

**C2:** `bakiye` unexported alan; paket dışından erişim yasak.

**C3:** Paket içi yardımcı mantık, dış API'yi sade tutmak için.

**C4:** `user` unexported; farklı paket `banka.user` tipini referans veremez (genelde).

**C5:** Evet; paket sınırı dosya değil, package bildirimidir.

</details>

---

## 7. Ödev

**Görev:** Mini "Kütüphane" paketi tasarla.

1. `kutuphane/` paketi: exported `Kitap`, `Uye`, `OduncVer`, `IadeAl`.
2. Unexported: `gecikmeUcreti`, `kitaplariIndexle`, internal slice/map.
3. `main.go`: en az bir başarılı ödünç verme senaryosu.
4. Dışarıdan erişilememesi gereken 3 alan/fonksiyon listele ve nedenini yaz.
5. Bilerek unexported alana erişmeyi dene; hata mesajını ödeve yapıştır.

**Başarı kriteri:** Sadece exported API ile program çalışıyorsa ödev tamam.

---

## Sonraki Ders

→ [Ders 1.1.6 — Yorum Satırları, gofmt, goimports](01-06-yorum-satirlari-gofmt-goimports-isimlendirme-kurallari.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
