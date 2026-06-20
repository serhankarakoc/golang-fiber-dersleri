# Ders 0.2 — Terminal / Komut Satırı Kullanımı (Windows PowerShell)

🟢 **Seviye:** Başlangıç  
**Süre:** ~30 dakika  
**Ön koşul:** Ders 0.1

---

## 1. Bu Nedir?

**Terminal** (veya komut satırı), bilgisayarı **yazı yazarak** yönettiğin ekrandır.

Günlük hayat analojisi:

> Normalde Windows'ta klasörlere **fareyle** tıklarsın.  
> Terminalde aynı işi **komut yazarak** yaparsın.  
> Garsona "3. kata çık, soldaki odadan dosyayı al" demek gibi.

Go geliştiricisi terminali her gün kullanır:
- Projeyi çalıştırmak için: `go run main.go`
- Paket kurmak için: `go get ...`
- Git işlemleri için: `git commit`

Fare olmadan da her şeyi yapabilmen gerekir. Sunucularda genelde fare yoktur.

---

## 2. Neden Lazım?

Bu eğitimin her adımında terminal kullanacağız. VS Code'un içindeki terminal de aynı şeydir — öğrendiklerin orada da geçerli.

Terminal bilmezsen:
- Go kurulumunu doğrulayamazsın
- Projeyi çalıştıramazsın
- Docker, Git, test komutlarını çalıştıramazsın

---

## 3. Nasıl Kullanılır?

### Terminali Aç

**Yöntem 1:** `Win + X` → **Terminal** veya **PowerShell**

**Yöntem 2:** `Win + R` → `powershell` yaz → Enter

**Yöntem 3:** VS Code'da `` Ctrl + ` `` (ters tırnak tuşu)

Açıldığında şöyle bir şey görürsün:

```
PS C:\Users\Pc>
```

`PS` = PowerShell. `C:\Users\Pc` = şu an bulunduğun klasör.

---

### Temel Komutlar

| Komut | Ne yapar? | Örnek |
|-------|-----------|-------|
| `pwd` | Neredeyim? (tam yol) | `pwd` |
| `cd` | Klasör değiştir | `cd Desktop` |
| `cd ..` | Bir üst klasöre çık | `cd ..` |
| `ls` | İçeriği listele | `ls` |
| `mkdir` | Klasör oluştur | `mkdir golang-fiber` |
| `clear` veya `cls` | Ekranı temizle | `cls` |

> **Not:** PowerShell'de `ls` ve `dir` aynı işi yapar. `cd` = change directory.

---

### Adım Adım: Eğitim Klasörüne Git

Şu komutları **sırayla** yaz, her birinden sonra Enter'a bas:

```powershell
# 1. Masaüstüne git
cd Desktop

# 2. Eğitim klasörünü kontrol et (zaten var)
ls

# 3. Klasöre gir
cd "golang fiber"

# 4. Nerede olduğunu doğrula
pwd
```

Son `pwd` çıktısı şuna benzemeli:

```
C:\Users\Pc\Desktop\golang fiber
```

---

### Dosya Oluşturma (Terminalden)

```powershell
# Boş dosya oluştur
New-Item -Path "test.txt" -ItemType File

# İçine yazı yaz (PowerShell yolu)
Set-Content -Path "test.txt" -Value "Merhaba, eğitim başladı!"

# İçeriği oku
Get-Content test.txt

# Dosyayı sil
Remove-Item test.txt
```

Go'da dosyaları çoğunlukla VS Code ile oluşturacağız; ama terminalden de yapabilmek önemli.

---

### Yol (Path) Kuralları — Windows

| Durum | Yazım |
|-------|-------|
| Boşluksuz klasör | `cd Desktop` |
| Boşluklu klasör | `cd "golang fiber"` veya `cd 'golang fiber'` |
| Tam yol | `cd C:\Users\Pc\Desktop` |

Boşluk varsa tırnak kullanmazsan hata alırsın. Bu en sık yapılan hatadır.

---

## 4. Dene

### Alıştırma 1: Gezinme

1. Terminali aç
2. Masaüstüne git: `cd Desktop`
3. Klasörleri listele: `ls`
4. `golang fiber` klasörüne gir
5. `egitim` klasörünü listele: `ls egitim`

### Alıştırma 2: Mini proje klasörü

```powershell
# golang fiber klasöründeyken
mkdir alistirmalar
cd alistirmalar
mkdir ders-02
cd ders-02
pwd
```

`pwd` çıktısını not al. Bu senin ilk "proje alanın".

### Alıştırma 3: Komut geçmişi

- Yukarı ok tuşu (↑): önceki komutu getirir
- `Tab` tuşu: yazıyı otomatik tamamlar (klasör adlarında dene)

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| `cd golang fiber` → hata | Tırnak kullan: `cd "golang fiber"` |
| `ls` çalışmıyor sanmak | PowerShell'de `dir` de dene — ikisi de çalışır |
| Yanlış klasörde komut çalıştırmak | Her zaman önce `pwd` yaz |
| Terminali kapatınca her şey sıfırlanır | Normal. `cd` ile tekrar gitmen gerekir |
| Komutları kopyalarken `#` yorumlarını da yapıştırmak | `#` sonrası PowerShell'de yorumdur; sorun olmaz ama karışıklık yaratabilir |

---

## 6. Mini Quiz

**S1:** `pwd` ne işe yarar?

**S2:** Bir üst klasöre nasıl çıkarsın?

**S3:** `cd Desktop\golang fiber` neden hata verebilir?

**S4:** Sunucuda neden terminal kullanılır?

**S5:** `mkdir alistirmalar` ne yapar?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Bulunduğun klasörün tam yolunu gösterir.

**C2:** `cd ..`

**C3:** Boşluk içerdiği için — `cd "Desktop\golang fiber"` veya `cd Desktop` sonra `cd "golang fiber"` kullan.

**C4:** Sunucularda genelde grafik arayüz (fare) yoktur; her şey komutla yapılır.

**C5:** `alistirmalar` adında yeni klasör oluşturur.

</details>

---

## 7. Ödev

1. `Desktop\golang fiber\alistirmalar\benim-notlarim` klasörünü terminalden oluştur
2. İçine `komutlar.txt` dosyası oluştur
3. Bugün öğrendiğin 6 komutu (`pwd`, `cd`, `ls`, `mkdir`, `cls`, `cd ..`) dosyaya yaz
4. Ekran görüntüsü al veya `pwd` çıktısını dosyanın sonuna ekle

**Kontrol:** `Get-Content` ile dosyayı okuyabiliyorsan tamam.

---

## Sonraki Ders

→ [Ders 0.3 — Git ve GitHub Temelleri](03-git-temelleri.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
