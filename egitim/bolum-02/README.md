# Bölüm 2 — Fiber v3: İlk Adımdan İleri API'ye

Toplam **102** ders. Sırayla ilerle.

| # | Ders | Dosya | Seviye | Modül |
|---|------|-------|--------|-------|
| 2.1.1 | Fiber nedir? fasthttp vs net/http | [01-01-fiber-nedir-fasthttp-vs-net-http.md](01-01-fiber-nedir-fasthttp-vs-net-http.md) | 🟢 | Modül 2.1 |
| 2.1.2 | Express.js benzeri API — route, middleware, handler zinciri | [01-02-express-js-benzeri-api-route-middleware-handler-zinciri.md](01-02-express-js-benzeri-api-route-middleware-handler-zinciri.md) | 🟢 | Modül 2.1 |
| 2.1.3 | Fiber v3 mimarisi: App, Router, Ctx arayüzü | [01-03-fiber-v3-mimarisi-app-router-ctx-arayuzu.md](01-03-fiber-v3-mimarisi-app-router-ctx-arayuzu.md) | 🟢 | Modül 2.1 |
| 2.1.4 | İlk uygulama: Hello World | [01-04-ilk-uygulama-hello-world.md](01-04-ilk-uygulama-hello-world.md) | 🟢 | Modül 2.1 |
| 2.1.5 | fiber.New() ve fiber.Config — tüm önemli ayarlar | [01-05-fiber-new-ve-fiber-config-tum-onemli-ayarlar.md](01-05-fiber-new-ve-fiber-config-tum-onemli-ayarlar.md) | 🟢 | Modül 2.1 |
| 2.1.6 | Immutable config — body/params kopyalama | [01-06-immutable-config-body-params-kopyalama.md](01-06-immutable-config-body-params-kopyalama.md) | 🟢 | Modül 2.1 |
| 2.1.7 | Listen ve ListenConfig — birleşik dinleme API'si | [01-07-listen-ve-listenconfig-birlesik-dinleme-api-si.md](01-07-listen-ve-listenconfig-birlesik-dinleme-api-si.md) | 🟢 | Modül 2.1 |
| 2.1.8 | Listener — özel listener | [01-08-listener-ozel-listener.md](01-08-listener-ozel-listener.md) | 🟢 | Modül 2.1 |
| 2.1.9 | v2 → v3 kırılma değişiklikleri | [01-09-v2-v3-kirilma-degisiklikleri.md](01-09-v2-v3-kirilma-degisiklikleri.md) | 🟢 | Modül 2.1 |
| 2.1.10 | fiber migrate --to v3 CLI geçiş aracı | [01-10-fiber-migrate-to-v3-cli-gecis-araci.md](01-10-fiber-migrate-to-v3-cli-gecis-araci.md) | 🟢 | Modül 2.1 |
| 2.1.11 | Fiber CLI (github.com/gofiber/cli) | [01-11-fiber-cli-github-com-gofiber-cli.md](01-11-fiber-cli-github-com-gofiber-cli.md) | 🟢 | Modül 2.1 |
| 2.2.1 | app.Hooks() — ne işe yarar? | [02-01-app-hooks-ne-ise-yarar.md](02-01-app-hooks-ne-ise-yarar.md) | 🟡 | Modül 2.2 |
| 2.2.2 | OnPreStartupMessage / OnPostStartupMessage — banner özelleştirme | [02-02-onprestartupmessage-onpoststartupmessage-banner-ozellestirme.md](02-02-onprestartupmessage-onpoststartupmessage-banner-ozellestirme.md) | 🟡 | Modül 2.2 |
| 2.2.3 | OnPreShutdown / OnPostShutdown — kapanış sırası | [02-03-onpreshutdown-onpostshutdown-kapanis-sirasi.md](02-03-onpreshutdown-onpostshutdown-kapanis-sirasi.md) | 🟡 | Modül 2.2 |
| 2.2.4 | OnListen — sunucu başladığında | [02-04-onlisten-sunucu-basladiginda.md](02-04-onlisten-sunucu-basladiginda.md) | 🟡 | Modül 2.2 |
| 2.2.5 | Hook + go app.Listen() — doğru kullanım (blocking tuzağı) | [02-05-hook-go-app-listen-dogru-kullanim-blocking-tuzagi.md](02-05-hook-go-app-listen-dogru-kullanim-blocking-tuzagi.md) | 🟡 | Modül 2.2 |
| 2.2.6 | Startup message özelleştirme (ListenData, AddInfo) | [02-06-startup-message-ozellestirme-listendata-addinfo.md](02-06-startup-message-ozellestirme-listendata-addinfo.md) | 🟡 | Modül 2.2 |
| 2.3.1 | HTTP metodları: Get, Post, Put, Patch, Delete, Head, Options, Trace | [03-01-http-metodlari-get-post-put-patch-delete-head-options-trace.md](03-01-http-metodlari-get-post-put-patch-delete-head-options-trace.md) | 🟢 | Modül 2.3 |
| 2.3.2 | All — tüm metodlara yanıt | [03-02-all-tum-metodlara-yanit.md](03-02-all-tum-metodlara-yanit.md) | 🟢 | Modül 2.3 |
| 2.3.3 | Route grupları (Group) ve prefix | [03-03-route-gruplari-group-ve-prefix.md](03-03-route-gruplari-group-ve-prefix.md) | 🟢 | Modül 2.3 |
| 2.3.4 | Route parametreleri: :id, wildcard *, plus + | [03-04-route-parametreleri-id-wildcard-plus.md](03-04-route-parametreleri-id-wildcard-plus.md) | 🟢 | Modül 2.3 |
| 2.3.5 | Route constraints — :id<int>, :slug<alpha>, :uuid<uuid> | [03-05-route-constraints-id-int-slug-alpha-uuid-uuid.md](03-05-route-constraints-id-int-slug-alpha-uuid-uuid.md) | 🟢 | Modül 2.3 |
| 2.3.6 | Custom constraints — RegisterCustomConstraint | [03-06-custom-constraints-registercustomconstraint.md](03-06-custom-constraints-registercustomconstraint.md) | 🟢 | Modül 2.3 |
| 2.3.7 | Constraint sistemi — CheckConstraint, hata mesajları | [03-07-constraint-sistemi-checkconstraint-hata-mesajlari.md](03-07-constraint-sistemi-checkconstraint-hata-mesajlari.md) | 🟢 | Modül 2.3 |
| 2.3.8 | RouteChain — Express tarzı handler zinciri | [03-08-routechain-express-tarzi-handler-zinciri.md](03-08-routechain-express-tarzi-handler-zinciri.md) | 🟢 | Modül 2.3 |
| 2.3.9 | Route — prefix encapsulation | [03-09-route-prefix-encapsulation.md](03-09-route-prefix-encapsulation.md) | 🟢 | Modül 2.3 |
| 2.3.10 | Named routes — GetRoute, route.URL(params) | [03-10-named-routes-getroute-route-url-params.md](03-10-named-routes-getroute-route-url-params.md) | 🟢 | Modül 2.3 |
| 2.3.11 | Domain routing — app.Domain("api.example.com") | [03-11-domain-routing-app-domain-api-example-com.md](03-11-domain-routing-app-domain-api-example-com.md) | 🟢 | Modül 2.3 |
| 2.3.12 | Otomatik HEAD route (GET için) — DisableAutoRegister | [03-12-otomatik-head-route-get-icin-disableautoregister.md](03-12-otomatik-head-route-get-icin-disableautoregister.md) | 🟢 | Modül 2.3 |
| 2.3.13 | Route kaldırma: RemoveRoute | [03-13-route-kaldirma-removeroute.md](03-13-route-kaldirma-removeroute.md) | 🟢 | Modül 2.3 |
| 2.3.14 | RebuildTree — route ağacını yeniden oluştur | [03-14-rebuildtree-route-agacini-yeniden-olustur.md](03-14-rebuildtree-route-agacini-yeniden-olustur.md) | 🟢 | Modül 2.3 |
| 2.3.15 | 404 ve 405 handler — özel hata sayfaları | [03-15-404-ve-405-handler-ozel-hata-sayfalari.md](03-15-404-ve-405-handler-ozel-hata-sayfalari.md) | 🟢 | Modül 2.3 |
| 2.3.16 | Desteklenmeyen HTTP metodu → 501 | [03-16-desteklenmeyen-http-metodu-501.md](03-16-desteklenmeyen-http-metodu-501.md) | 🟢 | Modül 2.3 |
| 2.3.17 | Handler uyumluluğu tablosu (17 handler tipi) | [03-17-handler-uyumlulugu-tablosu-17-handler-tipi.md](03-17-handler-uyumlulugu-tablosu-17-handler-tipi.md) | 🟢 | Modül 2.3 |
| 2.3.18 | net/http ve fasthttp handler desteği | [03-18-net-http-ve-fasthttp-handler-destegi.md](03-18-net-http-ve-fasthttp-handler-destegi.md) | 🟢 | Modül 2.3 |
| 2.3.19 | Express/Koa tarzı req/res ve next callback handler'ları | [03-19-express-koa-tarzi-req-res-ve-next-callback-handler-lari.md](03-19-express-koa-tarzi-req-res-ve-next-callback-handler-lari.md) | 🟢 | Modül 2.3 |
| 2.4.1 | Ctx arayüzü ve DefaultCtx | [04-01-ctx-arayuzu-ve-defaultctx.md](04-01-ctx-arayuzu-ve-defaultctx.md) | 🟢 | Modül 2.4 |
| 2.4.2 | context.Context entegrasyonu — c.Context() | [04-02-context-context-entegrasyonu-c-context.md](04-02-context-context-entegrasyonu-c-context.md) | 🟢 | Modül 2.4 |
| 2.4.3 | Request okuma: Params, AllParams, Query, Queries | [04-03-request-okuma-params-allparams-query-queries.md](04-03-request-okuma-params-allparams-query-queries.md) | 🟢 | Modül 2.4 |
| 2.4.4 | Headers, GetReqHeaders, Req/Res API | [04-04-headers-getreqheaders-req-res-api.md](04-04-headers-getreqheaders-req-res-api.md) | 🟢 | Modül 2.4 |
| 2.4.5 | Body, BodyRaw — immutability kuralları | [04-05-body-bodyraw-immutability-kurallari.md](04-05-body-bodyraw-immutability-kurallari.md) | 🟢 | Modül 2.4 |
| 2.4.6 | Cookies, Cookie, ClearCookie, ExpireCookie | [04-06-cookies-cookie-clearcookie-expirecookie.md](04-06-cookies-cookie-clearcookie-expirecookie.md) | 🟢 | Modül 2.4 |
| 2.4.7 | Cookie: CHIPS, Partitioned, SameSite, Secure | [04-07-cookie-chips-partitioned-samesite-secure.md](04-07-cookie-chips-partitioned-samesite-secure.md) | 🟢 | Modül 2.4 |
| 2.4.8 | Generic helpers: fiber.Params[T], fiber.Query[T], fiber.Get[T], fiber.Convert | [04-08-generic-helpers-fiber-params-t-fiber-query-t-fiber-get-t-fiber-convert.md](04-08-generic-helpers-fiber-params-t-fiber-query-t-fiber-get-t-fiber-convert.md) | 🟢 | Modül 2.4 |
| 2.4.9 | fiber.Locals[T] — tip güvenli locals | [04-09-fiber-locals-t-tip-guvenli-locals.md](04-09-fiber-locals-t-tip-guvenli-locals.md) | 🟢 | Modül 2.4 |
| 2.4.10 | Response: SendString, SendBytes, JSON, XML, CBOR, MsgPack | [04-10-response-sendstring-sendbytes-json-xml-cbor-msgpack.md](04-10-response-sendstring-sendbytes-json-xml-cbor-msgpack.md) | 🟢 | Modül 2.4 |
| 2.4.11 | Status, Format, Type, Set, Append | [04-11-status-format-type-set-append.md](04-11-status-format-type-set-append.md) | 🟢 | Modül 2.4 |
| 2.4.12 | Accept, Accepts, AcceptsLanguages, AcceptsCharsets, AcceptsEncodings | [04-12-accept-accepts-acceptslanguages-acceptscharsets-acceptsencodings.md](04-12-accept-accepts-acceptslanguages-acceptscharsets-acceptsencodings.md) | 🟢 | Modül 2.4 |
| 2.4.13 | Attachment, Download — dosya indirme | [04-13-attachment-download-dosya-indirme.md](04-13-attachment-download-dosya-indirme.md) | 🟢 | Modül 2.4 |
| 2.4.14 | SendFile — byte-range, güvenli dosya sunumu | [04-14-sendfile-byte-range-guvenli-dosya-sunumu.md](04-14-sendfile-byte-range-guvenli-dosya-sunumu.md) | 🟢 | Modül 2.4 |
| 2.4.15 | SendStream, SendStreamWriter, buffered streaming | [04-15-sendstream-sendstreamwriter-buffered-streaming.md](04-15-sendstream-sendstreamwriter-buffered-streaming.md) | 🟢 | Modül 2.4 |
| 2.4.16 | SendEarlyHints (HTTP 103) | [04-16-sendearlyhints-http-103.md](04-16-sendearlyhints-http-103.md) | 🟢 | Modül 2.4 |
| 2.4.17 | Redirect — yeni redirect API | [04-17-redirect-yeni-redirect-api.md](04-17-redirect-yeni-redirect-api.md) | 🟢 | Modül 2.4 |
| 2.4.18 | Locals / GetRespHeader / Set / Vary | [04-18-locals-getrespheader-set-vary.md](04-18-locals-getrespheader-set-vary.md) | 🟢 | Modül 2.4 |
| 2.4.19 | FullPath, Route, OriginalURL, BaseURL | [04-19-fullpath-route-originalurl-baseurl.md](04-19-fullpath-route-originalurl-baseurl.md) | 🟢 | Modül 2.4 |
| 2.4.20 | OverrideParam — parametre geçersiz kılma | [04-20-overrideparam-parametre-gecersiz-kilma.md](04-20-overrideparam-parametre-gecersiz-kilma.md) | 🟢 | Modül 2.4 |
| 2.4.21 | GetBytes / GetString — immutable buffer yardımcıları | [04-21-getbytes-getstring-immutable-buffer-yardimcilari.md](04-21-getbytes-getstring-immutable-buffer-yardimcilari.md) | 🟢 | Modül 2.4 |
| 2.4.22 | Değer gizleme (redact) — hassas veri maskeleme | [04-22-deger-gizleme-redact-hassas-veri-maskeleme.md](04-22-deger-gizleme-redact-hassas-veri-maskeleme.md) | 🟢 | Modül 2.4 |
| 2.4.23 | Drop() — sessiz bağlantı kapatma | [04-23-drop-sessiz-baglanti-kapatma.md](04-23-drop-sessiz-baglanti-kapatma.md) | 🟢 | Modül 2.4 |
| 2.4.24 | End() — yanıtı sonlandır | [04-24-end-yaniti-sonlandir.md](04-24-end-yaniti-sonlandir.md) | 🟢 | Modül 2.4 |
| 2.4.25 | NewWithCustomCtx — özel context sınıfı | [04-25-newwithcustomctx-ozel-context-sinifi.md](04-25-newwithcustomctx-ozel-context-sinifi.md) | 🟢 | Modül 2.4 |
| 2.4.26 | Is, Ip, IPs, Hostname, Protocol, Secure, XHR | [04-26-is-ip-ips-hostname-protocol-secure-xhr.md](04-26-is-ip-ips-hostname-protocol-secure-xhr.md) | 🟢 | Modül 2.4 |
| 2.4.27 | Fresh, Stale, ETag — önbellek kontrolü | [04-27-fresh-stale-etag-onbellek-kontrolu.md](04-27-fresh-stale-etag-onbellek-kontrolu.md) | 🟢 | Modül 2.4 |
| 2.5.1 | c.Bind() — JSON, XML, CBOR, MsgPack, form, query, header, cookie, URI | [05-01-c-bind-json-xml-cbor-msgpack-form-query-header-cookie-uri.md](05-01-c-bind-json-xml-cbor-msgpack-form-query-header-cookie-uri.md) | 🟡 | Modül 2.5 |
| 2.5.2 | Struct tag'leri: json, form, query, params, reqHeader, cookie | [05-02-struct-tag-leri-json-form-query-params-reqheader-cookie.md](05-02-struct-tag-leri-json-form-query-params-reqheader-cookie.md) | 🟡 | Modül 2.5 |
| 2.5.3 | Embedded struct binding | [05-03-embedded-struct-binding.md](05-03-embedded-struct-binding.md) | 🟡 | Modül 2.5 |
| 2.5.4 | Multipart form ve dosya binding | [05-04-multipart-form-ve-dosya-binding.md](05-04-multipart-form-ve-dosya-binding.md) | 🟡 | Modül 2.5 |
| 2.5.5 | Bind.All() — tüm kaynaklardan tek seferde | [05-05-bind-all-tum-kaynaklardan-tek-seferde.md](05-05-bind-all-tum-kaynaklardan-tek-seferde.md) | 🟡 | Modül 2.5 |
| 2.5.6 | Bind.Query / Bind.Body / Bind.URI ayrı metodlar | [05-06-bind-query-bind-body-bind-uri-ayri-metodlar.md](05-06-bind-query-bind-body-bind-uri-ayri-metodlar.md) | 🟡 | Modül 2.5 |
| 2.5.7 | Custom binder: RegisterCustomBinder | [05-07-custom-binder-registercustombinder.md](05-07-custom-binder-registercustombinder.md) | 🟡 | Modül 2.5 |
| 2.5.8 | XMLDecoder config — 3. parti XML kütüphanesi | [05-08-xmldecoder-config-3-parti-xml-kutuphanesi.md](05-08-xmldecoder-config-3-parti-xml-kutuphanesi.md) | 🟡 | Modül 2.5 |
| 2.5.9 | Validation: go-playground/validator entegrasyonu | [05-09-validation-go-playground-validator-entegrasyonu.md](05-09-validation-go-playground-validator-entegrasyonu.md) | 🟡 | Modül 2.5 |
| 2.5.10 | sync.Pool ile binding performansı | [05-10-sync-pool-ile-binding-performansi.md](05-10-sync-pool-ile-binding-performansi.md) | 🟡 | Modül 2.5 |
| 2.6.1 | app.State() — uygulama geneli durum | [06-01-app-state-uygulama-geneli-durum.md](06-01-app-state-uygulama-geneli-durum.md) | 🟡 | Modül 2.6 |
| 2.6.2 | SharedState — prefork-safe, çoklu process durum | [06-02-sharedstate-prefork-safe-coklu-process-durum.md](06-02-sharedstate-prefork-safe-coklu-process-durum.md) | 🟡 | Modül 2.6 |
| 2.6.3 | SetJSON, GetJSON, SetMsgPack, SetCBOR, SetXML | [06-03-setjson-getjson-setmsgpack-setcbor-setxml.md](06-03-setjson-getjson-setmsgpack-setcbor-setxml.md) | 🟡 | Modül 2.6 |
| 2.6.4 | SharedStorage ve SharedStatePrefix | [06-04-sharedstorage-ve-sharedstateprefix.md](06-04-sharedstorage-ve-sharedstateprefix.md) | 🟡 | Modül 2.6 |
| 2.6.5 | Services — bağımlılık ve yaşam döngüsü yönetimi | [06-05-services-bagimlilik-ve-yasam-dongusu-yonetimi.md](06-05-services-bagimlilik-ve-yasam-dongusu-yonetimi.md) | 🟡 | Modül 2.6 |
| 2.6.6 | Service bağımlılıkları (DependsOn) | [06-06-service-bagimliliklari-dependson.md](06-06-service-bagimliliklari-dependson.md) | 🟡 | Modül 2.6 |
| 2.6.7 | OnInit, OnStart, OnStop hook'ları | [06-07-oninit-onstart-onstop-hook-lari.md](06-07-oninit-onstart-onstop-hook-lari.md) | 🟡 | Modül 2.6 |
| 2.7.1 | fiber.AcquireClient() / ReleaseClient() | [07-01-fiber-acquireclient-releaseclient.md](07-01-fiber-acquireclient-releaseclient.md) | 🟡 | Modül 2.7 |
| 2.7.2 | GET/POST/PUT/DELETE istekleri | [07-02-get-post-put-delete-istekleri.md](07-02-get-post-put-delete-istekleri.md) | 🟡 | Modül 2.7 |
| 2.7.3 | Header, query, body, timeout ayarları | [07-03-header-query-body-timeout-ayarlari.md](07-03-header-query-body-timeout-ayarlari.md) | 🟡 | Modül 2.7 |
| 2.7.4 | Streaming response body | [07-04-streaming-response-body.md](07-04-streaming-response-body.md) | 🟡 | Modül 2.7 |
| 2.7.5 | HostClient ve LBClient — yük dengeleme | [07-05-hostclient-ve-lbclient-yuk-dengeleme.md](07-05-hostclient-ve-lbclient-yuk-dengeleme.md) | 🟡 | Modül 2.7 |
| 2.7.6 | Mevcut fasthttp client'tan oluşturma | [07-06-mevcut-fasthttp-client-tan-olusturma.md](07-06-mevcut-fasthttp-client-tan-olusturma.md) | 🟡 | Modül 2.7 |
| 2.7.7 | Iterator metodları (Go 1.23+ range) | [07-07-iterator-metodlari-go-1-23-range.md](07-07-iterator-metodlari-go-1-23-range.md) | 🟡 | Modül 2.7 |
| 2.7.8 | Retry addon — otomatik yeniden deneme | [07-08-retry-addon-otomatik-yeniden-deneme.md](07-08-retry-addon-otomatik-yeniden-deneme.md) | 🟡 | Modül 2.7 |
| 2.7.9 | DialDualStack — IPv6 desteği | [07-09-dialdualstack-ipv6-destegi.md](07-09-dialdualstack-ipv6-destegi.md) | 🟡 | Modül 2.7 |
| 2.8.1 | fiber.Storage arayüzü | [08-01-fiber-storage-arayuzu.md](08-01-fiber-storage-arayuzu.md) | 🟡 | Modül 2.8 |
| 2.8.2 | Redis, PostgreSQL, MySQL, MongoDB, SQLite | [08-02-redis-postgresql-mysql-mongodb-sqlite.md](08-02-redis-postgresql-mysql-mongodb-sqlite.md) | 🟡 | Modül 2.8 |
| 2.8.3 | Memcache, S3, DynamoDB, etcd, NATS, Badger, ClickHouse | [08-03-memcache-s3-dynamodb-etcd-nats-badger-clickhouse.md](08-03-memcache-s3-dynamodb-etcd-nats-badger-clickhouse.md) | 🟡 | Modül 2.8 |
| 2.8.4 | Storage + session/cache/limiter entegrasyonu | [08-04-storage-session-cache-limiter-entegrasyonu.md](08-04-storage-session-cache-limiter-entegrasyonu.md) | 🟡 | Modül 2.8 |
| 2.8.5 | context.Context destekli storage metodları | [08-05-context-context-destekli-storage-metodlari.md](08-05-context-context-destekli-storage-metodlari.md) | 🟡 | Modül 2.8 |
| 2.9.1 | View engine konfigürasyonu | [09-01-view-engine-konfigurasyonu.md](09-01-view-engine-konfigurasyonu.md) | 🟡 | Modül 2.9 |
| 2.9.2 | HTML, Django, Handlebars, Pug, Jet, Mustache, Ace, Amber, Slim | [09-02-html-django-handlebars-pug-jet-mustache-ace-amber-slim.md](09-02-html-django-handlebars-pug-jet-mustache-ace-amber-slim.md) | 🟡 | Modül 2.9 |
| 2.9.3 | ReloadViews() — hot-reload | [09-03-reloadviews-hot-reload.md](09-03-reloadviews-hot-reload.md) | 🟡 | Modül 2.9 |
| 2.9.4 | c.Render() — şablon render | [09-04-c-render-sablon-render.md](09-04-c-render-sablon-render.md) | 🟡 | Modül 2.9 |
| 2.10.1 | Extractor pattern nedir? | [10-01-extractor-pattern-nedir.md](10-01-extractor-pattern-nedir.md) | 🟡 | Modül 2.10 |
| 2.10.2 | Header, cookie, query, form extractor'ları | [10-02-header-cookie-query-form-extractor-lari.md](10-02-header-cookie-query-form-extractor-lari.md) | 🟡 | Modül 2.10 |
| 2.10.3 | Metadata ve güvenlik doğrulaması | [10-03-metadata-ve-guvenlik-dogrulamasi.md](10-03-metadata-ve-guvenlik-dogrulamasi.md) | 🟡 | Modül 2.10 |
| 2.10.4 | Session ve KeyAuth'ta extractor kullanımı | [10-04-session-ve-keyauth-ta-extractor-kullanimi.md](10-04-session-ve-keyauth-ta-extractor-kullanimi.md) | 🟡 | Modül 2.10 |

← [Eğitim ana sayfa](../README.md) · [EGITIM.md](../../EGITIM.md)
---

**Serhan KARAKOÇ** · [GitHub](https://github.com/serhankarakoc) · [LinkedIn](https://www.linkedin.com/in/serhankarakoc/)