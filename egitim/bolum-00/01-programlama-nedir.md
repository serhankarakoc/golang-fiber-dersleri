# Ders 0.1 — Programlama Nedir? Derleyici vs Yorumlayıcı

🟢 **Seviye:** Başlangıç  
**Süre:** ~20 dakika  
**Ön koşul:** Yok — tam sıfırdan başlıyorsun

---

## 1. Bu Nedir?

**Programlama**, bilgisayara ne yapması gerektiğini söyleme sanatıdır.

Günlük hayattan örnek:

> Restoranda garsona "bir çay getir" dersin. Garson mutfağa gider, çayı alır, masana getirir.  
> Bilgisayarda **sen garsonsun**, **programlama dili** garsonun konuştuğu dil, **bilgisayar** mutfaktır.

Bilgisayar sadece **0** ve **1** anlar. Senin yazdığın kod (örneğin Go) bir ara katmana gider ve bilgisayarın anlayacağı dile çevrilir.

```
Sen (insan)  →  Go kodu yazarsın
     ↓
Derleyici    →  Makine diline çevirir
     ↓
Bilgisayar   →  Çalıştırır
```

---

## 2. Neden Lazım?

Bu eğitimde **Go** ile **Fiber** kullanarak web API'leri yazacağız. API demek: başka uygulamaların konuşabileceği bir "garson" sistemi.

Go'yu seçmemizin ilk nedeni: **derlenen bir dil** olması. Yani kod bir kez derlenir, hızlı çalışan bir program olur. Web sunucuları için bu çok önemli — saniyede binlerce istek gelir.

---

## 3. Derleyici vs Yorumlayıcı — Basit Anlatım

### Yorumlayıcı diller (Interpreter)

**Python, PHP, JavaScript** gibi diller çoğunlukla yorumlanır.

Analoji: **Simultane çevirmen**
- Her cümleyi anında çevirir
- Hızlı başlarsın ama uzun metinlerde yavaşlayabilir

```
Kaynak kod  →  Satır satır okunur  →  Anında çalışır
```

### Derleyici diller (Compiler)

**Go, C, Rust** gibi diller derlenir.

Analoji: **Kitap çevirmeni**
- Önce tüm kitabı çevirir (derleme)
- Sonra hazır kitabı okursun (çalıştırma)
- İlk seferde bekler ama sonra çok hızlı okursun

```
Kaynak kod  →  Derleme (build)  →  .exe dosyası  →  Çalıştır
```

### Karşılaştırma Tablosu

| | Yorumlayıcı (Python) | Derleyici (Go) |
|---|---|---|
| Başlama hızı | Hızlı | Biraz yavaş (derleme) |
| Çalışma hızı | Orta | Çok hızlı |
| Dağıtım | Python kurulu olmalı | Tek `.exe` yeter |
| Hata bulma | Çalışırken | Derlerken de bulur |

**Go neden bu eğitimde?**
- Hızlı (derlenen)
- Basit sözdizimi (az sürpriz)
- Eşzamanlılık (goroutine) gömülü
- Tek binary ile deploy kolay

---

## 4. Dene

Bu derste henüz kod yazmıyoruz. Ama şunu yap:

### Adım 1: Bilgisayarında ne var?

Windows'ta **PowerShell** aç (`Win + X` → Terminal veya PowerShell).

Şunu yaz:

```powershell
python --version
```

Varsa bir sürüm numarası görürsün (yorumlayıcı örnek).

Sonra:

```powershell
go version
```

Go kurulu değilse hata alırsın — sorun değil, Ders 0.13'te kuracağız.

### Adım 2: Kavram kartı yaz

Bir kağıda veya not defterine şunu yaz:

```
Programlama = bilgisayara talimat verme
Derleyici   = kodu önce çevirir, sonra çalıştırır (Go)
Yorumlayıcı = kodu satır satır çalıştırır (Python)
```

Bu kartı sakla. İleride karıştırırsan geri dön.

---

## 5. Sık Yapılan Hatalar

| Hata | Gerçek |
|------|--------|
| "Programlama çok zor, matematik dehası lazım" | Mantık ve sabır yeterli. Adım adım gideceğiz. |
| "Derleyici = yorumlayıcı, fark etmez" | Web sunucusunda fark eder. Go saniyede çok daha fazla istek kaldırır. |
| "Önce Python öğreneyim, sonra Go" | Bu eğitimde doğrudan Go ile başlıyoruz. Karıştırma. |
| "Kod yazmak = hackermiş gibi olmak" | Kod yazmak = tarif yazmak. Tarifi doğru yaz, yemek çıkar. |

---

## 6. Mini Quiz

Kendin cevapla, sonra aşağıya bak.

**S1:** Programlama nedir? Tek cümleyle yaz.

**S2:** Go derlenen mi yorumlanan mı bir dil?

**S3:** Derleyici ile yorumlayıcı arasındaki farkı günlük hayat örneğiyle açıkla.

**S4:** Neden web sunucusu için derlenen dil avantajlı?

**S5:** Bu eğitimde hangi dili öğreneceğiz?

<details>
<summary>Cevap anahtarı (önce kendin dene)</summary>

**C1:** Bilgisayara ne yapması gerektiğini talimatlarla söyleme işi.

**C2:** Derlenen (compiled).

**C3:** Örnek: Derleyici = önce tüm kitabı çevirir; yorumlayıcı = cümle cümle çevirir.

**C4:** Derlenen kod çalışma zamanında daha hızlıdır; çok sayıda HTTP isteğini karşılamak için bu önemli.

**C5:** Go 1.26.4 (ve Fiber v3 framework'ü).

</details>

---

## 7. Ödev

**Görev:** Aşağıdaki tabloyu kendi cümlelerinle doldur ve bir arkadaşına (veya kendine sesli) anlat.

| Kavram | Benim açıklamam |
|--------|-----------------|
| Program | |
| Programlama dili | |
| Derleyici | |
| Yorumlayıcı | |
| Go | |

**Başarı kriteri:** Birisi sana "Go neden derlenen dil?" diye sorduğunda 30 saniyede cevap verebiliyorsan ödev tamam.

---

## Sonraki Ders

→ [Ders 0.2 — Terminal / PowerShell Kullanımı](02-terminal-kullanimi.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
