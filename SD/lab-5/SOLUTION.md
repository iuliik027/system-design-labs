# Lucrare de laborator nr. 5 – Modelarea datelor și API

**Produs:** Personal Investment Dashboard

## 1. Modelul logic

Păstrăm acțiunile comune USD de pe NYSE/NASDAQ, aproximativ 4000 de instrumente, istoricul zilnic de un an și sincronizarea independentă de citiri. Obiectivele rămân P95 2 s, respectiv 500 ms pentru preț, disponibilitate 99,99% în sesiune și 99,9% în afara ei. Lab 4 păstrează patru instanțe și trei replici de citire pentru ținta particulară de 720 RPS. Nu includem ordine, Holdings, P&L, SSE sau partajare. Identitatea vine de la un sistem extern; față de Lab 3 eliminăm modelarea locală a conturilor și sesiunilor, păstrând User Data Store pentru Watchlist.

### Entități și câmpuri

În tabel, „obligatoriu” înseamnă că lipsa câmpului invalidează înregistrarea. Identificatorul extern al proprietarului este stabil și include domeniul emitentului identității.

| Entitate / scop / identitate | Câmp stocat | Semnificație | Exemplu | Regulă de lipsă |
|---|---|---|---|---|
| Stock – catalog; stock_id | stock_id | Identificator stabil în catalog | NASDAQ:AAPL | obligatoriu |
| Stock | symbol | Simbol bursier | AAPL | obligatoriu |
| Stock | name | Denumire | Apple Inc. | obligatoriu |
| Stock | exchange | Bursa | NASDAQ | obligatoriu |
| Stock | currency | Moneda | USD | obligatoriu |
| Stock | sector | Sector economic | Technology | null dacă necunoscut |
| Stock | active | Instrument activ | true | obligatoriu |
| LatestPrice – ultima cotație; stock_id | stock_id | Referință Stock | NASDAQ:AAPL | obligatoriu |
| LatestPrice | price | Preț acceptat pozitiv | 195.42 | obligatoriu; lipsa întregii înregistrări înseamnă indisponibil |
| LatestPrice | provider_time | Momentul cotației UTC | 2026-12-02T14:45:00Z | obligatoriu |
| DailyPrice – închidere zilnică; stock_id + session_date | stock_id | Referință Stock | NASDAQ:AAPL | obligatoriu |
| DailyPrice | session_date | Data sesiunii NY | 2026-12-01 | obligatoriu |
| DailyPrice | close | Preț de închidere pozitiv | 194.18 | obligatoriu |
| DailyPrice | provider_time | Momentul sursei UTC | 2026-12-01T21:00:00Z | obligatoriu |
| Watchlist – listă privată; owner_id | owner_id | Identitate externă verificată | issuer:alice | obligatoriu |
| WatchlistItem – apartenență; owner_id + stock_id | owner_id | Referință proprietar Watchlist | issuer:alice | obligatoriu |
| WatchlistItem | stock_id | Referință Stock | NASDAQ:AAPL | obligatoriu |
| WatchlistItem | added_at | Momentul adăugării UTC | 2026-12-02T15:00:00Z | obligatoriu |
| SyncRecord – progres; sync_id | sync_id | Identitatea fluxului și lotului | prices:batch42 | obligatoriu |
| SyncRecord | data_kind | Tip date | prices | obligatoriu |
| SyncRecord | attempted_at | Momentul încercării | 2026-12-02T15:00:00Z | obligatoriu |
| SyncRecord | accepted_at | Ultima acceptare a lotului | 2026-12-02T14:59:00Z | null înaintea succesului |
| SyncRecord | checkpoint | Poziția ultimului lot confirmat | batch41 | null înaintea succesului |
| SyncRecord | status | Rezultat încercare | rate_limited | obligatoriu |

ExternalIdentity este actorul extern, nu tabel local. Un proprietar are zero sau o listă (lista absentă se citește ca goală), o listă are zero sau mai multe elemente. Un Stock are zero sau un preț curent, zero sau mai multe închideri și poate apărea în mai multe liste. SyncRecord descrie loturi, nu o relație obligatorie per Stock.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000"}}}%%
erDiagram
    EXTERNAL_IDENTITY ||--o| WATCHLIST : owns
    WATCHLIST ||--o{ WATCHLIST_ITEM : contains
    STOCK ||--o{ WATCHLIST_ITEM : identifies
    STOCK ||--o| LATEST_PRICE : has
    STOCK ||--o{ DAILY_PRICE : records
    STOCK {
        string stock_id PK
        string symbol
        string name
        string exchange
        string currency
        string sector
        boolean active
    }
    LATEST_PRICE {
        string stock_id PK,FK
        decimal price
        datetime provider_time
    }
    DAILY_PRICE {
        string stock_id PK,FK
        date session_date PK
        decimal close
        datetime provider_time
    }
    WATCHLIST {
        string owner_id PK
    }
    WATCHLIST_ITEM {
        string owner_id PK,FK
        string stock_id PK,FK
        datetime added_at
    }
    SYNC_RECORD {
        string sync_id PK
        string data_kind
        datetime attempted_at
        datetime accepted_at
        string checkpoint
        string status
    }
```

### Fapte și valori derivate

Prețurile și momentele sursei sunt fapte stocate. Închiderea precedentă se obține din DailyPrice (ultima sesiune anterioară celei curente); nu este duplicată logic. Numărul de acțiuni active, numărul de prețuri disponibile și freshness sunt calculate. În sesiune, vechimea până la 15 minute este delayed; peste 15 până la 30 minute este extraDelayed; peste 30 minute sau lipsa prețului înseamnă unavailable. În afara sesiunii se afișează ultima închidere confirmată (closed), altfel unavailable. Prețul indisponibil este null, nu zero. Trending: sortare descrescătoare după valoarea absolută a variației procentuale față de închiderea precedentă, cu stockId ascendent la egalitate. Formula: 100 × (preț curent − închidere precedentă) / închidere precedentă. Excludem instrumentele inactive și cele fără date acceptabile; folosim aritmetică zecimală. API folosește camelCase, prețuri în șiruri zecimale și UTC ISO 8601. Cache-urile nu sunt sursa adevărului.

## 2. Inventarul API REST

Bază demonstrativă: http://127.0.0.1:8000. Toate operațiile cer Authorization: Bearer <token>. Rutele private folosesc exclusiv proprietarul din identitatea verificată; nu acceptă ownerId din client.

| Acțiune | Metodă și cale | Intrare | Succes / model | Acces |
|---|---|---|---|---|
| Overview | GET /v1/market/overview | fără | 200 Overview | autentificat |
| Filtrare, căutare | GET /v1/stocks | q, exchange, sector, active, page, limit | 200 StockPage | autentificat |
| Trending | GET /v1/stocks/trending | page, limit | 200 TrendPage | autentificat |
| Detalii | GET /v1/stocks/{stockId} | stockId | 200 Stock | autentificat |
| Preț | GET /v1/stocks/{stockId}/price | stockId | 200 Price | autentificat |
| Istoric | GET /v1/stocks/{stockId}/history | stockId, start, end, page, limit | 200 History | autentificat |
| Citire listă | GET /v1/watchlist | page, limit | 200 WatchPage | proprietar |
| Adăugare | PUT /v1/watchlist/items/{stockId} | stockId, fără body | 200 WatchItem | proprietar |
| Eliminare | DELETE /v1/watchlist/items/{stockId} | stockId, fără body | 204 fără body | proprietar |

### Validare și comportament

- stockId obligatoriu: NASDAQ sau NYSE, două puncte și simbol 1–16 caractere majuscule/cifre/punct/cratimă. ID valid dar Stock necunoscut: 404 (eliminarea unui element absent rămâne 204).
- q și sector opționale, 1–80 caractere; q caută subșir fără diferență între majuscule și minuscule în nume sau simbol; sector este potrivire exactă. exchange opțional: NASDAQ/NYSE. active implicit true, boolean. Filtrele preced paginarea; sortare stockId ascendent.
- page implicit 1, interval 1–10000; limit implicit 20, interval 1–100. nextPage este null la ultima pagină, altfel numărul următor. Trending utilizează clasamentul definit mai sus. Istoricul este ordonat cronologic ascendent, Watchlist după stockId. Paginile nu constituie snapshot: datele schimbate între cereri pot modifica rezultatele.
- start/end obligatorii, format YYYY-MM-DD, inclusive, start <= end, în retenția de un an, numai sesiuni încheiate. complete indică acoperirea intervalului întreg, nu doar a paginii; date incomplete nu sunt inventate.
- Detaliile includ metadatele; prețul și istoricul au operații separate. Prețul lipsă sau prea vechi produce 200 cu freshness unavailable și price null, sursa defectă fără cache acceptabil produce 503.
- PUT este idempotent, validează Stock activ înainte de adăugare; addedAt este generat de server și păstrat la repetare. DELETE este idempotent. Confirmarea este după salvarea persistentă; următoarea citire reușită reflectă modificarea în orice instanță. Nu acceptăm câmpuri controlate de server în intrare.
- Erori comune documentate: 400 input invalid, 401 identitate absentă/invalidă, 404 resursă necunoscută sau nevizibilă, 429 limitare, 503 indisponibilitate. Nicio rută nu acceptă ID-ul altui proprietar. 429 include Retry-After în secunde; clientul așteaptă, aplică backoff cu jitter și nu repetă agresiv. Stubul nu implementează limitatorul.

### Exemple JSON (date fictive, ceas demonstrativ 2026-12-02 15:00 UTC)

GET /v1/market/overview:
```json
{"activeCount":1,"availablePriceCount":1,"asOf":"2026-12-02T15:00:00Z"}
```
GET /v1/stocks?exchange=NASDAQ&q=apple&limit=20 (200):
```json
{"items":[{"stockId":"NASDAQ:AAPL","symbol":"AAPL","name":"Apple Inc.","exchange":"NASDAQ","currency":"USD","sector":"Technology","active":true}],"nextPage":null}
```
GET /v1/stocks?exchange=NYSE (200, rezultat gol):
```json
{"items":[],"nextPage":null}
```
GET /v1/stocks?limit=0 (400):
```json
{"error":{"code":"invalid_input","message":"Invalid request parameters"}}
```
GET /v1/watchlist înainte de adăugare (200):
```json
{"items":[],"nextPage":null}
```
DELETE /v1/watchlist/items/NASDAQ:AAPL (204): fără corp.

### Politici comune

Versiunea majoră apare în URL (/v1). Adăugarea unui câmp de răspuns opțional este compatibilă pentru clienți toleranți la câmpuri noi; redenumirea stockId sau schimbarea tipului price este breaking și necesită /v2. În producție, Bearer token emis de furnizorul de identitate, verificat criptografic (emitent, destinatari, expirare); demo acceptă doar două tokenuri fixe, nu este securitate reală. HTTPS în producție. Datele private nu sunt memorate în cache comun și răspunsurile private trebuie marcate no-store. Collector comunică server-to-server cu furnizorul, cu acreditări server, validează loturile și persistă datele acceptate cu checkpoint atomic. Browserul nu apelează furnizorul; Redis și L1 nu au endpointuri publice. TTL nu substituie verificarea timpului sursă.

## 3. OpenAPI generat din sursă

Fișiere: main.py, requirements.txt, generate_openapi.py, openapi.json, verification.md. Din folderul laboratorului:

```bash
python -m pip install -r requirements.txt
python generate_openapi.py
python -m uvicorn main:app --reload
```

Deschide http://127.0.0.1:8000/docs pentru Swagger UI, sau încarcă openapi.json în https://editor.swagger.io/. Handler-ele sunt STUB cu date fictive și ceas fix; Watchlist demo este în memorie, nu implementarea persistentă multi-instanță. Validarea produce 400, iar schema nu publică răspunsul automat 422. Corectările se fac în main.py și se regenerează fișierul.

## 4. Flux client

Bază: http://127.0.0.1:8000; fiecare cerere trimite `Authorization: Bearer demo-alice` (doar local). Ordinea apelurilor:

1. GET /v1/stocks/trending?page=1&limit=20 – deschidere trending.
```json
{"items":[{"stock":{"stockId":"NASDAQ:AAPL","symbol":"AAPL","name":"Apple Inc.","exchange":"NASDAQ","currency":"USD","sector":"Technology","active":true},"changePercent":"0.64"}],"nextPage":null}
```
2. GET /v1/stocks/NASDAQ:AAPL – metadate detaliu.
```json
{"stockId":"NASDAQ:AAPL","symbol":"AAPL","name":"Apple Inc.","exchange":"NASDAQ","currency":"USD","sector":"Technology","active":true}
```
3. GET /v1/stocks/NASDAQ:AAPL/price – cotație.
```json
{"stockId":"NASDAQ:AAPL","price":"195.42","currency":"USD","providerTime":"2026-12-02T14:45:00Z","freshness":"delayed"}
```
4. GET /v1/stocks/NASDAQ:AAPL/history?start=2026-12-01&end=2026-12-01 – grafic zilnic demonstrativ.
```json
{"items":[{"sessionDate":"2026-12-01","close":"194.18","providerTime":"2026-12-01T21:00:00Z"}],"nextPage":null,"complete":true}
```
5. GET /v1/watchlist – starea listei private (continuă paginile dacă este necesar).
```json
{"items":[],"nextPage":null}
```
6. PUT /v1/watchlist/items/NASDAQ:AAPL – fără body; rezultat 200.
```json
{"stockId":"NASDAQ:AAPL","addedAt":"2026-12-02T15:00:00Z"}
```
7. GET /v1/watchlist – confirmarea prin recitire.
```json
{"items":[{"stockId":"NASDAQ:AAPL","addedAt":"2026-12-02T15:00:00Z"}],"nextPage":null}
```

UI: indicator de încărcare pentru trending, detalii, preț și grafic; afișarea datelor și momentului cotației la succes; pentru listă goală, mesaj „Nu există rezultate”; pentru Watchlist goală, invitație de adăugare. La 401 solicită autentificare, la 400 indică intrarea invalidă, la 404 resursa nu este disponibilă, la 429 respectă Retry-After, la 503 arată indisponibilitatea și permite reîncercarea. Prețul unavailable nu este afișat ca zero. Butonul de adăugare nu confirmă succesul înaintea răspunsului; când rezultatul este necunoscut, recitește lista. Eșecul graficului nu ascunde metadatele disponibile.

## 5. Surse și concluzie

- [Lecture 6](https://github.com/iuliik027/system-design-labs/blob/main/lectures/lecture-06-api-design-and-data-modeling.md)
- [FastAPI](https://fastapi.tiangolo.com/tutorial/first-steps/)
- [Swagger Editor](https://editor.swagger.io/)

Modelul logic precedă contractul REST, iar documentul OpenAPI este generat din definițiile FastAPI. Schema, exemplele și fluxul client constituie baza implementării ulterioare. Capacitatea și persistența reale nu sunt demonstrate de stub.
