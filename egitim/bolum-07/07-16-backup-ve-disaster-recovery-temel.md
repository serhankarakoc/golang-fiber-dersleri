# Ders 7.16 — Backup ve Disaster Recovery (Temel)

🔴 **Seviye:** İleri  
**Süre:** ~35 dakika  
**Ön koşul:** Ders 7.4, 7.8, 7.15

---

## 1. Bu Nedir?

**Backup**, verilerinizin kopyasını düzenli almak; **Disaster Recovery (DR)**, felaket senaryosunda sistemi geri ayağa kaldırma planıdır.

Felaket senaryoları:

| Senaryo | Etki | DR hedefi |
|---------|------|-----------|
| DB corruption | Veri kaybı | Son backup'tan restore |
| Region outage | Tüm servis down | Cross-region failover |
| Ransomware | Veri şifrelenmiş | Immutable backup |
| Yanlış migration | Tablo silindi | Point-in-time recovery |
| K8s cluster kaybı | Deploy yok | Yeni cluster + restore |

DR metrikleri:

- **RPO (Recovery Point Objective):** Max kabul edilebilir veri kaybı (ör. 1 saat)
- **RTO (Recovery Time Objective):** Max kabul edilebilir downtime (ör. 4 saat)
Günlük hayat analojisi:

> Garsonun elindeki **tepsi** gibidir (`Ctx`): siparişi (request) alır, mutfağa (handler) taşır, yemeği (response) masaya bırakır. Tepsiye not yapıştırabilirsin (`Locals`); aynı tepsi tüm middleware zincirinde el değiştirir.


---

## 2. Neden Lazım?

- "PostgreSQL volume sildik" — `docker compose down -v` (Ders 7.4)
- Cloud provider outage (AWS us-east-1)
- İnsan hatası: `DROP TABLE users`
- Backup alınmadan prod'a geçmek = sigortasız araba

Fiber stateless'tir; **asıl kritik veri PostgreSQL ve Redis'tedir**.

---

## 3. Nasıl Yapılır?

### PostgreSQL — pg_dump (mantıksal backup)

```powershell
# Manuel backup
docker compose exec postgres pg_dump -U app -d appdb -F c -f /tmp/backup.dump

# Host'a kopyala
docker compose cp postgres:/tmp/backup.dump ./backups/appdb-$(Get-Date -Format 'yyyyMMdd-HHmm').dump
```

```bash
#!/bin/bash
# scripts/backup.sh
set -euo pipefail
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
BACKUP_DIR="/backups"
FILENAME="appdb-${TIMESTAMP}.dump"

pg_dump -h postgres -U app -d appdb -F c -f "${BACKUP_DIR}/${FILENAME}"
gzip "${BACKUP_DIR}/${FILENAME}"

# 30 günden eski backup'ları sil
find "${BACKUP_DIR}" -name "*.gz" -mtime +30 -delete

echo "Backup: ${FILENAME}.gz"
```

### Otomatik backup — Kubernetes CronJob

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: postgres-backup
spec:
  schedule: "0 2 * * *"   # Her gece 02:00 UTC
  jobTemplate:
    spec:
      template:
        spec:
          containers:
            - name: backup
              image: postgres:16-alpine
              env:
                - name: PGPASSWORD
                  valueFrom:
                    secretKeyRef:
                      name: postgres-secrets
                      key: password
              command:
                - /bin/sh
                - -c
                - |
                  pg_dump -h postgres -U app appdb | gzip > /backup/appdb-$(date +%Y%m%d).sql.gz
                  aws s3 cp /backup/appdb-$(date +%Y%m%d).sql.gz s3://my-backups/postgres/
              volumeMounts:
                - name: backup
                  mountPath: /backup
          restartPolicy: OnFailure
          volumes:
            - name: backup
              emptyDir: {}
```

### Point-in-Time Recovery (PITR)

Managed PostgreSQL (RDS, Cloud SQL) WAL archiving ile:

```
RPO ≈ 5 dakika (WAL stream)
Restore: belirli timestamp'e geri dön
```

Self-hosted:

```conf
# postgresql.conf
archive_mode = on
archive_command = 'aws s3 cp %p s3://wal-bucket/%f'
wal_level = replica
```

### Redis backup

```powershell
# RDB snapshot
docker compose exec redis redis-cli BGSAVE
docker compose cp redis:/data/dump.rdb ./backups/redis-$(Get-Date -Format 'yyyyMMdd').rdb
```

Production: Redis Sentinel veya managed Redis (ElastiCache) otomatik snapshot.

### Restore testi (kritik!)

Backup almak yetmez; **restore test edilmezse backup yoktur**:

```powershell
# Test restore — ayrı DB
createdb appdb_restore_test
pg_restore -d appdb_restore_test ./backups/appdb-latest.dump

# Veri doğrulama
psql appdb_restore_test -c "SELECT COUNT(*) FROM users;"
```

Aylık restore drill takvime koyun.

### DR runbook

```markdown
# DR Runbook — API Platform

## Senaryo 1: PostgreSQL corruption
1. Trafik drain: kubectl scale deployment/api --replicas=0
2. Son sağlam backup: s3://my-backups/postgres/appdb-YYYYMMDD.sql.gz
3. Yeni RDS instance oluştur veya restore
4. DATABASE_URL güncelle (K8s Secret)
5. Migration verify: go run cmd/migrate/main.go status
6. api scale up: kubectl scale deployment/api --replicas=3
7. Smoke test: /health/ready + kritik E2E
8. RTO hedef: 4 saat

## Senaryo 2: Cluster kaybı
1. Yeni cluster provision (Terraform)
2. kubectl apply -f k8s/
3. PostgreSQL restore (cross-region replica promote)
4. DNS failover: api.example.com → yeni LB
5. RTO hedef: 2 saat
```

### 3-2-1 backup kuralı

```
3 kopya (prod + 2 backup)
2 farklı medya (disk + S3)
1 offsite (farklı region)
```

### Immutable backup — ransomware koruması

```yaml
# AWS S3 Object Lock
aws s3api put-object-lock-configuration \
  --bucket my-backups \
  --object-lock-configuration '{"ObjectLockEnabled":"Enabled","Rule":{"DefaultRetention":{"Mode":"GOVERNANCE","Days":30}}}'
```
### Üretim ipuçları

- `Body()` immutable; tekrar okumak için `BodyRaw()` veya kopya al.
- Hassas alanları loglarken `Redact` kullan (token, parola).
- `c.Context()` ile istek iptalini downstream'e ilet (DB, HTTP client).


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-7-16 -Force
cd alistirmalar/ders-7-16
go mod init ders-7-16
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **Backup ve Disaster Recovery (Temel)** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

```powershell
go run .
# veya test için:
go test -v .
```

### Adım 3 — Bilerek boz

- Import yolunu yanlış yap veya zorunlu bir config alanını sil.
- Terminal çıktısındaki hata mesajını kopyala; hangi satırda olduğunu not et.

### Adım 4 — Düzelt ve özetle

Hatayı gider. 3 cümleyle ne öğrendiğini yaz: (1) kavram, (2) hata nedeni, (3) üretimde dikkat edilecek nokta.


---

## 5. Sık Yapılan Hatalar

| Hata | Çözüm |
|------|-------|
| Locals'a büyük struct koymak | Sadece ID veya küçük veri; büyük payload service'e git |
| Response yazdıktan sonra header eklemek | Header'lar body'den önce set edilmeli |
| Backup var, restore test yok | Aylık restore drill |
| Backup aynı diskte | Offsite S3/GCS |
| Secret backup'ta | Encrypt backup; secret ayrı yönet |
| RPO/RTO tanımsız | SLA dokümante et |
| Migration down script yok | Her up için down/reversible plan |

---

## 6. Mini Quiz

**S1:** RPO ve RTO farkı nedir?  
**S2:** 3-2-1 kuralı ne diyor?  
**S3:** PITR ne sağlar?  
**S4:** Neden restore testi şart?

**S5:** Bu konuyu üretimde ilk nerede kullanırsın?

<details>
<summary>Cevap anahtarı</summary>

**C1:** RPO = max veri kaybı süresi; RTO = max servis kesinti süresi.  
**C2:** 3 kopya, 2 medya, 1 offsite.  
**C3:** Belirli zaman noktasına geri dönüş (WAL archiving).  
**C4:** Backup bozuk/eksik olabilir; ancak restore testi gerçek güvence verir.

**C5:** Gerçek API endpoint veya middleware zincirinde; alıştırmada değil.

</details>

---

## 7. Ödev

**Görev:** Otomatik nightly backup script + S3 upload. Aylık restore test checklist. DR runbook (2 senaryo). RPO: 24 saat, RTO: 4 saat dokümante et.

---

## Bölüm 7 Tamamlandı

Tebrikler! Bölüm 7'yi bitirdiniz. Artık Fiber API'nizi 12-factor prensiplerle containerize edip Kubernetes'te production'a alabilir, güvenlik ve DR planınızı oluşturabilirsiniz.

→ [Bölüm 6 — Test, Kalite ve CI/CD](../bolum-06/README.md) · [Eğitim Ana Sayfa](../../EGITIM.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
