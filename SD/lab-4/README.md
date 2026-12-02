
# Lucrare de laborator nr. 4

## Scalarea căilor de citire ale Dashboard-ului

**Produs:** Personal Investment Dashboard

## Scopul lucrării

Scopul lucrării constă în dezvoltarea arhitecturii produsului Personal Investment Dashboard prin scalarea orizontală a aplicației, distribuirea cererilor, replicarea datelor și utilizarea mecanismelor de cache.

Lucrarea continuă rezultatele laboratoarelor nr. 2 și nr. 3 și utilizează metodologia prezentată în prelegerea nr. 5.

Obiectivele principale sunt:

- Calcularea numărului necesar de instanțe Dashboard.
- Distribuirea cererilor între instanțele disponibile.
- Scalarea depozitului Market Data Store.
- Protejarea datelor în cazul pierderii unei instanțe.
- Implementarea conceptuală a două niveluri de cache.
- Utilizarea comenzilor Redis.
- Tratarea situațiilor de indisponibilitate.

---

## Date inițiale

| Parametru | Valoare |
|---|---:|
| Utilizatori simultani | 3000 |
| Trafic Stock price | 600 RPS |
| Rezervă de capacitate | 20% |
| Capacitatea unei instanțe Dashboard | 250 RPS |
| Capacitatea unei replici de citire | 400 RPS |
| Latența generală P95 | Maximum 2 secunde |
| Latența Stock price P95 | Maximum 500 ms |
| Întârzierea furnizorului | Aproximativ 15 minute |
| Vechimea maximă acceptată în timpul sesiunii | 30 minute |
| Disponibilitate în timpul sesiunii | 99,99% |
| Disponibilitate în afara sesiunii | 99,9% |
| Instrumente financiare estimate | 4000 |
| Retenția istoricului | Un an |

Cerințele de calitate din laboratorul nr. 2 sunt păstrate.

Limitele sistemului și responsabilitățile principale din laboratorul nr. 3 nu sunt modificate.

Rezerva de 20% este utilizată în acest laborator pentru dimensionarea fluxului Stock price.

Aceasta nu înlocuiește obiectivele generale de trafic calculate în laboratorul nr. 2.

Nu se presupune existența unei anumite rate de succes a cache-ului.

Aplicația și replicile de citire sunt dimensionate pentru a putea procesa traficul analizat inclusiv atunci când memoria cache este goală.

---

## 1. Scalarea serviciului și distribuirea cererilor

### 1.1. Calcularea traficului necesar

Traficul inițial pentru 3000 de utilizatori este:

    R = 600 RPS

Rezerva de capacitate este:

    B = 20%

Formula:

    R_total = R × (1 + B)

Calcul:

    R_total = 600 × 1,20

    R_total = 720 RPS

Prin urmare, sistemul trebuie să poată procesa minimum 720 de cereri Stock price pe secundă.

### 1.2. Numărul necesar de instanțe

O instanță Dashboard poate procesa în siguranță:

    C = 250 RPS

Formula pentru funcționarea normală:

    N = ceil(R_total / C)

Calcul:

    N = ceil(720 / 250)

    N = ceil(2,88)

    N = 3 instanțe

Trei instanțe sunt suficiente în condiții normale.

Capacitatea totală:

    C_total = 3 × 250

    C_total = 750 RPS

În cazul în care una dintre cele trei instanțe se oprește:

    C_failure = 2 × 250

    C_failure = 500 RPS

Deoarece:

    500 RPS < 720 RPS

Trei instanțe nu sunt suficiente pentru tolerarea unei defecțiuni.

### 1.3. Tolerarea pierderii unei instanțe

Formula:

    N_failure = ceil(R_total / C) + 1

Calcul:

    N_failure = ceil(720 / 250) + 1

    N_failure = 3 + 1

    N_failure = 4 instanțe

Capacitatea în condiții normale:

    C_normal = 4 × 250

    C_normal = 1000 RPS

Capacitatea după pierderea unei instanțe:

    C_failure = 3 × 250

    C_failure = 750 RPS

Deoarece:

    750 RPS >= 720 RPS

Cerința este respectată conform ipotezelor laboratorului.

### 1.4. Tabelul rezultatelor

| Instanțe inițiale | Capacitate normală | Capacitate după o defecțiune | Respectă cerința |
|---|---:|---:|---|
| 1 | 250 RPS | 0 RPS | Nu |
| 2 | 500 RPS | 250 RPS | Nu |
| 3 | 750 RPS | 500 RPS | Nu |
| 4 | 1000 RPS | 750 RPS | Da |
| 5 | 1250 RPS | 1000 RPS | Da |

Numărul minim necesar este de patru instanțe Dashboard pregătite să primească cereri.

După pierderea unei instanțe rămâne o rezervă de:

    R_rezerva = 750 - 720

    R_rezerva = 30 RPS

Aceste calcule se referă exclusiv la operația Stock price.

Capacitatea necesară pentru toate operațiile combinate trebuie verificată prin teste suplimentare.

### 1.5. Alegerea Load Balancer-ului

Pentru distribuirea cererilor este ales un Load Balancer de nivel L7, împreună cu metoda Round Robin.

| Caracteristică | Decizie |
|---|---|
| Nivel | L7 – nivelul aplicației |
| Protocol | HTTP/HTTPS |
| Metodă | Round Robin |
| Instanțe inițiale | 4 |
| Condiție de rutare | Instanța trebuie să fie pregătită |
| Persistența sesiunii pe o instanță | Nu este necesară |

Load Balancer-ul de nivel L7 poate analiza cererile HTTP și poate distribui fiecare cerere către o instanță Dashboard disponibilă.

Metoda Round Robin distribuie cererile succesiv între instanțe.

Exemplu:

| Cerere | Destinație |
|---|---|
| Cererea 1 | Dashboard Instance 1 |
| Cererea 2 | Dashboard Instance 2 |
| Cererea 3 | Dashboard Instance 3 |
| Cererea 4 | Dashboard Instance 4 |
| Cererea 5 | Dashboard Instance 1 |

În cazul pierderii instanței nr. 2, aceasta este eliminată din lista instanțelor pregătite.

Cererile noi sunt distribuite între instanțele 1, 3 și 4.

### 1.6. Justificarea metodei Round Robin

Metoda este potrivită deoarece:

- Instanțele au aceeași configurație.
- Cererile Stock price au un cost aproximativ similar.
- Datele necesare sunt disponibile în depozite comune.
- Utilizatorul nu depinde de o anumită instanță.
- Distribuirea este simplă și predictibilă.

La 720 RPS și patru instanțe:

    R_instance = 720 / 4

    R_instance = 180 RPS

După pierderea unei instanțe:

    R_instance = 720 / 3

    R_instance = 240 RPS

Valoarea de 240 RPS este mai mică decât capacitatea maximă sigură de 250 RPS.

### 1.7. Limitările metodei

Round Robin distribuie un număr aproximativ egal de cereri, dar nu garantează distribuirea egală a volumului de lucru.

Unele operații, precum History sau Filter, pot necesita mai multe resurse decât Stock price.

De asemenea:

- Instanțele cu cache rece pot răspunde mai lent.
- Cererile pot avea durate diferite.
- Un depozit comun de date poate deveni un blocaj.
- Load Balancer-ul necesită propriul mecanism de disponibilitate.
- Procesarea HTTPS la nivel L7 poate introduce un cost suplimentar.

Într-un sistem real trebuie măsurate utilizarea procesorului, memoria, latența și numărul cererilor active pentru fiecare instanță.

### 1.8. Verificarea disponibilității instanțelor

Sunt utilizate două tipuri de verificări:

| Verificare | Responsabilitate |
|---|---|
| Readiness | Stabilește dacă instanța poate primi cereri noi |
| Liveness | Identifică situațiile în care procesul trebuie repornit |

O instanță care nu este pregătită nu primește cereri noi.

Indisponibilitatea Redis nu determină automat oprirea tuturor instanțelor, deoarece citirile pot utiliza sursa persistentă.

În cazul unei opriri planificate, instanța este eliminată din rutare înainte de oprire.

Cererile deja începute pot fi finalizate într-un interval limitat.

În cazul unei defecțiuni neașteptate, cererile aflate în procesare pot eșua.

O citire poate fi repetată către o altă instanță dacă timpul rămas permite acest lucru.

O modificare Watchlist cu rezultat necunoscut nu este declarată automat reușită.

### 1.9. Scalarea automată

Se păstrează configurația de resurse din exemplul HPA prezentat în prelegerea nr. 5.

| Parametru | Valoare |
|---|---|
| CPU request | 500m |
| CPU limit | 1 CPU |
| Memory request | 512Mi |
| Memory limit | 1Gi |
| Număr minim de replici | 4 |
| Număr maxim inițial de replici | 10 |
| Utilizare medie CPU țintă | 60% |

Exemplu de configurare:

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: dashboard-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: dashboard
  minReplicas: 4
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 60
```

Dacă patru instanțe utilizează în medie 75% din resursele CPU solicitate:

    N = ceil(4 × 75 / 60)

    N = ceil(5)

    N = 5 instanțe

Autoscaler-ul poate solicita cinci instanțe.

Totuși, o instanță nouă crește capacitatea numai după ce devine pregătită.

Pragul maxim de zece instanțe este o ipoteză inițială pentru scenariul analizat, nu o dimensionare pentru 30.000 de utilizatori.

Exemplul HPA reprezintă o configurație propusă, nu una instalată și testată.

### 1.10. Datele care trebuie să supraviețuiască pierderii unei instanțe

| Tip de date | Loc de păstrare | Comportament după pierderea instanței |
|---|---|---|
| Conturile utilizatorilor | User Data Store | Rămân disponibile |
| Sesiunile utilizatorilor | User Data Store | Pot fi verificate de altă instanță |
| Listele Watchlist | User Data Store | Modificările confirmate sunt păstrate |
| Prețurile acceptate | Market Data Store | Rămân disponibile |
| Istoricul prețurilor | Market Data Store | Rămâne disponibil |
| Progresul sincronizării | Market Data Store | Poate fi consultat ulterior |
| Cache-ul local L1 | Memoria instanței | Poate fi pierdut |
| Cache-ul comun L2 | Redis | Poate fi reconstruit |
| Datele temporare ale unei cereri | Memoria instanței | Pot fi pierdute |
| Rezultatele intermediare | Memoria instanței | Pot fi recalculate |

Instanțele Dashboard sunt proiectate conform principiului stateless.

Starea necesară cererilor ulterioare nu este păstrată exclusiv în memoria unei instanțe.

Pierderea unei instanțe nu trebuie să determine pierderea modificărilor Watchlist deja confirmate.

---

## 2. Scalarea Market Data Store

### 2.1. Date inițiale

Market Data Store conține inițial un singur nod.

Capacitatea maximă sigură de citire:

    C_database = 400 RPS

Traficul necesar:

    R_total = 720 RPS

Un singur nod nu poate procesa întregul trafic estimat.

Soluția propusă constă în utilizarea replicării datelor.

### 2.2. Separarea scrierilor și citirilor

Sunt utilizate următoarele roluri:

- Write Leader – nodul principal responsabil pentru scrieri.
- Read Replica – nod care păstrează o copie a datelor și deservește citiri publice.

Market Data Collector transmite datele acceptate către Write Leader.

Write Leader transmite modificările către replicile de citire.

Instanțele Dashboard utilizează replicile pentru citirile publice obișnuite.

Nodul principal este rezervat scrierilor și operațiilor care necesită ultima valoare confirmată.

Capacitatea sa nu este inclusă în calculul citirilor publice.

### 2.3. Calcularea numărului de replici

Formula:

    N_read = ceil(R_total / C_database)

Calcul:

    N_read = ceil(720 / 400)

    N_read = ceil(1,8)

    N_read = 2 replici

Capacitatea totală:

    C_read = 2 × 400

    C_read = 800 RPS

Două replici sunt suficiente în condiții normale.

În cazul pierderii unei replici:

    C_failure = 1 × 400

    C_failure = 400 RPS

Deoarece 400 RPS este mai mic decât 720 RPS, se propune adăugarea unei replici suplimentare.

    N_failure = ceil(720 / 400) + 1

    N_failure = 3 replici

Capacitatea normală:

    C_normal = 3 × 400

    C_normal = 1200 RPS

Capacitatea după pierderea unei replici:

    C_failure = 2 × 400

    C_failure = 800 RPS

### 2.4. Configurația finală a datelor

| Nod | Responsabilitate | Capacitate publică de citire |
|---|---|---:|
| Write Leader | Scrieri și citiri sensibile la actualitate | Nu se contabilizează |
| Read Replica 1 | Citiri publice | 400 RPS |
| Read Replica 2 | Citiri publice | 400 RPS |
| Read Replica 3 | Citiri publice | 400 RPS |
| **Total** | **Citiri publice** | **1200 RPS** |

Două replici reprezintă minimul necesar pentru funcționarea normală.

A treia replică este o decizie suplimentară pentru păstrarea capacității după pierderea unui nod de citire.

Această configurație nu presupune o rată de succes a cache-ului.

### 2.5. Replicarea datelor

Se propune replicarea asincronă a datelor de piață.

Fluxul este următorul:

1. Market Data Collector primește informațiile furnizorului.
2. Datele primite sunt validate.
3. Write Leader salvează datele acceptate.
4. Modificările confirmate sunt transmise replicilor.
5. Replicile aplică modificările.
6. Datele actualizate devin disponibile pentru citire.

Replicarea asincronă poate introduce întârzieri.

Pentru acest laborator este stabilită o limită operațională estimativă de cinci secunde pentru întârzierea replicării.

O replică ce depășește această limită este eliminată temporar din rutarea citirilor publice.

Această limită trebuie verificată prin măsurători reale.

Actualitatea cotației este verificată separat de întârzierea replicării.

Un nod sincronizat poate conține totuși un preț vechi dacă furnizorul nu a transmis date noi.

### 2.6. Tratarea pierderii Write Leader

Dacă nodul principal devine indisponibil:

- Scrierile noi nu sunt declarate reușite.
- Progresul sincronizării nu este avansat artificial.
- Replicile pot continua citirile dacă datele respectă politica de actualitate.
- Datele acceptate anterior nu sunt înlocuite cu valori invalide.
- Utilizatorul este informat dacă datele devin indisponibile.

Promovarea unei replici la rolul de Write Leader necesită un mecanism separat de failover.

Acesta trebuie să împiedice existența simultană a doi lideri activi și să verifice progresul replicării.

Replicarea asincronă poate pierde ultimele modificări confirmate în cazul defectării liderului.

Prin urmare, această configurație nu demonstrează singură atingerea obiectivului de disponibilitate de 99,99%.

Copiile de siguranță și verificarea restaurării rămân necesare.

### 2.7. Diagrama Container actualizată

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#000000", "primaryBorderColor": "#000000", "lineColor": "#000000", "clusterBkg": "#ffffff", "clusterBorder": "#000000", "edgeLabelBackground": "#ffffff"}}}%%
flowchart TB

    U["User / Browser"]
    P["Market Data Provider"]

    subgraph SYSTEM["Personal Investment Dashboard"]

        LB["L7 Load Balancer<br/>Round Robin"]

        subgraph APP["Dashboard Application - 4 instances"]
            A1["Instance 1<br/>Local Cache L1"]
            A2["Instance 2<br/>Local Cache L1"]
            A3["Instance 3<br/>Local Cache L1"]
            A4["Instance 4<br/>Local Cache L1"]
        end

        R[("Redis Cache L2")]

        C["Market Data Collector"]

        UD[("User Data Store")]

        subgraph DB["Market Data Store"]

            L[("Write Leader")]

            D1[("Read Replica 1")]

            D2[("Read Replica 2")]

            D3[("Read Replica 3")]

            L -->|"Replicate accepted data"| D1

            L -->|"Replicate accepted data"| D2

            L -->|"Replicate accepted data"| D3

        end

        LB -->|"Route ready requests"| A1

        LB -->|"Route ready requests"| A2

        LB -->|"Route ready requests"| A3

        LB -->|"Route ready requests"| A4

        A1 -->|"Public cache"| R
        A2 -->|"Public cache"| R
        A3 -->|"Public cache"| R
        A4 -->|"Public cache"| R

        APP -->|"Eligible public reads"| D1
        APP -->|"Eligible public reads"| D2
        APP -->|"Eligible public reads"| D3

        APP -->|"Latest accepted data when required"| L

        APP -->|"Identity and private Watchlist"| UD

        C -->|"Persist validated data"| L

    end

    U -->|"HTTPS requests"| LB

    LB -->|"HTTP results"| U

    C -->|"Request market data"| P

    P -->|"Data or provider errors"| C

    classDef bw fill:#ffffff,stroke:#000000,color:#000000,stroke-width:2px;

    class U,P,LB,A1,A2,A3,A4,R,C,UD,L,D1,D2,D3 bw;

    style SYSTEM fill:#ffffff,stroke:#000000,color:#000000;

    style APP fill:#ffffff,stroke:#000000,color:#000000;

    style DB fill:#ffffff,stroke:#000000,color:#000000;

    linkStyle default stroke:#000000,color:#000000;
```

**Figura 1.** Diagrama Container actualizată.

### 2.8. Compararea arhitecturii cu laboratorul nr. 3

| Element | Laboratorul nr. 3 | Laboratorul nr. 4 |
|---|---|---|
| Dashboard Application | O instanță | Patru instanțe |
| Distribuirea cererilor | Directă | L7 Load Balancer |
| Market Data Store | Un nod | Un lider și trei replici |
| Cache local | Nedefinit | L1 în fiecare instanță |
| Cache distribuit | Nedefinit | Redis L2 |
| Market Data Collector | O aplicație | Păstrat |
| User Data Store | Un depozit comun | Păstrat |
| Actor uman | User | Neschimbat |
| Sistem extern | Market Data Provider | Neschimbat |

Noile elemente sunt introduse în interiorul limitelor existente ale sistemului.

Cele patru instanțe reprezintă aceeași aplicație, nu patru produse diferite.

---

## 3. Implementarea mecanismelor de cache

### 3.1. Conceptul de cache

Cache-ul reprezintă un mecanism de păstrare temporară a datelor utilizate frecvent.

Scopul său este reducerea operațiilor repetitive și a latenței.

Sunt utilizate două niveluri:

| Nivel | Denumire | Responsabilitate |
|---|---|---|
| L1 | Local Memory Cache | Acces rapid în memoria instanței |
| L2 | Redis Cache | Reutilizarea datelor între instanțe |
| Sursă persistentă | Market Data Store | Păstrarea datelor acceptate |

Pentru ambele cazuri este utilizată strategia Cache Aside cu TTL simplu.

Aplicația verifică mai întâi L1.

Dacă rezultatul lipsește, verifică Redis.

Dacă rezultatul lipsește și din Redis, aplicația citește sursa persistentă.

Datele valide sunt introduse în cache și prezentate utilizatorului.

Nu este utilizată strategia stale-while-revalidate.

Datele care au depășit TTL-ul cache-ului nu sunt returnate din acel cache.

Totuși, un preț întârziat de furnizor poate fi afișat dacă respectă limita de actualitate stabilită în laboratorul nr. 2.

### 3.2. Reguli generale de securitate

Cache-urile comune conțin numai informații publice despre piață.

Nu sunt stocate în aceste cache-uri:

- Parole.
- Tokenuri de autentificare.
- Sesiuni private.
- Liste Watchlist.
- Identificatori ai proprietarilor listelor.
- Informații personale.
- Rezultate personalizate pentru un anumit utilizator.

Autentificarea utilizatorului este verificată înaintea accesării unei operații protejate.

Datele publice din cache pot fi reutilizate între utilizatorii autentificați.

Componența unei liste Watchlist nu este stocată în cache-ul comun.

Prețurile publice ale instrumentelor din Watchlist pot utiliza cache-ul Stock price.

---

## 3.A. Primul caz de utilizare – Stock price

### 3.A.1. Problema identificată

Conform laboratorului nr. 2, consultarea prețurilor generează aproximativ 75,76% din traficul constant.

Pentru 3000 de utilizatori:

    R_stock = 600 RPS

Mai mulți utilizatori pot solicita prețul aceluiași instrument financiar.

Fără cache, fiecare solicitare necesită o citire din Market Data Store.

Cache-ul permite reutilizarea prețului deja acceptat.

### 3.A.2. Contractul cache-ului

| Decizie | Specificație |
|---|---|
| Operație | Stock price |
| Cheie | stock:price:v1:NASDAQ:AAPL:USD |
| Valoare | Identificator, simbol, bursă, monedă, preț, provider_time, cached_at, source_status |
| Sursă | Ultimul preț acceptat din Market Data Store |
| L1 lifetime | Maximum 2 secunde |
| Freshness | TTL simplu |
| TTL Redis | Maximum 10 secunde |
| Interval fresh | 0–10 secunde de la introducerea în Redis, numai dacă sursa respectă politica de actualitate |
| Interval stale permis de cache | 0 secunde |
| Expiry | După 10 secunde sau mai devreme dacă datele devin neacceptabile |
| Date private | Nu sunt incluse |
| Rezultat la eșec | Preț indisponibil dacă nu există o copie utilizabilă și sursa nu răspunde |

Cheia include versiunea contractului, bursa, simbolul și moneda.

Aceasta diferențiază instrumentele care pot avea simboluri asemănătoare.

Exemplu de cheie:

    stock:price:v1:NASDAQ:AAPL:USD

### 3.A.3. Exemplu de valoare JSON

```json
{
  "stock_id": "NASDAQ:AAPL",
  "symbol": "AAPL",
  "exchange": "NASDAQ",
  "currency": "USD",
  "price": 195.42,
  "provider_time": "2026-12-02T14:45:00Z",
  "cached_at": "2026-12-02T15:00:00Z",
  "source_status": "delayed"
}
```

Prețul utilizat reprezintă o valoare fictivă pentru demonstrarea structurii datelor.

Câmpul provider_time reprezintă momentul cotației furnizorului.

Câmpul cached_at reprezintă momentul introducerii rezultatului în cache.

Aceste două momente sunt diferite.

### 3.A.4. Verificarea actualității

Pentru fiecare rezultat se calculează:

    Vechime = momentul curent - provider_time

În timpul sesiunii bursiere:

| Vechimea prețului | Rezultat |
|---|---|
| Maximum 15 minute | Preț cu momentul cotației |
| Peste 15 și maximum 30 minute | Preț cu avertizare de întârziere suplimentară |
| Peste 30 minute | Preț indisponibil |
| Preț lipsă | Indisponibil, nu zero |

În afara sesiunii poate fi afișată ultima închidere confirmată, cu data și starea pieței.

Această regulă este verificată din nou la fiecare cache hit.

TTL-ul efectiv este limitat astfel încât intrarea să nu depășească termenul acceptat al sursei.

La copierea unei valori din Redis în L1 se utilizează:

    TTL_L1 = min(2 secunde, TTL ramas Redis, durata acceptata a sursei)

Dacă valoarea nu mai este acceptabilă, aceasta este tratată ca un cache miss.

Eticheta de întârziere este calculată folosind provider_time, nu doar source_status.

### 3.A.5. Diagrama de secvență Stock price

```mermaid
%%{init: {"theme": "base", "themeVariables": {"actorBkg": "#ffffff", "actorBorder": "#000000", "actorTextColor": "#000000", "actorLineColor": "#000000", "signalColor": "#000000", "signalTextColor": "#000000", "labelBoxBkgColor": "#ffffff", "labelBoxBorderColor": "#000000", "labelTextColor": "#000000", "noteBkgColor": "#ffffff", "noteBorderColor": "#000000", "noteTextColor": "#000000"}}}%%
sequenceDiagram

    actor U as User
    participant B as L7 Load Balancer
    participant A as Dashboard Application
    participant L as Local Cache L1
    participant R as Redis Cache L2
    participant D as Market Data Store Read Replica

    U->>B: Request Stock price
    B->>A: Route to ready instance

    Note over A: Verify identity and input

    alt Identity and input valid

        A->>L: GET public price key

        alt L1 hit and data acceptable

            L-->>A: Cached price and provider time

            A->>A: Verify source freshness

            A-->>B: Price with freshness label

        else L1 miss or invalid entry

            L-->>A: Cache miss

            A->>R: GET price key and remaining TTL

            alt Redis hit and data acceptable

                R-->>A: Price and provider time

                A->>A: Verify source freshness

                A->>L: Fill L1 with bounded TTL

                A-->>B: Price with freshness label

            else Redis miss or unavailable

                Note over A,R: Use bounded durable fallback

                alt Fallback capacity available

                    A->>D: Read accepted price

                    alt Source returns acceptable data

                        D-->>A: Price and provider time

                        A->>A: Validate result and source time

                        A->>R: SET value with bounded EX

                        R-->>A: OK or cache error

                        A->>L: Fill L1 with bounded TTL

                        A-->>B: Return accepted price

                    else Price missing or too old

                        D-->>A: Missing or stale source result

                        A-->>B: Price unavailable

                    else Durable source failure

                        D-->>A: Storage error or timeout

                        A-->>B: Temporarily unavailable

                    end

                else Fallback capacity full

                    A-->>B: Temporarily unavailable

                end

            end

        end

    else Identity or input invalid

        A-->>B: Reject request

    end

    B-->>U: Display result or error

    Note over U,D: No direct provider request
```

**Figura 2.** Diagrama de secvență pentru citirea prețului.

### 3.A.6. Situații alternative

| Situație | Comportament |
|---|---|
| L1 hit valid | Este utilizată valoarea locală |
| L1 miss | Este verificat Redis |
| Redis hit valid | Se actualizează L1 |
| Redis miss | Se citește sursa persistentă |
| Redis indisponibil | Se utilizează fallback-ul limitat |
| Preț lipsă | Se afișează indisponibilitatea |
| Preț prea vechi | Se afișează indisponibilitatea |
| Sursă persistentă indisponibilă | Se afișează o eroare temporară |
| Capacitate fallback ocupată | Cererea este respinsă controlat |

O eroare la scrierea în Redis nu împiedică afișarea unui rezultat valid deja obținut din Market Data Store.

---

## 3.B. Al doilea caz de utilizare – History

### 3.B.1. Problema identificată

Utilizatorii pot solicita în mod repetat istoricul aceluiași instrument financiar.

Pentru 3000 de utilizatori:

    R_history = 3000 × 0,20 / 300

    R_history = 2 RPS

Deși volumul este mai mic decât în cazul Stock price, o cerere History poate returna mai multe puncte de date.

Cache-ul reduce citirile repetate și procesarea listelor de prețuri istorice.

În prima versiune sunt memorate în cache numai intervalele standardizate cu sesiuni bursiere încheiate.

Prețurile intraday ale sesiunii curente nu sunt incluse în acest caz de utilizare.

### 3.B.2. Contractul cache-ului

| Decizie | Specificație |
|---|---|
| Operație | History |
| Cheie | stock:history:v1:NASDAQ:AAPL:USD:1d:2026-11-30:2026-12-01:close:raw:asc |
| Valoare | Instrument, interval, date de început și sfârșit, puncte istorice, ultima sesiune confirmată, source_synced_at, cached_at |
| Sursă | Istoricul zilnic acceptat din Market Data Store |
| L1 lifetime | Maximum 10 secunde |
| Freshness | TTL simplu |
| TTL Redis | Maximum 300 secunde |
| Interval fresh | 0–300 secunde, dacă intervalul și datele sursei sunt valide |
| Interval stale permis de cache | 0 secunde |
| Expiry | După 300 secunde sau la expirarea limitei de retenție |
| Date private | Nu sunt incluse |
| Rezultat la eșec | Istoric temporar indisponibil dacă nu există date utilizabile |

Cheia conține toate caracteristicile solicitării:

- Versiunea contractului.
- Bursa.
- Simbolul.
- Moneda.
- Intervalul punctelor.
- Data de început.
- Data de sfârșit.
- Tipul valorilor.
- Modul de ajustare.
- Ordinea rezultatelor.

Datele de început și sfârșit sunt inclusive.

Valorile raw reprezintă prețurile de închidere neajustate.

Ordinea asc reprezintă ordinea cronologică ascendentă.

Parametrii sunt normalizați înainte de generarea cheii.

Astfel, cererile echivalente utilizează aceeași cheie.

### 3.B.3. Exemplu de date JSON

```json
{
  "stock_id": "NASDAQ:AAPL",
  "currency": "USD",
  "interval": "1d",
  "from": "2026-11-30",
  "to": "2026-12-01",
  "price_type": "close",
  "adjustment": "raw",
  "order": "asc",
  "points": [
    {
      "date": "2026-11-30",
      "close": 194.18
    },
    {
      "date": "2026-12-01",
      "close": 195.42
    }
  ],
  "latest_confirmed_session": "2026-12-01",
  "source_synced_at": "2026-12-01T22:00:00Z",
  "cached_at": "2026-12-02T15:00:00Z",
  "complete": true
}
```

Valorile sunt fictive și sunt utilizate exclusiv pentru demonstrație.

### 3.B.4. Verificarea actualității istoricului

Regula de maximum 30 de minute este aplicată prețurilor curente în timpul sesiunii bursiere.

Aceasta nu se aplică punctelor istorice, deoarece ele reprezintă intenționat sesiuni din trecut.

Pentru History se verifică:

- Instrumentul este acceptat.
- Intervalul solicitat este valid.
- Intervalul se încadrează în retenția de un an.
- Punctele aparțin sesiunilor bursiere confirmate.
- Datele corespund tipului de preț solicitat.
- Rezultatul este complet pentru intervalul standard selectat.
- Intrarea cache nu a expirat.

Dacă sesiunea curentă nu este încheiată, aceasta nu este prezentată ca o valoare istorică finală.

Dacă lipsesc puncte obligatorii, rezultatul este declarat incomplet și nu este introdus în cache drept rezultat complet.

La introducerea unei valori din Redis în L1:

    TTL_L1 = min(10 secunde, TTL ramas Redis, durata de retentie ramasa)

Corectările datelor istorice pot deveni vizibile după expirarea cache-ului, presupunând că sursa persistentă a fost actualizată și replicarea funcționează.

### 3.B.5. Diagrama de secvență History

```mermaid
%%{init: {"theme": "base", "themeVariables": {"actorBkg": "#ffffff", "actorBorder": "#000000", "actorTextColor": "#000000", "actorLineColor": "#000000", "signalColor": "#000000", "signalTextColor": "#000000", "labelBoxBkgColor": "#ffffff", "labelBoxBorderColor": "#000000", "labelTextColor": "#000000", "noteBkgColor": "#ffffff", "noteBorderColor": "#000000", "noteTextColor": "#000000"}}}%%
sequenceDiagram

    actor U as User
    participant B as L7 Load Balancer
    participant A as Dashboard Application
    participant L as Local Cache L1
    participant R as Redis Cache L2
    participant D as Market Data Store Read Replica

    U->>B: Request Stock history

    B->>A: Route to ready instance

    Note over A: Verify identity and normalize interval

    alt Identity and interval valid

        A->>L: GET history key

        alt L1 hit and result acceptable

            L-->>A: Historical points

            A->>A: Verify retention and completeness

            A-->>B: Return history

        else L1 miss or expired entry

            L-->>A: Cache miss

            A->>R: GET history key and remaining TTL

            alt Redis hit and result acceptable

                R-->>A: Historical points

                A->>A: Verify retention and completeness

                A->>L: Fill L1 with bounded TTL

                A-->>B: Return history

            else Redis miss or unavailable

                alt Fallback capacity available

                    A->>D: Read accepted historical points

                    alt Complete source result

                        D-->>A: Historical data

                        A->>A: Verify requested interval

                        A->>R: SET history with EX 300 or less

                        R-->>A: OK or cache error

                        A->>L: Fill L1 with bounded TTL

                        A-->>B: Return complete history

                    else Source result incomplete or missing

                        D-->>A: Missing historical points

                        A-->>B: History incomplete or unavailable

                    else Storage failure

                        D-->>A: Error or timeout

                        A-->>B: History temporarily unavailable

                    end

                else Fallback capacity full

                    A-->>B: History temporarily unavailable

                end

            end

        end

    else Invalid identity or interval

        A-->>B: Reject request

    end

    B-->>U: Display history or error

    Note over U,D: No new provider request
```

**Figura 3.** Diagrama de secvență pentru citirea istoricului.

### 3.3. Compararea celor două cazuri

| Caracteristică | Stock price | History |
|---|---|---|
| L1 TTL maxim | 2 secunde | 10 secunde |
| Redis TTL maxim | 10 secunde | 300 secunde |
| Tipul informației | Ultimul preț acceptat | Prețuri istorice |
| Frecvența modificării | Ridicată | Redusă |
| Sursa persistentă | Market Data Store | Market Data Store |
| Date private | Nu | Nu |
| Strategie | Cache Aside | Cache Aside |
| Stale-while-revalidate | Nu | Nu |

Istoricul utilizează un TTL mai mare deoarece punctele sesiunilor încheiate se modifică mai rar.

---

## 4. Preîncălzirea cache-ului și tratarea indisponibilității

### 4.1. Conceptul de pre-warming

Pre-warming reprezintă introducerea anticipată în cache a unor rezultate care urmează să fie solicitate frecvent.

Acest mecanism este util înainte de deschiderea pieței și după repornirea Redis.

Nu se vor introduce automat în cache toate combinațiile posibile de filtre, simboluri și intervale istorice.

### 4.2. Cheile selectate

Pentru prima etapă se aleg:

| Tip de informație | Limită |
|---|---:|
| Prețurile instrumentelor populare | 100 chei |
| Istoricul ultimelor 30 de sesiuni pentru instrumentele selectate | 20 chei |
| Total maxim | 120 chei |

Instrumentele populare sunt selectate pe baza frecvenței agregate a solicitărilor publice din sesiunile precedente.

Nu sunt utilizate listele Watchlist private pentru generarea cheilor comune.

### 4.3. Exemple de chei

```text
stock:price:v1:NASDAQ:AAPL:USD
stock:price:v1:NASDAQ:MSFT:USD
stock:price:v1:NASDAQ:NVDA:USD
stock:price:v1:NYSE:KO:USD
stock:price:v1:NYSE:V:USD
```

Exemplu pentru History:

```text
stock:history:v1:NASDAQ:AAPL:USD:1d:2026-10-20:2026-12-01:close:raw:asc
```

Datele exacte sunt determinate conform calendarului bursier, astfel încât intervalul selectat să reprezinte sesiunile dorite.

### 4.4. Reguli de pre-warming

- Se procesează maximum 120 de chei pentru o rundă.
- Se utilizează maximum 40 de citiri Stock price pe secundă pentru preîncălzire.
- Se utilizează maximum 5 operații History simultane.
- Citirile utilizatorilor au prioritate.
- Preîncălzirea este oprită dacă depozitul de date este suprasolicitat.
- Redis nu este populat cu date invalide.
- Cheile expirate nu sunt considerate încălzite.
- Sincronizarea cu furnizorul nu este declanșată individual pentru fiecare cheie.

Pentru 100 de chei Stock price:

    T = 100 / 40

    T = 2,5 secunde

Aceasta reprezintă durata minimă teoretică a inițierii citirilor, fără a include latența și celelalte operații.

Deoarece TTL-ul prețurilor este de maximum zece secunde, preîncălzirea trebuie făcută aproape de momentul utilizării.

Cheile nu pot fi încălzite cu câteva minute înainte și considerate încă valabile la deschiderea pieței.

După deschidere, datele continuă să respecte politica de actualitate.

Preîncălzirea este reluată controlat după recuperarea Redis.

### 4.5. Capacitatea fallback

Fallback-ul reprezintă citirea din Market Data Store atunci când L1 și Redis nu furnizează un rezultat utilizabil.

Cu trei replici de citire:

    C_total = 3 × 400

    C_total = 1200 RPS

După pierderea unei replici:

    C_failure = 2 × 400

    C_failure = 800 RPS

Ținta Stock price:

    R_target = 720 RPS

Rezerva disponibilă în cazul pierderii unei replici:

    R_rezerva = 800 - 720

    R_rezerva = 80 RPS

Această rezervă nu reprezintă automat 80 de cereri History pe secundă.

Operațiile History, Overview, Filter și Search pot avea costuri diferite.

Pentru ele trebuie stabilite limite separate prin măsurători.

Se introduce un control comun al capacității de fallback, astfel încât toate instanțele să respecte bugetul disponibil al replicilor.

Nu se aplică independent limita de 720 RPS fiecărei instanțe.

Dacă există suficiente replici pregătite, cache-ul poate fi gol fără a reduce capacitatea calculată pentru fluxul Stock price.

### 4.6. Prevenirea solicitărilor duplicate

Atunci când mai multe cereri către aceeași cheie ajung simultan după expirarea acesteia, se poate produce un cache stampede.

Pentru reducerea acestui fenomen se utilizează:

- Gruparea solicitărilor simultane pentru aceeași cheie în cadrul unei instanțe.
- Limitarea cererilor către sursa persistentă.
- Distribuirea citirilor între replicile disponibile.
- Variații mici ale TTL-ului, fără depășirea limitelor contractului.
- Oprirea preîncălzirii în perioadele de suprasolicitare.

Dacă Redis este disponibil, poate fi utilizată și coordonarea temporară a reconstruirii aceleiași chei între instanțe.

Dacă Redis nu este disponibil, protecția sursei persistente rămâne activă independent de Redis.

### 4.7. Tratarea situațiilor de eroare

| Situație | Rezultat prezentat utilizatorului |
|---|---|
| Pre-warming complet | Rezultate rapide din cache |
| Pre-warming incomplet | Citire din sursa persistentă, dacă există capacitate |
| Redis gol | Cache-ul este reconstruit la cerere |
| Redis indisponibil | Utilizarea L1 sau a sursei persistente |
| L1 gol | Verificarea Redis |
| O instanță Dashboard se oprește | Cererile noi sunt distribuite către instanțele rămase |
| O replică se oprește | Citirile sunt distribuite către replicile disponibile |
| Fallback ocupat | Mesaj de indisponibilitate temporară |
| Preț prea vechi | Preț indisponibil |
| History incomplet | Mesaj privind datele istorice lipsă |
| Sursă persistentă indisponibilă | Se utilizează numai rezultate cache încă acceptabile |
| Furnizor indisponibil | Se păstrează datele acceptate anterior |

Un mesaj de indisponibilitate temporară nu este contabilizat ca o citire corectă.

Cererile care nu pot fi finalizate în limita generală de două secunde primesc un rezultat explicit de indisponibilitate.

---

## 5. Utilizarea Redis prin comenzi

### 5.1. Descrierea Redis

Redis este utilizat pentru păstrarea temporară a rezultatelor publice de piață.

În arhitectura propusă, Redis reprezintă nivelul L2.

Redis nu reprezintă sursa principală a datelor financiare și nu este utilizat pentru păstrarea exclusivă a informațiilor private.

### 5.2. Instalarea Redis

Pentru Windows 11 poate fi utilizat Redis într-un mediu WSL cu Ubuntu.

Instalarea WSL din PowerShell, cu drepturi de administrator:

```powershell
wsl --install -d Ubuntu
```

După instalare și repornirea calculatorului, se deschide Ubuntu.

Comenzile de instalare:

```bash
sudo apt update
sudo apt install redis-server redis-tools -y
```

Pornirea serviciului:

```bash
sudo service redis-server start
```

Verificarea conexiunii:

```bash
redis-cli PING
```

Rezultatul așteptat:

```text
PONG
```

Comenzile Redis se introduc după pornirea interfeței:

```bash
redis-cli
```

### 5.3. Primul transcript – Stock price

Se presupune că cheia demonstrativă nu există inițial.

#### Pasul 1. Verificarea cheii

```redis
GET stock:price:v1:NASDAQ:AAPL:USD
```

Rezultat așteptat:

```text
(nil)
```

Valoarea nu există în Redis.

#### Pasul 2. Citirea sursei persistente

Conform diagramei de secvență, Dashboard Application citește ultimul preț acceptat din Market Data Store.

Pentru demonstrație este utilizată o valoare JSON fictivă.

```redis
SET stock:price:v1:NASDAQ:AAPL:USD '{"stock_id":"NASDAQ:AAPL","symbol":"AAPL","exchange":"NASDAQ","currency":"USD","price":195.42,"provider_time":"2026-12-02T14:45:00Z","cached_at":"2026-12-02T15:00:00Z","source_status":"delayed"}' EX 10
```

Rezultat așteptat:

```text
OK
```

Parametrul EX 10 stabilește expirarea cheii după zece secunde.

Exemplul presupune că simularea are loc la momentul cached_at indicat și că prețul respectă politica de actualitate.

#### Pasul 3. Citirea valorii

```redis
GET stock:price:v1:NASDAQ:AAPL:USD
```

Rezultat așteptat:

```text
"{\"stock_id\":\"NASDAQ:AAPL\",\"symbol\":\"AAPL\",\"exchange\":\"NASDAQ\",\"currency\":\"USD\",\"price\":195.42,\"provider_time\":\"2026-12-02T14:45:00Z\",\"cached_at\":\"2026-12-02T15:00:00Z\",\"source_status\":\"delayed\"}"
```

#### Pasul 4. Verificarea TTL-ului

```redis
TTL stock:price:v1:NASDAQ:AAPL:USD
```

Exemplu de rezultat:

```text
(integer) 9
```

Valoarea exactă depinde de timpul scurs după executarea comenzii SET.

#### Transcript complet demonstrativ

```text
127.0.0.1:6379> PING
PONG

127.0.0.1:6379> GET stock:price:v1:NASDAQ:AAPL:USD
(nil)

127.0.0.1:6379> SET stock:price:v1:NASDAQ:AAPL:USD '{"stock_id":"NASDAQ:AAPL","symbol":"AAPL","exchange":"NASDAQ","currency":"USD","price":195.42,"provider_time":"2026-12-02T14:45:00Z","cached_at":"2026-12-02T15:00:00Z","source_status":"delayed"}' EX 10
OK

127.0.0.1:6379> GET stock:price:v1:NASDAQ:AAPL:USD
"{\"stock_id\":\"NASDAQ:AAPL\",\"symbol\":\"AAPL\",\"exchange\":\"NASDAQ\",\"currency\":\"USD\",\"price\":195.42,\"provider_time\":\"2026-12-02T14:45:00Z\",\"cached_at\":\"2026-12-02T15:00:00Z\",\"source_status\":\"delayed\"}"

127.0.0.1:6379> TTL stock:price:v1:NASDAQ:AAPL:USD
(integer) 9
```

După expirarea cheii:

```redis
GET stock:price:v1:NASDAQ:AAPL:USD
```

Rezultat:

```text
(nil)
```

### 5.4. Al doilea transcript – History

#### Pasul 1. Verificarea cheii

```redis
GET stock:history:v1:NASDAQ:AAPL:USD:1d:2026-11-30:2026-12-01:close:raw:asc
```

Rezultat așteptat:

```text
(nil)
```

#### Pasul 2. Citirea sursei persistente și completarea Redis

Dashboard Application citește punctele istorice confirmate din Market Data Store.

```redis
SET stock:history:v1:NASDAQ:AAPL:USD:1d:2026-11-30:2026-12-01:close:raw:asc '{"stock_id":"NASDAQ:AAPL","currency":"USD","interval":"1d","from":"2026-11-30","to":"2026-12-01","price_type":"close","adjustment":"raw","order":"asc","points":[{"date":"2026-11-30","close":194.18},{"date":"2026-12-01","close":195.42}],"latest_confirmed_session":"2026-12-01","source_synced_at":"2026-12-01T22:00:00Z","cached_at":"2026-12-02T15:00:00Z","complete":true}' EX 300
```

Rezultat așteptat:

```text
OK
```

Parametrul EX 300 stabilește expirarea după 300 de secunde, adică cinci minute.

#### Pasul 3. Citirea valorii

```redis
GET stock:history:v1:NASDAQ:AAPL:USD:1d:2026-11-30:2026-12-01:close:raw:asc
```

Rezultatul este valoarea JSON introdusă anterior.

#### Pasul 4. Verificarea TTL-ului

```redis
TTL stock:history:v1:NASDAQ:AAPL:USD:1d:2026-11-30:2026-12-01:close:raw:asc
```

Exemplu de rezultat:

```text
(integer) 299
```

#### Transcript complet demonstrativ

```text
127.0.0.1:6379> GET stock:history:v1:NASDAQ:AAPL:USD:1d:2026-11-30:2026-12-01:close:raw:asc
(nil)

127.0.0.1:6379> SET stock:history:v1:NASDAQ:AAPL:USD:1d:2026-11-30:2026-12-01:close:raw:asc '{"stock_id":"NASDAQ:AAPL","currency":"USD","interval":"1d","from":"2026-11-30","to":"2026-12-01","price_type":"close","adjustment":"raw","order":"asc","points":[{"date":"2026-11-30","close":194.18},{"date":"2026-12-01","close":195.42}],"latest_confirmed_session":"2026-12-01","source_synced_at":"2026-12-01T22:00:00Z","cached_at":"2026-12-02T15:00:00Z","complete":true}' EX 300
OK

127.0.0.1:6379> GET stock:history:v1:NASDAQ:AAPL:USD:1d:2026-11-30:2026-12-01:close:raw:asc
"{\"stock_id\":\"NASDAQ:AAPL\",\"currency\":\"USD\",\"interval\":\"1d\",\"from\":\"2026-11-30\",\"to\":\"2026-12-01\",\"price_type\":\"close\",\"adjustment\":\"raw\",\"order\":\"asc\",\"points\":[{\"date\":\"2026-11-30\",\"close\":194.18},{\"date\":\"2026-12-01\",\"close\":195.42}],\"latest_confirmed_session\":\"2026-12-01\",\"source_synced_at\":\"2026-12-01T22:00:00Z\",\"cached_at\":\"2026-12-02T15:00:00Z\",\"complete\":true}"

127.0.0.1:6379> TTL stock:history:v1:NASDAQ:AAPL:USD:1d:2026-11-30:2026-12-01:close:raw:asc
(integer) 299
```

Transcrierile prezintă rezultatele așteptate pentru comenzile propuse.

Ele nu reprezintă dovezi ale unei execuții locale deja efectuate.

### 5.5. Comenzile Redis utilizate

| Comandă | Responsabilitate |
|---|---|
| PING | Verifică dacă serverul răspunde |
| GET | Citește valoarea unei chei |
| SET | Introduce sau actualizează o valoare |
| EX | Stabilește expirarea în secunde |
| TTL | Returnează durata de viață rămasă |
| DEL | Elimină o cheie |

Rezultatele comenzii TTL:

| Valoare | Semnificație |
|---|---|
| Număr pozitiv | Secunde rămase până la expirare |
| 0 | Cheia este aproape de expirare |
| -1 | Cheia există, dar nu are expirare |
| -2 | Cheia nu există |

### 5.6. Diferența dintre TTL și actualitatea sursei

TTL indică durata de viață rămasă a unei intrări în Redis.

Acesta nu demonstrează că informația financiară este actuală.

Exemplu:

    Momentul cotatiei: 14:00 UTC
    Momentul memorarii: 15:00 UTC
    TTL Redis: 10 secunde

Chiar dacă intrarea tocmai a fost introdusă în Redis, prețul are deja o vechime de 60 de minute.

Deoarece limita acceptată în timpul sesiunii este de 30 de minute, valoarea nu trebuie utilizată ca preț curent.

Formula:

    Vechime_sursa = momentul_curent - provider_time

    Vechime_cache = momentul_curent - cached_at

Vechimea sursei și vechimea cache-ului sunt două măsuri independente.

În cazul istoricului, același principiu se aplică verificării sesiunilor confirmate, completitudinii și retenției.

### 5.7. Alegerea mecanismului de persistență Redis

Redis oferă mai multe posibilități de persistență.

| Mecanism | Descriere |
|---|---|
| Fără persistență | Datele există numai în memorie |
| RDB | Salvarea periodică a unei imagini a datelor |
| AOF | Înregistrarea operațiilor care modifică datele |

Pentru această arhitectură este aleasă funcționarea fără persistență pe disc.

Justificare:

- Redis păstrează numai rezultate temporare.
- Datele pot fi reconstruite din Market Data Store.
- Pierderea cache-ului nu determină pierderea datelor financiare acceptate.
- Listele Watchlist nu depind de Redis.
- Aplicația este dimensionată fără presupunerea unei rate de succes a cache-ului.

Exemplu de configurație pentru o instanță Redis dedicată laboratorului:

```conf
save ""
appendonly no
```

Verificarea configurației:

```redis
CONFIG GET save
CONFIG GET appendonly
```

Această alegere se aplică numai instanței Redis dedicate cache-ului, nu unui server care păstrează alte date importante.

### 5.8. Comportamentul după repornirea Redis

Dacă Redis repornește fără date:

1. Instanțele Dashboard continuă să accepte cereri.
2. Sunt verificate intrările L1 încă acceptabile.
3. Cererile fără cache utilizează fallback-ul limitat.
4. Datele valide sunt citite din Market Data Store.
5. Redis este populat din nou.
6. Preîncălzirea controlată poate fi reluată.
7. Cererile care depășesc capacitatea primesc un mesaj explicit.

Redis nu reprezintă o condiție obligatorie pentru reconstruirea rezultatelor publice.

---

## 6. Verificarea arhitecturii propuse

### 6.1. Scenarii de testare

| Nr. | Scenariu | Rezultat așteptat |
|---|---|---|
| 1 | Patru instanțe și 720 RPS | Cererile sunt distribuite între instanțe |
| 2 | Pierderea unei instanțe | Capacitatea rămasă este 750 RPS |
| 3 | Pierderea unei replici | Capacitatea publică rămasă este 800 RPS |
| 4 | L1 hit valid | Rezultatul este utilizat fără Redis |
| 5 | L1 miss și Redis hit | L1 este completat |
| 6 | Miss în ambele cache-uri | Se accesează sursa persistentă |
| 7 | Redis indisponibil | Se utilizează fallback-ul controlat |
| 8 | Preț prea vechi în Redis | Rezultatul este respins |
| 9 | Istoric incomplet | Nu este prezentat drept rezultat complet |
| 10 | Fallback suprasolicitat | Se afișează indisponibilitatea |
| 11 | Preîncălzire incompletă | Citirile utilizează fallback dacă există capacitate |
| 12 | Repornirea Redis | Cache-ul este reconstruit |
| 13 | Furnizor indisponibil | Datele acceptate sunt păstrate în limitele politicii |
| 14 | Modificare Watchlist confirmată | Este vizibilă de pe orice instanță |
| 15 | Pierderea unei instanțe cu L1 populat | Datele temporare sunt reconstruite |

### 6.2. Indicatori care trebuie măsurați

| Indicator | Scop |
|---|---|
| Latența P95 | Verificarea țintelor de răspuns |
| Latența P99 | Identificarea cererilor foarte lente |
| RPS per instanță | Verificarea capacității |
| RPS per replică | Verificarea încărcării depozitului |
| L1 hit rate | Evaluarea memoriei locale |
| Redis hit rate | Evaluarea cache-ului distribuit |
| Fallback RPS | Evaluarea dependenței de sursa persistentă |
| Replication lag | Identificarea replicilor întârziate |
| Vechimea cotațiilor | Verificarea actualității prețurilor |
| Rata erorilor | Evaluarea rezultatelor indisponibile |
| Timpul de recuperare | Evaluarea revenirii după defecțiune |

Rata de succes a cache-ului trebuie măsurată, nu presupusă în calculele inițiale.

### 6.3. Limitările arhitecturii

Arhitectura propusă prezintă următoarele limitări:

- Load Balancer-ul necesită protecție împotriva propriilor defecțiuni.
- Replicarea asincronă poate introduce întârzieri.
- User Data Store poate reprezenta un punct de indisponibilitate.
- Market Data Collector rămâne o dependență importantă.
- Cache-ul nu garantează actualitatea datelor furnizorului.
- Pierderea liderului necesită un mecanism separat de failover.
- Replicile nu cresc automat capacitatea de scriere.
- Resursele necesare operațiilor History și Filter trebuie măsurate.
- Estimările nu reprezintă rezultate ale unor teste reale de performanță.

Disponibilitatea sistemului trebuie măsurată separat în timpul și în afara sesiunilor bursiere, conform laboratorului nr. 2.

### 6.4. Deciziile noi față de laboratoarele precedente

| Decizie | Modificare |
|---|---|
| Instanțe Dashboard | Patru instanțe pentru fluxul analizat |
| Distribuirea cererilor | L7 și Round Robin |
| Stocarea datelor de piață | Un lider și trei replici |
| Cache | L1 local și L2 Redis |
| Redis persistence | Fără persistență pe disc |
| Stock price TTL | Maximum 10 secunde în Redis |
| History TTL | Maximum 300 secunde în Redis |
| Replication lag | Limită operațională estimată de 5 secunde |
| Rezervă de capacitate | 20% pentru Stock price în acest laborator |
| Limitele produsului | Neschimbate |
| Cerințele de calitate | Păstrate din laboratorul nr. 2 |

---

## 7. Concluzie

În cadrul lucrării de laborator nr. 4 a fost dezvoltată arhitectura produsului Personal Investment Dashboard pentru a suporta un volum mai mare de solicitări.

Pornind de la 600 de cereri Stock price pe secundă și aplicând o rezervă de 20%, a fost obținută o țintă de 720 RPS.

În urma calculelor s-a stabilit necesitatea utilizării a patru instanțe Dashboard, care păstrează o capacitate de 750 RPS după pierderea uneia dintre ele.

Pentru distribuirea cererilor a fost ales un Load Balancer de nivel L7, utilizând metoda Round Robin.

Market Data Store a fost extins prin introducerea unui nod principal și a trei replici de citire.

Au fost definite două cazuri de utilizare pentru cache: Stock price și History.

Arhitectura utilizează memoria locală L1 și Redis L2 pentru reducerea citirilor repetitive.

Au fost elaborate contractele cache-urilor, diagramele de secvență, regulile de preîncălzire și mecanismele de fallback.

Au fost prezentate comenzile Redis necesare pentru introducerea valorilor JSON, citirea lor și verificarea timpului de expirare.

Configurația Redis fără persistență este justificată prin posibilitatea reconstruirii datelor din sursa persistentă.

Rezultatele obținute demonstrează conceptual modul în care scalarea orizontală, replicarea și cache-ul pot contribui la îmbunătățirea performanței și disponibilității produsului.

Confirmarea capacității reale necesită executarea testelor de performanță și a scenariilor de defecțiune.

---

## 8. Lista de verificare

- [x] A fost calculată rezerva de capacitate de 20%.
- [x] A fost calculat numărul minim de instanțe Dashboard.
- [x] A fost analizată pierderea unei instanțe.
- [x] A fost selectat un Load Balancer L7.
- [x] A fost justificată metoda Round Robin.
- [x] Au fost identificate datele persistente și temporare.
- [x] A fost actualizată diagrama Container.
- [x] Au fost reprezentate replicile bazei de date.
- [x] Au fost calculate capacitățile replicilor.
- [x] Au fost definite două cazuri de utilizare cache.
- [x] Au fost definite contractele Stock price și History.
- [x] Au fost elaborate două diagrame de secvență.
- [x] Cache-urile comune nu conțin date private.
- [x] Au fost analizate L1 hit, Redis hit și cache miss.
- [x] Au fost analizate erorile sursei persistente.
- [x] Au fost definite limitele preîncălzirii.
- [x] Au fost definite regulile fallback.
- [x] Au fost prezentate comenzile GET, SET EX și TTL.
- [x] A fost explicată diferența dintre TTL și actualitatea sursei.
- [x] A fost aleasă politica de persistență Redis.
- [x] Au fost păstrate cerințele laboratoarelor precedente.
- [x] Comenzile Redis au fost executate local și rezultatele au fost documentate.
- [x] Diagramele Mermaid au fost verificate prin previzualizarea GitHub.

---

## 9. Bibliografie

1. [Lecture 5 – Horizontal Scaling, Caching, and Availability](https://github.com/iuliik027/system-design-labs/blob/main/lectures/lecture-05-horizontal-scaling-caching-and-availability.md)

2. [Redis – Installation Guide](https://redis.io/docs/latest/operate/oss_and_stack/install/install-redis/)

3. [Redis – Getting Started](https://redis.io/docs/latest/develop/get-started/)

4. [Redis – Command Line Interface](https://redis.io/docs/latest/develop/tools/cli/)

5. [Redis – SET Command](https://redis.io/docs/latest/commands/set/)

6. [Redis – GET Command](https://redis.io/docs/latest/commands/get/)

7. [Redis – TTL Command](https://redis.io/docs/latest/commands/ttl/)

8. [Redis – Persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)

9. [Kubernetes – Horizontal Pod Autoscaling](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)

10. [C4 Model – Container Diagram](https://c4model.com/diagrams/container)

11. [Mermaid – Sequence Diagrams](https://mermaid.js.org/syntax/sequenceDiagram.html)

12. [Laboratorul nr. 2 – Cuantificarea cererilor de citire](../lab-2/)

13. [Laboratorul nr. 3 – Definirea arhitecturii Dashboard-ului](../lab-3/)
