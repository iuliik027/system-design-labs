# Stock price — proiectare la nivel mediu

**Laboratorul 10 | RFC-10-F | Versiunea 1.0 | Statut: propus pentru revizuire**

Document părinte: [SYSTEM-DESIGN.md](SYSTEM-DESIGN.md). Public: inginerii API, Collector, DBA și platformă.

## 1. Problema și domeniul

Citirea prețului curent domină volumul de cereri. Trebuie să reutilizăm datele publice fără a transforma o cotație veche într-una aparent actuală și fără a supraîncărca sursa persistentă când Redis repornește. Funcționalitatea necesită proiectare medie deoarece implică API, L1, Redis, replici, Collector, reguli de actualitate și recuperare. Domeniul începe la GET Stock price și se termină la răspuns; include preîncălzirea și protejarea fallback-ului. Exclude proiectarea completă a jobului de colectare, History, Watchlist, tranzacții și interfața vizuală.

## 2. Cerințe și obiective

### MUST
- FR1: Verifică tokenul și stockId înainte de acces; rezultatul public poate fi partajat între utilizatori autentificați.
- FR2: Consultă datele acceptate și verifică timpul sursei la fiecare răspuns, inclusiv cache hit.
- FR3: Cache miss sau indisponibilitate Redis permit fallback limitat la replici eligibile; fără solicitare nouă către furnizor.
- FR4: Prețul lipsă sau prea vechi este unavailable, price null; eroarea de stocare fără cache acceptabil produce 503.
- FR5: Pierderea L1 sau Redis nu pierde fapte persistente; recuperarea reconstruiește cache-ul controlat.

### SHOULD
- Deduplică solicitările concurente pentru aceeași cheie în fiecare instanță; încălzește cheile populare în limita capacității.

### MUST NOT
- Stoca date private, extinde TTL-ul unei valori copiate din Redis sau afișa o intrare expirată.
- Înlocui provider_time cu cached_at sau folosi Write Leader drept capacitate publică de rutină.

| Măsură | Țintă | Condiție |
|---|---|---|
| P95 Stock price | ≤500 ms | 720 RPS, cache rece, o instanță Dashboard pierdută, dependențe necesare sănătoase |
| Termen total | 2 s | Cereri valide; la depășire 503 |
| Vechime sursă | maximum 30 min în sesiune | La momentul răspunsului |
| Capacitate | 4 × 250, după o pierdere 750 RPS | Cost per cerere similar, ipoteză Lab 4 |
| Capacitate replici | 3 × 400, după o pierdere 800 RPS | Lider exclus, fără hit rate presupus |

Q3 de disponibilitate din documentul părinte rămâne aplicabil. Nu se revendică atingerea țintelor fără teste.

## 3. Arhitectură și contracte

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000"}}}%%
flowchart LR
 U[User] -->|GET price| B[L7 Load Balancer]
 I[Identity Provider]
 P[Market Data Provider]
 subgraph S[Dashboard - Stock price]
 B -->|Ready instance| A[Dashboard Application with L1]
 A -->|Public cache| R[(Redis L2)]
 A -->|Bounded reads| D[(Market Data Store Read Replicas)]
 C[Market Data Collector] -->|Commit accepted data| W[(Market Data Store Write Leader)]
 W -->|Replicate| D
 end
 A -->|Verify issuer keys| I
 C -->|Periodic sync| P
 P -->|Data or failure| C
```

### Contract HTTP existent (Lab 5)

`GET /v1/stocks/NASDAQ:AAPL/price`, `Authorization: Bearer <token>`; fără body. ID acceptat: NYSE sau NASDAQ, separator două puncte, simbol de 1–16 caractere majuscule/cifre/punct/cratimă. Verificarea criptografică a tokenului precede accesul. Nu există ownerId în cheie sau parametri. Exemplu fictiv la 15:00 UTC:

```json
{"stockId":"NASDAQ:AAPL","price":"195.42","currency":"USD","providerTime":"2026-12-02T14:45:00Z","freshness":"delayed"}
```

Pentru preț prea vechi, exemplu 200:

```json
{"stockId":"NASDAQ:AAPL","price":null,"currency":"USD","providerTime":"2026-12-02T14:00:00Z","freshness":"unavailable"}
```

400 input invalid; 401 token invalid; 404 Stock necunoscut; 429 limită client (Retry-After); 503 dependență indisponibilă sau fallback plin. Forma exactă de eroare rămâne cea din OpenAPI Lab 5. UI nu arată zero sau succes fals și poate reîncerca după recuperare.

### Date și invariante

| Înregistrare | Utilizare |
|---|---|
| Stock(stock_id, exchange, currency, active) | Identitatea instrumentului și metadate |
| LatestPrice(stock_id, price, provider_time) | Preț pozitiv acceptat, timp al furnizorului |
| DailyPrice(stock_id, session_date, close, provider_time) | Ultima închidere confirmată în afara sesiunii |
| SyncRecord(sync_id, checkpoint, accepted_at, status) | Progres durabil al sincronizării, fără avans la lot respins |

Collector validează datele și scrie atomic lotul acceptat cu progresul; cotația mai veche nu suprascrie una nouă. Cache-ul nu schimbă aceste înregistrări. Replicile cu lag >5 s sau necunoscut sunt scoase din rutare; pragul este propus, nu măsurat. Citirea include o stare coerentă a catalogului și prețului. Dacă nu există replică eligibilă, se răspunde 503, nu se mută automat toate citirile pe lider.

### Contract cache (Lab 4, aliniat cu Lab 5)

| Decizie | Specificație |
|---|---|
| Cheie | stock:price:v1:NASDAQ:AAPL:USD; versiune, bursă, simbol, monedă |
| Valoare | stock_id, price zecimal, currency, provider_time, cached_at; opțional session_date pentru închidere |
| Sursă | LatestPrice, Stock, DailyPrice din Market Data Store |
| L1 | maximum 2 s, nu depășește expirarea L2 sau limita sursei |
| L2 | Redis, TTL simplu maximum 10 s |
| Fresh/stale/expiry | fresh înainte de expirare și dacă politica sursei permite; stale cache permis 0 s; după expirare miss |
| Persistență | Redis fără RDB/AOF, L1 volatil |
| Erori | L1/Redis lipsă: fallback; sursă indisponibilă fără copie acceptabilă: 503 |

Exemplu intern: `{"stock_id":"NASDAQ:AAPL","price":"195.42","currency":"USD","provider_time":"2026-12-02T14:45:00Z","cached_at":"2026-12-02T15:00:00Z"}`. Nu se stochează freshness ca adevăr; se recalculează la răspuns. Față de exemplul Lab 4, prețul poate fi păstrat ca șir zecimal pentru a evita conversia binară și a respecta API Lab 5.

### Algoritm și limite

1. Validează identitatea, stockId și limitele clientului; determină cheia normalizată.
2. Consultă L1; dacă intrarea este expirată, incompatibilă cu sesiunea sau neacceptabilă, trateaz-o ca miss.
3. Consultă Redis cu termen scurt; citește valoarea și timpul rămas atomic (de exemplu script Redis) pentru a nu combina o valoare veche cu TTL-ul uneia noi. La hit valid, copiază în L1 cu TTL minim dintre 2 s, TTL rămas și termenul sursei.
4. La miss sau eroare Redis, grupează cererile simultane per cheie în instanță; obține un loc în bugetul fallback; citește o replică eligibilă.
5. Validează răspunsul; dacă prețul lipsește/este prea vechi, returnează 200 unavailable, fără memorare drept preț valid. La eroare sursă, returnează 503.
6. Pentru date acceptabile, completează Redis cu EX de maximum 10 s și L1 de maximum 2 s. Limitează TTL la termenul sursei și la următoarea schimbare de stare a sesiunii; dacă nu rămâne cel puțin o secundă, nu folosi SET EX. Eroarea de cache nu anulează rezultatul valid.
7. Revalidează timpul sursei chiar înainte de răspuns. În timpul sesiunii: ≤15 min delayed; >15–30 min extraDelayed; >30 min unavailable. În afara ei: ultima închidere confirmată, closed. Folosește calendarul NYSE/NASDAQ și UTC pentru calcul. TTL nu dovedește actualitatea sursei.

Pentru a evita extinderea accidentală a vieții la retry, păstrează cached_at original la copiere. O intrare din sesiunea precedentă nu se utilizează automat după deschidere. Cache fill concurent nu trebuie să suprascrie o valoare cu provider_time mai nou (comparare atomică pe cheie); cache-ul nu este o garanție de ultim commit, ci de actualitate limitată.

## 4. Flux normal, defecțiuni și recuperare

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#ffffff","actorBorder":"#000000","actorTextColor":"#000000","signalColor":"#000000","signalTextColor":"#000000","noteBkgColor":"#ffffff"}}}%%
sequenceDiagram
 actor U as User
 participant B as L7 Load Balancer
 participant A as Dashboard Application
 participant L as Local Cache L1
 participant R as Redis L2
 participant D as Market Data Store Read Replicas
 U->>B: GET price with Bearer
 B->>A: Route ready instance
 alt Identity and input valid
 A->>L: Read key
 alt L1 hit acceptable
 L-->>A: Value and expiry
 A->>A: Check source time
 else L1 miss
 A->>R: Read value and TTL
 alt Redis hit acceptable
 R-->>A: Value and remaining TTL
 A->>L: Fill bounded TTL
 else Redis miss or unavailable
 alt Fallback slot available
 A->>D: Read accepted price
 alt Valid source
 D-->>A: Price and provider time
 A->>R: Conditional SET with EX
 R-->>A: OK or error
 A->>L: Fill bounded TTL
 else Missing or too old
 D-->>A: No acceptable price
 Note over A: 200 unavailable
 else Storage failure
 D-->>A: Error or timeout
 Note over A: 503
 end
 else Fallback full
 Note over A: 503
 end
 end
 end
 A->>A: Final freshness check if price exists
 A-->>B: 200 price or unavailable, or 503
 else Invalid identity or input
 A-->>B: 401 or 400
 end
 B-->>U: Show result
```

Punctul de succes al citirii este livrarea unui răspuns corect conform politicii, nu completarea Redis. Un mesaj 503 nu este succes de disponibilitate.

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#ffffff","actorBorder":"#000000","actorTextColor":"#000000","signalColor":"#000000","signalTextColor":"#000000","noteBkgColor":"#ffffff"}}}%%
sequenceDiagram
 actor U as User
 participant A as Dashboard Application
 participant R as Redis L2
 participant D as Market Data Store Read Replicas
 Note over R: Restart, cache empty
 U->>A: GET price
 A->>R: GET key
 R-->>A: Miss
 alt Fallback capacity available
 A->>D: Read accepted data
 alt Source healthy and data acceptable
 D-->>A: Accepted quote
 A->>R: Rebuild key with bounded EX
 R-->>A: OK
 A-->>U: 200 price and source time
 else Source unavailable
 D-->>A: Timeout
 A-->>U: 503
 end
 else Capacity full
 A-->>U: 503 retry later
 end
 Note over A,R: Resume bounded warmup after recovery
```

Dacă furnizorul este indisponibil, Collector păstrează datele acceptate și checkpoint-ul; reîncearcă după backoff și respectă rate limit. După 30 min în sesiune, cotația nu mai poate fi prezentată drept preț curent chiar dacă Redis este repopulat. După recuperare, Collector persistă datele noi, replicile le aplică, iar cache-ul se reconstruiește la expirare.

### Protecția sursei și warmup

Se rezervă 720 RPS pentru Stock price. Cu două replici sănătoase după o pierdere, capacitatea este 800 RPS, rămânând 80 RPS echivalente; costul History/Overview nu este automat echivalent. Controlul propus folosește cote per replică aplicate independent de Redis (limitator în stratul de acces DB sau proxy), agregate la 720 RPS pentru fluxul analizat. Nu se acordă 720 fiecărei instanțe. Fallback-ul excedentar este respins 503, fără cozi nelimitate. Dacă sunt mai puțin de două replici eligibile, limita se reduce conform capacității efective. Limitele pentru trafic mixt trebuie stabilite prin benchmark.

Înainte de market open și după recuperare, încălzește cel mult 100 chei de preț populare, maximum 40 citiri/s, numai cu buget liber. Se păstrează limita de 20 chei History din Lab 4, dar implementarea acestei funcții este în afara RFC. O rundă de 100 chei necesită teoretic 2,5 s la 40/s; TTL 10 s impune execuție aproape de utilizare și revalidare la schimbarea sesiunii. Dacă warmup este incomplet, miss duce la fallback; când acesta este plin, 503. Nu se folosește Watchlist privată pentru selecția cheilor. Propunere: oprirea warmup dacă există cereri respinse sau depășiri ale P95.

## 5. Alternative și ADR-10-F

| Criteriu | A: Cache-aside L1 + Redis, TTL simplu | B: L1 + Redis actualizat de Collector după commit |
|---|---|---|
| Rezultatul | API umple cache la miss, verifică sursa la fiecare hit | Collector publică prețul acceptat după commit; API verifică hit și completează la miss |
| Corectitudine | TTL limitat, timp sursă, fill atomic condiționat | Publicare condiționată de provider_time; dacă publicarea eșuează, TTL scurt și fallback limitează vechimea |
| Capacitate | 720 RPS fără cache, deduplicare și limitare fallback | Aceeași capacitate fără cache; prepopulare reduce miss-uri după sincronizare |
| Recuperare | Redis gol se reconstruiește din DB | Redis gol se reconstruiește din DB sau publicarea următorului lot; fallback obligatoriu |
| Avantaj | Collector independent de cache | Actualizări vizibile mai rapid după commit |
| Cost | Miss-uri la expirare și posibilă întârziere de până la TTL plus lag | Cuplare Collector–Redis, ordine și retry de publicare suplimentare |

**Decizie propusă:** A, conform Lab 4. Motivul decisiv este că Redis este opțional și nu complică succesul sincronizării durabile. Dezavantaj: rafale la expirare și o întârziere suplimentară limitată; se atenuează prin deduplicare, limitare și TTL scurt. B rămâne viabilă dacă se demonstrează necesitatea unei propagări mai rapide, fără a condiționa commit-ul de Redis.

## 6. Pregătirea implementării și criterii de acceptare

1. Implementați contractul GET și validarea identității conform Lab 5; introduceți ceas injectabil și calendar bursier.
2. Implementați citirea replicilor eligibile și controlul global al capacității independent de Redis.
3. Adăugați L1, Redis, TTL limitat și completarea atomică; configurați Redis fără persistență.
4. Adăugați warmup, metrici și alerte; testați la cache gol înainte de optimizare.
5. Activați cache gradual cu posibilitatea dezactivării lui; la rollback se păstrează sursa persistentă și limitele fallback.

| Test de acceptare | Rezultat așteptat |
|---|---|
| L1 hit valid | Nicio cerere Redis sau DB; freshness recalculat |
| Redis hit valid | Nicio citire DB; L1 nu depășește TTL rămas |
| Miss dublu | Citire DB și completare cache, fără apel furnizor |
| Vechime 15, 30, 31 min în sesiune | delayed, extraDelayed, unavailable respectiv |
| Redis oprit sau gol | Fallback controlat; fără pierdere de date |
| Sursă oprită, cache expirat | 503; niciun preț fals |
| 720 RPS și o instanță pierdută | P95 ≤500 ms și capacitate rămasă 750 RPS, de demonstrat |
| O replică pierdută | 800 RPS capacitate teoretică; nu se folosește liderul public |
| Fill concurent cu preț vechi | Valoarea nouă nu este suprascrisă |
| Token invalid și warmup incomplet | 401 respectiv fallback sau 503 |

Monitorizare: latență P95/P99 și rata de erori, L1/L2 hit rate, fallback RPS și refuzuri, lag, vechime provider_time, rata de refresh nereușit. Etichetele metricilor nu includ tokenuri sau owner_id.

## 7. Riscuri și întrebări deschise

| Risc | Efect | Responsabil | Acțiune și termen |
|---|---|---|---|
| Stampede la expirare | DB supraîncărcat | Backend | Single-flight și test cache rece înainte de release |
| Ceas nesincronizat | Clasificare eronată freshness | Platformă | Sincronizare ceas, teste la limite înainte de release |
| Replică întârziată | Cotație prea veche | DBA | Excludere automată și test lag înainte de release |
| Redis blochează cererea | P95 depășit | Backend | Timeout scurt și circuit breaker, test înainte de release |
| Warmup concurează cu citiri | Refuzuri utilizatori | Platformă | Prioritate trafic și oprire automată înainte de activare |

| Întrebare | Responsabil | Acțiune | Răspuns necesar |
|---|---|---|---|
| Care este timeout-ul optim Redis? | Backend | Măsurători P95/P99; propunere inițială 20 ms | Înainte de configurarea producției |
| Cum sunt distribuite cotele pe replici? | DBA + platformă | Test limitator și failover fără Redis | Înainte de acceptarea RFC |
| Ce buget are traficul mixt? | Backend | Benchmark History, Filter, Overview și autentificare | Înainte de release |
| Este pragul lag 5 s adecvat? | DBA | Măsurare replicare sub scrieri | Înainte de acceptarea capacității |

## 8. Revizuire

RFC propus: inginerii verifică invariantele, contractul Lab 5, limitele și scenariile. După comentarii se actualizează documentul și se acceptă sau revizuiește ADR. Nu au fost executate teste de performanță sau implementare în acest laborator.

Surse: [Lecture 10](https://github.com/iuliik027/system-design-labs/blob/main/lectures/lecture-10-engineering-design-documents-rfcs-and-adrs.md), [Lab 4](../lab-4/), [Lab 5](../lab-5/SOLUTION.md), [OpenAPI](../lab-5/openapi.json).
