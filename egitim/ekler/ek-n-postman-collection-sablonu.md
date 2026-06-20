# Ek N — Postman Collection Şablonu (TaskFlow)

📎 **Seviye:** Referans | **Ön koşul:** Ders 8.17

---

## 1. Bu Nedir?

TaskFlow API için **Postman collection** JSON şablonu. Import ederek tüm endpoint'leri test edebilirsin.

---

## 2. Neden Lazım?

- Manuel API testi hızlandırma
- Ekip paylaşımı
- OpenAPI alternatifi (pratik test)

---

## 3. Collection Şablonu

Dosya: `docs/postman/TaskFlow.postman_collection.json`

```json
{
  "info": {
    "name": "TaskFlow API",
    "description": "Go 1.26.4 + Fiber v3 TaskFlow capstone",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "variable": [
    { "key": "baseUrl", "value": "http://localhost:3000/api/v1" },
    { "key": "accessToken", "value": "" },
    { "key": "workspaceId", "value": "" },
    { "key": "taskId", "value": "" }
  ],
  "item": [
    {
      "name": "Health",
      "request": {
        "method": "GET",
        "url": "{{baseUrl}}/../health"
      }
    },
    {
      "name": "Auth",
      "item": [
        {
          "name": "Register",
          "request": {
            "method": "POST",
            "header": [{ "key": "Content-Type", "value": "application/json" }],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"email\": \"test@taskflow.local\",\n  \"password\": \"password123\",\n  \"name\": \"Test User\"\n}"
            },
            "url": "{{baseUrl}}/auth/register"
          }
        },
        {
          "name": "Login",
          "event": [{
            "listen": "test",
            "script": {
              "exec": [
                "var json = pm.response.json();",
                "pm.collectionVariables.set('accessToken', json.access_token);"
              ]
            }
          }],
          "request": {
            "method": "POST",
            "header": [{ "key": "Content-Type", "value": "application/json" }],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"email\": \"test@taskflow.local\",\n  \"password\": \"password123\"\n}"
            },
            "url": "{{baseUrl}}/auth/login"
          }
        },
        {
          "name": "Me",
          "request": {
            "method": "GET",
            "header": [{ "key": "Authorization", "value": "Bearer {{accessToken}}" }],
            "url": "{{baseUrl}}/me"
          }
        }
      ]
    },
    {
      "name": "Workspaces",
      "item": [
        {
          "name": "Create Workspace",
          "event": [{
            "listen": "test",
            "script": {
              "exec": ["pm.collectionVariables.set('workspaceId', pm.response.json().id);"]
            }
          }],
          "request": {
            "method": "POST",
            "header": [
              { "key": "Authorization", "value": "Bearer {{accessToken}}" },
              { "key": "Content-Type", "value": "application/json" }
            ],
            "body": { "mode": "raw", "raw": "{\n  \"name\": \"Acme Proje\"\n}" },
            "url": "{{baseUrl}}/workspaces"
          }
        },
        {
          "name": "List Workspaces",
          "request": {
            "method": "GET",
            "header": [{ "key": "Authorization", "value": "Bearer {{accessToken}}" }],
            "url": "{{baseUrl}}/workspaces"
          }
        }
      ]
    },
    {
      "name": "Tasks",
      "item": [
        {
          "name": "Create Task",
          "event": [{
            "listen": "test",
            "script": {
              "exec": ["pm.collectionVariables.set('taskId', pm.response.json().id);"]
            }
          }],
          "request": {
            "method": "POST",
            "header": [
              { "key": "Authorization", "value": "Bearer {{accessToken}}" },
              { "key": "Content-Type", "value": "application/json" }
            ],
            "body": { "mode": "raw", "raw": "{\n  \"title\": \"İlk görev\",\n  \"description\": \"Test\"\n}" },
            "url": "{{baseUrl}}/workspaces/{{workspaceId}}/tasks"
          }
        },
        {
          "name": "Transition Start (todo→doing)",
          "request": {
            "method": "POST",
            "header": [
              { "key": "Authorization", "value": "Bearer {{accessToken}}" },
              { "key": "Content-Type", "value": "application/json" }
            ],
            "body": { "mode": "raw", "raw": "{\n  \"action\": \"start\"\n}" },
            "url": "{{baseUrl}}/workspaces/{{workspaceId}}/tasks/{{taskId}}/transition"
          }
        },
        {
          "name": "List Tasks",
          "request": {
            "method": "GET",
            "header": [{ "key": "Authorization", "value": "Bearer {{accessToken}}" }],
            "url": "{{baseUrl}}/workspaces/{{workspaceId}}/tasks?status=doing"
          }
        }
      ]
    }
  ]
}
```

### Environment dosyası

`docs/postman/TaskFlow.local.postman_environment.json`:

```json
{
  "name": "TaskFlow Local",
  "values": [
    { "key": "baseUrl", "value": "http://localhost:3000/api/v1", "enabled": true }
  ]
}
```

### Kullanım

1. Postman → Import → JSON dosyası
2. Environment seç
3. Login çalıştır → `accessToken` otomatik set
4. Sırayla workspace → task test

---

## 4. Dene

Collection import et; Login → Create Workspace → Create Task akışını çalıştır.

---

## 7. Ödev

Comment, Label, Attachment endpoint'lerini collection'a ekle.

---

## Sonraki Ek

→ [Ek O — Mini quiz cevap anahtarı](ek-o-mini-quiz-cevap-anahtari.md)

---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)
