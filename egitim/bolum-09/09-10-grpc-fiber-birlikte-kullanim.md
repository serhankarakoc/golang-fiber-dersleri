# Ders 9.10 — gRPC + Fiber Birlikte Kullanım

🏆 **Seviye:** Uzman  
**Süre:** ~55 dakika  
**Ön koşul:** Ders 9.1–9.2

---

## 1. Bu Nedir?

**gRPC**, HTTP/2 üzerinde protobuf ile yüksek performanslı RPC sağlar. **Fiber** dış dünyaya REST, iç servisler arası gRPC.

```
İstemci ──REST──→ Fiber API Gateway ──gRPC──→ Task Service
                                    ──gRPC──→ Auth Service
```
Günlük hayat analojisi:

> Postanedeki **sıralama masası** gibidir: her mektubun (istek) üzerindeki adres (path) ve damga (HTTP metodu) okunur; doğru şubeye (handler) yönlendirilir. Yanlış adres → 404; yanlış işlem türü → 405.


---

## 2. Neden Lazım?

- İç iletişimde REST'ten 5-10x düşük latency
- Strong typing (protobuf contract)
- Streaming (server/client/bidi)
- Polyglot microservice (Go task, Python ML)

---

## 3. Nasıl Yapılır?

### protobuf tanımı

```protobuf
// api/proto/task/v1/task.proto
syntax = "proto3";
package task.v1;

service TaskService {
  rpc GetTask(GetTaskRequest) returns (Task);
  rpc ListTasks(ListTasksRequest) returns (ListTasksResponse);
}

message Task {
  string id = 1;
  string title = 2;
  string status = 3;
}
```

### Kod üret

```powershell
go install google.golang.org/protobuf/cmd/protoc-gen-go@latest
go install google.golang.org/grpc/cmd/protoc-gen-go-grpc@latest
protoc --go_out=. --go-grpc_out=. api/proto/task/v1/task.proto
```

### gRPC server

```go
type taskGRPCServer struct {
    taskv1.UnimplementedTaskServiceServer
    svc *service.TaskService
}

func (s *taskGRPCServer) GetTask(ctx context.Context, req *taskv1.GetTaskRequest) (*taskv1.Task, error) {
    task, err := s.svc.FindByID(ctx, uuid.MustParse(req.Id))
    if err != nil {
        return nil, status.Errorf(codes.NotFound, "task bulunamadı")
    }
    return &taskv1.Task{
        Id: task.ID.String(), Title: task.Title, Status: string(task.Status),
    }, nil
}

func main() {
    lis, _ := net.Listen("tcp", ":50051")
    grpcServer := grpc.NewServer()
    taskv1.RegisterTaskServiceServer(grpcServer, &taskGRPCServer{svc: taskSvc})
    grpcServer.Serve(lis)
}
```

### Fiber'den gRPC client

```go
conn, _ := grpc.Dial("task-service:50051", grpc.WithInsecure())
client := taskv1.NewTaskServiceClient(conn)

func (h *TaskHandler) Get(c fiber.Ctx) error {
    resp, err := h.grpc.GetTask(c.Context(), &taskv1.GetTaskRequest{Id: c.Params("id")})
    if err != nil {
        return mapGRPCError(err)
    }
    return c.JSON(fiber.Map{"id": resp.Id, "title": resp.Title, "status": resp.Status})
}
```

### grpc-gateway (REST → gRPC otomatik)

Alternatif: tek protobuf'tan hem gRPC hem REST.

### Aynı process'te ikisi

```go
go startGRPCServer(taskSvc)  // :50051
app.Listen(":3000")          // Fiber REST
```
### Üretim ipuçları

- Route ağacını sık değiştirmiyorsan `RebuildTree` çağırma; maliyetlidir.
- Parametre constraint'leri erken doğrular — handler'a geçmeden 404/400 üretir.
- Named route kullan; URL string birleştirme yerine `GetRoute` tercih et.


---

## 4. Dene

### Adım 1 — Klasör oluştur

```powershell
mkdir alistirmalar/ders-9-10 -Force
cd alistirmalar/ders-9-10
go mod init ders-9-10
go get github.com/gofiber/fiber/v3@latest
```

### Adım 2 — Örneği yaz ve çalıştır

Bu dersteki **gRPC + Fiber Birlikte Kullanım** kodunu `main.go` veya `*_test.go` dosyasına kopyala.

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
| Constraint regex'i aşırı karmaşık | Basit constraint + handler içi ek doğrulama |
| Aynı path'e çakışan route tanımlamak | Sıra ve spesifiklik kurallarını kontrol et; named route ile debug et |
| Dış dünyaya gRPC | REST/GraphQL dış; gRPC iç |
| Insecure gRPC prod'da | mTLS veya service mesh |
| Error mapping yok | gRPC status → HTTP status tablosu |
| Proto breaking change | Field number asla değiştirme |
| Monolith'te erken gRPC | İç paket çağrısı yeterli |

---

## 6. Mini Quiz

**S1:** gRPC ne zaman REST yerine?

**S2:** `UnimplementedTaskServiceServer` neden embed?

**S3:** Route constraint ne zaman devreye girer?

**S4:** `RemoveRoute` sonrası ne yapmalısın?

**S5:** Fiber v3'te wildcard parametre nasıl tanımlanır?

<details>
<summary>Cevap anahtarı</summary>

**C1:** Servisler arası, yüksek throughput, streaming.

**C2:** Forward compatibility; yeni RPC eklenince derleme kırılmaz.

**C3:** Handler çalışmadan önce; parametre formatı uymazsa 404/400.
**C4:** Gerekirse `RebuildTree` veya uygulamayı yeniden başlat; test ile doğrula.
**C5:** `:name` veya `*name` sözdizimi; dokümantasyondaki kurala uy.

</details>

---

## 7. Ödev

1 RPC (GetTask) protobuf + gRPC server + Fiber proxy.

---

## Sonraki Ders

→ [Ders 9.11 — GraphQL gateway (opsiyonel)](09-11-graphql-gateway-opsiyonel.md)

---

<!-- kalite-v2 -->

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
