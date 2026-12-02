# Personal Investment Dashboard — proiectare la nivel înalt

**Laboratorul 10 | RFC-10-S | Versiunea 1.0 | Statut: propus pentru revizuire**

Destinat proprietarului produsului și echipei de inginerie. Document asociat: [FEATURE-DESIGN.md](FEATURE-DESIGN.md). Nu reprezintă o implementare sau o aprobare deja obținută.

## 1. Problema și domeniul

Investitorul are nevoie de o imagine coerentă a pieței și de o listă personală de instrumente urmărite, fără a confunda cotațiile întârziate cu date în timp real. Promisiunea produsului este consultarea rapidă a datelor financiare acceptate, cu indicarea actualității și protejarea listei private.

Actorii sunt utilizatorul autentificat, furnizorul de identitate extern și Market Data Provider. Obiectivele sunt navigarea și căutarea acțiunilor, consultarea clasamentului trending, detaliilor, prețurilor și istoricului, gestionarea Watchlist și recuperarea controlată după erori.

Domeniu: acțiuni comune active NYSE/NASDAQ în USD, aproximativ 4000 de instrumente, istoric zilnic de un an. Instrumentele inactive pot rămâne în catalogul istoric. Non-obiective: ordine, Holdings, profit/pierdere, SSE, partajare publică, ETF, date în timp real și recomandări financiare. Furnizorul poate întârzia, limita cererile sau transmite date invalide; acreditările lui rămân pe server.

## 2. Cerințe funcționale

### MUST
- F1: Utilizatorul autentificat poate consulta Overview, Trending, căutarea după nume/simbol și filtrele după bursă, sector și stare.
- F2: Detaliile, cotația și istoricul zilnic sunt accesibile separat; prețul include timpul sursei și starea de actualitate.
- F3: Collector validează loturile, persistă datele acceptate și checkpoint-ul atomic și reia sincronizarea după erori; o cotație mai veche nu suprascrie una mai nouă.
- F4: Proprietarul poate citi, adăuga sau elimina elemente Watchlist. Identitatea proprietarului provine din token verificat. Repetarea PUT/DELETE este sigură.
- F5: După confirmarea unei modificări persistente, următoarea citire reușită reflectă modificarea în lipsa unei scrieri ulterioare, indiferent de instanță.
- F6: La lipsa prețului sau depășirea limitei de actualitate, API returnează price null și freshness unavailable; la o defecțiune de infrastructură fără alternativă validă, returnează 503.

### SHOULD
- Reutiliza datele publice prin L1 și Redis; o excepție este permisă când cache-ul este indisponibil, în limitele fallback-ului.
- Încălzi controlat cheile populare înainte de deschiderea pieței și după recuperare.
- Afișa rezultate parțiale ale ecranului atunci când numai o cerere independentă eșuează.

### MUST NOT
- Expune liste private altor utilizatori sau plasa identități private în cache comun.
- Afișa zero în locul unui preț lipsă, rescrie artificial timpul sursei sau confirma o salvare neconfirmată.
- Declanșa o solicitare către furnizor pentru fiecare citire a utilizatorului.

## 3. Calitate și volum de lucru

| ID | Măsură și țintă | Condiție |
|---|---|---|
| Q1 | P95 citiri corecte ≤ 2 s | Volum țintă, dependențe disponibile |
| Q2 | P95 Stock price ≤ 500 ms | 720 RPS, inclusiv cache rece și pierderea unei instanțe Dashboard |
| Q3 | Disponibilitate 99,99% în sesiune; 99,9% în afara ei | Ferestre separate, citiri corecte / cereri valide; erorile rapide nu sunt succes |
| Q4 | Preț: ≤15 min delayed; >15–30 min extraDelayed; >30 min unavailable | Sesiune regulată NYSE/NASDAQ, timp UTC al furnizorului |
| Q5 | Următoarea citire reușită vede 100% din modificările Watchlist confirmate | Fără scriere ulterioară, inclusiv altă instanță |
| Q6 | Istoric zilnic de un an | Sesiuni încheiate, fără completarea artificială a punctelor lipsă |

În afara sesiunii se afișează ultima închidere confirmată (closed); dacă lipsește, unavailable. Calendarul bursier include sărbători și sesiuni scurte.

| Utilizatori simultani | Trafic constant total RPS | La deschidere cu rezerva Lab 2 |
|---:|---:|---:|
| 300 | 79,2 | 103 |
| 3000 | 792 | 1030 |
| 30000 | 7920 | 10296 |

Lab 4 dimensionează separat Stock price pentru 3000 utilizatori: 600 × 1,20 = 720 RPS. Patru instanțe de 250 RPS oferă 750 după pierderea uneia; trei replici de 400 RPS oferă 800 după pierderea uneia. Liderul nu este inclus. Nu se presupune un hit rate. Capacitățile sunt ipoteze didactice; celelalte operații, autentificarea și trafic combinat necesită măsurători. Configurația nu demonstrează 10296 RPS sau disponibilitatea Q3.

## 4. Arhitectură

### System View

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000"}}}%%
flowchart LR
 U[User] -->|Cereri autentificate| S[Personal Investment Dashboard]
 S -->|Date si rezultate| U
 I[Identity Provider] -->|Token emis| U
 S -->|Chei si metadate verificare| I
 S -->|Solicita date| P[Market Data Provider]
 P -->|Date intarziate sau erori| S
```

### Container View

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000"}}}%%
flowchart TB
 U[User] -->|HTTPS Bearer| LB
 I[Identity Provider]
 P[Market Data Provider]
 subgraph S[Personal Investment Dashboard]
 LB[L7 Load Balancer]
 A[Dashboard Application - 4 instances]
 C[Market Data Collector]
 R[(Redis L2)]
 W[(User Data Store)]
 subgraph M[Market Data Store]
 L[(Write Leader)]
 D[(3 Read Replicas)]
 L -->|Replicare asincrona| D
 end
 LB -->|Round Robin ready| A
 A -->|Cache public| R
 A -->|Citiri publice| D
 A -->|Citiri care cer ultima valoare| L
 A -->|Watchlist privata| W
 C -->|Date validate si checkpoint| L
 end
 A -->|Metadate verificare token| I
 C -->|Cereri server| P
 P -->|Date sau erori| C
```

| Element | Responsabilitate |
|---|---|
| Load Balancer | Rutare HTTP către instanțe ready, fără afinitate de sesiune |
| Dashboard Application | API v1, verificare identitate, reguli de piață și Watchlist; L1 local reconstructibil |
| Collector | Sincronizare periodică, validare, backoff și progres durabil |
| Market Data Store | Lider pentru scrieri, replici eligibile pentru citiri; prag propus lag 5 s |
| Redis | Cache public L2 fără persistență; nu stabilește starea produsului |
| User Data Store | Apartenența privată și modificările confirmate; citire consistentă |

### Date și contracte

| Înregistrare (Lab 5) | Stare stabilită |
|---|---|
| Stock, stock_id | Catalog, bursă, monedă, active |
| LatestPrice, stock_id | Preț acceptat și provider_time |
| DailyPrice, stock_id + session_date | Închidere confirmată și timpul sursei |
| SyncRecord, sync_id | checkpoint, accepted_at, attempted_at, status |
| Watchlist, owner_id | Proprietate derivată din identitatea externă |
| WatchlistItem, owner_id + stock_id | Apartenență unică și added_at |

Freshness, counts și trending sunt derivate, nu fapte persistente. Trending ordonează descrescător valoarea absolută a variației procentuale față de închiderea precedentă, apoi stockId ascendent; exclude instrumente inactive și date neacceptabile. API camelCase, date stocate snake_case, prețuri API ca șiruri zecimale. Contractul complet rămâne [OpenAPI Lab 5](../lab-5/openapi.json). Identitatea externă înlocuiește conturile/sesiunile locale din Lab 3; User Data Store păstrează Watchlist, nu parole. Aceasta este schimbarea deja introdusă de Lab 5.

## 5. Parcurs principal și defecțiuni

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#ffffff","actorBorder":"#000000","actorTextColor":"#000000","signalColor":"#000000","signalTextColor":"#000000","noteBkgColor":"#ffffff"}}}%%
sequenceDiagram
 actor U as User
 participant S as Dashboard System
 U->>S: GET /v1/stocks/trending
 S-->>U: Lista ordonata sau lista goala
 U->>S: GET /v1/stocks/{stockId}
 S-->>U: Metadate
 U->>S: GET /v1/stocks/{stockId}/price
 alt Pret acceptabil
 S-->>U: 200 price si freshness
 else Furnizor indisponibil si pret expirat
 S-->>U: 200 price null, unavailable
 else Sursa persistenta indisponibila fara cache valid
 S-->>U: 503
 end
 U->>S: GET /v1/stocks/{stockId}/history
 S-->>U: Istoric sau eroare explicita
 U->>S: GET /v1/watchlist
 S-->>U: Lista privata
 U->>S: PUT /v1/watchlist/items/{stockId}
 alt Salvare confirmata
 S-->>U: 200 WatchItem
 U->>S: GET /v1/watchlist
 S-->>U: Lista actualizata
 else Salvare neconfirmata
 S-->>U: 503, succes neconfirmat
 U->>S: GET /v1/watchlist dupa recuperare
 S-->>U: Starea persistenta
 end
```

Toate apelurile sunt autentificate. Punctul de succes al adăugării este commit-ul WatchlistItem; o recitire confirmă starea. În caz de răspuns pierdut, PUT poate fi repetat fără un duplicat. Istoricul necesită start/end conform Lab 5; exemplul de secvență omite query string pentru lizibilitate. UI arată încărcare, listă goală, timestamp și avertismente, iar 429 impune Retry-After. Dacă identitatea nu este validă, 401; dacă furnizorul de identitate nu permite verificarea, 503, fără acces privat.

## 6. Alternative și decizie (ADR-10-S)

| Criteriu | A: aplicație unică cu job intern | B: Dashboard și Collector separate |
|---|---|---|
| F1–F6 | API și sincronizare în același deployment; lease durabil pentru un singur job activ, aceleași store-uri | API stateless și proces Collector separat, checkpoint atomic |
| Q1–Q2 | Pool separat și limite CPU pentru job; test mixt obligatoriu | Izolare a resurselor de colectare; test de încărcare API și DB |
| Q3–Q6 | Replici, cache și reluare job după restart; deploy comun poate afecta ambele fluxuri | Replici, cache, reluare Collector independentă; aceleași reguli de date |
| Avantaj | Mai puține deployment-uri | Scalare și recuperare independente |
| Cost/risc | Contenție și coordonarea jobului între instanțe | Două deployment-uri, monitorizare și operare suplimentară |

**Decizie propusă:** B, menținând Lab 3–5. Motiv decisiv: cererile de citire nu trebuie să concureze direct cu sincronizarea și retry-urile furnizorului pentru resursele procesului. Consecință negativă: coordonarea și operarea a două aplicații. Ambele pot satisface cerințele numai după verificarea capacității și recuperării; nu introducem broker sau microservicii suplimentare fără nevoie demonstrată.

## 7. Riscuri și întrebări deschise

| Risc | Efect | Responsabil (rol) | Acțiune și termen |
|---|---|---|---|
| Furnizor indisponibil >30 min | Q4, preț indisponibil | Inginer Collector | Test timeout/rate limit și observabilitate înainte de release |
| Redis gol + trafic mixt | Q1/Q2, suprasarcină | Backend/platformă | Test cache rece și limitare înainte de acceptarea capacității |
| Lag sau pierdere lider | Date recente pierdute în replicare asincronă | DBA | Definiție RPO/RTO, fencing și restaurare testată înainte de producție |
| Token sau ownership verificat greșit | Expunere date private | Inginer securitate | Teste negative token și acces între proprietari înainte de release |
| Load Balancer/User Data Store indisponibile | Q3 neîndeplinit | Platformă/DBA | Redundanță, failover și monitorizare înainte de producție |

| Întrebare | Responsabil | Acțiune | Necesită răspuns |
|---|---|---|---|
| Sunt reale volumele și costurile tuturor rutelor? | Product owner + backend | Măsurare workload reprezentativ | Înainte de acceptarea dimensionării |
| Permite licența și quota furnizorului 4000 simboluri/minut? | Product owner + Collector | Verifică loturi și contract | Înainte de implementarea sincronizării |
| Ce RPO/RTO sunt acceptabile? | Product owner + DBA | Acord și teste de recuperare | Înainte de alegerea failover |
| Care este bugetul concurent al History/Overview? | Backend | Benchmark și rezervare capacitate | Înainte de testul mixt |

## 8. Pregătirea implementării și revizuirea

1. Confirmați scope, workload și contract OpenAPI Lab 5.
2. Implementați stocarea acceptată și Collector, apoi API și autorizarea Watchlist.
3. Configurați replicarea, LB și cache conform RFC-10-F; testați mai întâi fără cache.
4. Testați pierderea unei instanțe, cache rece, expirarea sursei, 429, răspuns pierdut PUT și izolarea proprietarilor.
5. Măsurați P95, rata citirilor corecte, lag și recuperare; aprobați release numai după verificarea criteriilor.

Surse: [Lecture 10](https://github.com/iuliik027/system-design-labs/blob/main/lectures/lecture-10-engineering-design-documents-rfcs-and-adrs.md), [Lab 2](../lab-2/), [Lab 3](../lab-3/), [Lab 4](../lab-4/), [Lab 5](../lab-5/SOLUTION.md).
