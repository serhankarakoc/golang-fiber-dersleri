# Ders 0.3 — Git ve GitHub Temelleri

🟢 **Seviye:** Başlangıç  
**Süre:** ~35 dakika  
**Ön koşul:** Ders 0.2 (terminal bilgisi)

---

## 1. Bu Nedir?

**Git**, kodundaki değişiklikleri kaydeden bir **zaman makinesi**dir.

Günlük hayat analojisi:

> Word'de yazı yazıyorsun. Ctrl+S ile kaydediyorsun.  
> Git'te her kayıt bir **commit**'tir ve "Bu noktada kod şöyleydi" der.  
> Hata yaptın mı? Eski kayda dönebilirsin.

**GitHub**, Git projelerini internette sakladığın yerdir — bulut depolama gibi, ama sadece kod için.

```
Bilgisayarın (Git)  →  commit'ler  →  GitHub (uzak sunucu)
```

---

## 2. Neden Lazım?

- Kodunun yedeğini alırsın
- Ne değiştirdiğini görürsün (`git diff`)
- Ekip çalışmasında çakışma yönetirsin
- İşverenler GitHub profiline bakar — [github.com/serhankarakoc](https://github.com/serhankarakoc) gibi

Bu eğitimin tüm projesini Git ile yöneteceğiz.

---

## 3. Nasıl Kullanılır?

### Git Kurulu mu?

```powershell
git --version
```

Sürüm görüyorsan tamam. Yoksa: [git-scm.com](https://git-scm.com/download/win) adresinden indir.

### İlk Ayar (bir kez yapılır)

```powershell
git config --global user.name "Adın Soyadın"
git config --global user.email "email@ornek.com"
```

Bu bilgi commit'lerde görünür.

---

### Temel Git Akışı

```
1. git init      → Projeyi Git ile takip et
2. (kod yaz)     → Dosyaları değiştir
3. git add .     → Değişiklikleri sahneye al
4. git commit    → Kaydet (zaman makinesine işle)
5. git push      → GitHub'a gönder
```

---

### Adım Adım: Bu Eğitim Projesini Git'e Bağla

`golang fiber` klasöründeyken:

```powershell
# 1. Git deposu başlat
git init

# 2. Durumu kontrol et
git status
```

Kırmızı dosyalar = henüz takip edilmeyen dosyalar.

```powershell
# 3. Tüm dosyaları sahneye al
git add .

# 4. İlk commit
git commit -m "Egitim icerigi basladi - Bolum 0 dersleri"
```

```powershell
# 5. Commit geçmişini gör
git log --oneline
```

---

### .gitignore Nedir?

Bazı dosyaları Git'e **eklememelisin**:
- `.env` (şifreler)
- `*.exe` (derlenmiş dosyalar)
- `node_modules/`, geçici dosyalar

Proje köküne `.gitignore` dosyası oluşturacağız (ileride). Şimdilik bilmen yeterli.

---

### Branch (Dal) — Basit Anlatım

**Branch** = paralel evren.

- `main` → ana kod hattı
- `feature/login` → giriş özelliği üzerinde çalışıyorsun

```powershell
# Yeni dal oluştur ve geç
git checkout -b bolum-00

# Hangi daldasın?
git branch
```

Bitirince `main`'e birleştirirsin (`merge`). İleri derslerde detaylandıracağız.

---

### GitHub'a Push (Opsiyonel — hesabın varsa)

1. GitHub'da yeni repo oluştur: `golang-fiber-egitim`
2. Repoyu bağla:

```powershell
git remote add origin https://github.com/KULLANICI_ADIN/golang-fiber-egitim.git
git branch -M main
git push -u origin main
```

> `KULLANICI_ADIN` yerine kendi GitHub kullanıcı adını yaz.

---

## 4. Dene

### Alıştırma 1: Commit zinciri

```powershell
cd "C:\Users\Pc\Desktop\golang fiber"

# Not dosyası oluştur
Set-Content -Path "notlarim.txt" -Value "Ders 0.3 tamamlandi"

git add notlarim.txt
git commit -m "notlarim.txt eklendi"

# Dosyayı güncelle
Add-Content -Path "notlarim.txt" -Value "Git ogreniyorum"

git add notlarim.txt
git commit -m "notlarim guncellendi"

git log --oneline
```

İki commit görmelisin.

### Alıştırma 2: Ne değişti?

```powershell
git diff
```

Henüz commit etmediğin değişiklikleri gösterir. Commit sonrası boş çıkar.

---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| `git commit` → "nothing to commit" | Önce `git add .` yap |
| `.env` dosyasını commit etmek | `.gitignore`'a ekle, asla şifre push'lama |
| Anlamsız commit mesajı: "fix", "asd" | Ne yaptığını yaz: "Kullanici login endpoint eklendi" |
| `git push` reddedilir | Önce `git pull`, sonra tekrar `push` |
| Git kurulu değil | git-scm.com'dan kur, terminali yeniden aç |

---

## 6. Mini Quiz

**S1:** Git ile GitHub arasındaki fark nedir?

**S2:** `git add` ne yapar?

**S3:** `git commit` ne yapar?

**S4:** Neden `.env` dosyasını Git'e koymuyoruz?

**S5:** `git log --oneline` ne gösterir?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Git = yerel versiyon kontrol aracı; GitHub = uzak depolama ve iş birliği platformu.

**C2:** Değişiklikleri commit için hazırlar (staging area).

**C3:** Hazırlanan değişiklikleri kalıcı kayıt (snapshot) olarak saklar.

**C4:** İçinde şifre ve gizli anahtarlar olabilir; herkese açık repoda sızar.

**C5:** Commit geçmişini kısa formatta listeler.

</details>

---

## 7. Ödev

1. `golang fiber` projesinde `git init` yap (yapmadıysan)
2. En az **2 commit** at
3. Commit mesajlarını Türkçe ve anlamlı yaz
4. `git log --oneline` çıktısını `notlarim.txt`'ye kaydet

**Bonus:** GitHub hesabın varsa repoyu oluştur ve push et.

---

## Sonraki Ders

→ [Ders 0.4 — İnternet Nasıl Çalışır?](04-internet-nasil-calisir.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
