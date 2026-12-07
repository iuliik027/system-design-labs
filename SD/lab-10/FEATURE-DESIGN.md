# Plasarea comenzilor și rezervarea stocului

**RFC-SHOP-02 | Versiunea 1.0 | Statut: propus | Nivel: mediu**

Document părinte: [SYSTEM-DESIGN.md](SYSTEM-DESIGN.md).

## 1. Problemă și limită

Mai mulți clienți pot comanda simultan ultimul produs disponibil. O întrerupere după commit poate determina repetarea solicitării. Funcționalitatea necesită proiectare medie deoarece implică API, identitate, liderul DB, worker, notificări și recuperarea stării. Domeniul începe cu cererea de comandă și se termină cu rezervarea confirmată și notificarea recuperabilă. Anularea și expedierea sunt tratate doar pentru efectul asupra rezervării. Plata online și livrarea nu sunt incluse.

## 2. Cerințe și măsurători

MUST: verificarea identității și prețurilor, rezervarea atomică a tuturor liniilor, aceeași comandă la aceeași cheie și același conținut, acces numai proprietarului, recuperarea notificărilor. MUST NOT: stoc negativ, rezervări parțiale după eșec, succes înainte de commit, utilizarea cache-ului ca autoritate pentru stoc. SHOULD: notificare în fundal, fără blocarea răspunsului.

Ținte moștenite din propunerea sistemului: P95 plasare ≤ 2 secunde la 20 comenzi/s și trafic catalog simultan; zero supravânzări și duplicate inclusiv la retry; P95 reluare notificări ≤ 60 s după revenire, la sarcină nominală. Nu sunt rezultate testate.

## 3. Interacțiuni

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#ffffff","primaryBorderColor":"#000000","primaryTextColor":"#000000","lineColor":"#000000","clusterBkg":"#ffffff"}}}%%
flowchart LR
 C[Client] -->|POST comandă prin LB| A
 subgraph S[Online Shop System]
 A[Shop API] -->|Tranzacție atomică| D[(DB lider)]
 W[Notification Worker] -->|Lease și progres outbox| D
 end
 A -->|Verificare token| I[Furnizor identitate]
 W -->|Notificare cu event ID| E[Furnizor email]
```

## 4. Contract și date

`POST /api/v1/orders`, antet `Authorization: Bearer <token>` și `Idempotency-Key: 7d91a3-demo`. Cheia are maximum 128 caractere, este obligatorie și unică per proprietar. Adresa este obligatorie (1–250 caractere), lista conține 1–50 produse distincte, cantitate 1–99 și prețul așteptat în bani, întreg nenegativ. Moneda este MDL. Identitatea, totalul și starea sunt controlate de server.

```json
{"items":[{"productId":"P101","quantity":2,"expectedUnitPriceMinor":15000}],"deliveryAddress":"Chișinău, adresă demonstrativă"}
```

Răspuns 201 după commit, inclusiv la repetarea aceleiași chei și aceluiași conținut:

```json
{"orderId":"O742","status":"confirmed","totalMinor":30000,"currency":"MDL"}
```

`GET /api/v1/orders/O742` întoarce starea curentă doar proprietarului. 400 pentru input invalid, 401 token invalid, 404 comandă inaccesibilă, 409 stoc/preț schimbat sau aceeași cheie cu alt conținut, 429 cu Retry-After pentru limitare, 503 pentru indisponibilitate sau rezultat necunoscut. Exemplu: `{"code":"OUT_OF_STOCK","message":"Stoc insuficient"}`. La 503 clientul repetă aceeași cheie și același corp, nu creează o comandă nouă.

| Înregistrare | Regulă |
|---|---|
| Inventory | 0 ≤ reserved ≤ on_hand; cantități întregi |
| Order/OrderLine | total_minor = suma quantity × unit_price_minor; preț fixat la commit |
| Reservation | unică per order_id și product_id; active, consumed sau released |
| RequestRecord | unic owner_id + idempotency_key; hash normalizat și răspuns fixat la succes |
| Outbox | event_id stabil, order_id, state, attempts, next_attempt_at, lease_until |

Cheile comenzilor reușite se păstrează cât timp comanda este recuperabilă; înainte de producție se stabilește retenția și comportamentul după expirare. Până atunci nu se reutilizează cheile. Tokenul valid furnizează owner_id; filtrele și verificările nu acceptă proprietar din corpul cererii.

### Stări și invariante

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000"}}}%%
stateDiagram-v2
 [*] --> confirmed: commit și rezervare
 confirmed --> cancelled: eliberare atomică
 confirmed --> shipped: consum atomic
 cancelled --> [*]
 shipped --> [*]
```

La confirmare reserved crește cu quantity, on_hand nu se schimbă. La anulare reserved scade o singură dată. La expediere on_hand și reserved scad împreună. Anularea și expedierea folosesc blocarea aceleiași comenzi și verificarea stării; tranzițiile terminale nu se repetă. Administratorul nu poate seta on_hand sub reserved.

## 5. Algoritmul și fluxul normal

API validează identitatea, normalizează cererea și calculează hash. În tranzacție revendică cheia unică; dacă există, compară hash și returnează răspunsul salvat sau 409. Blochează produsele și inventarul în ordine deterministă după product_id, verifică statutul activ, prețul și disponibilul. Dacă o linie eșuează, rollback integral, inclusiv cheia revendicată; după un 409 de stoc/preț, clientul reconfirmă prin cheie nouă. În caz de succes creează comanda, liniile, rezervările, răspunsul idempotent și evenimentul outbox, apoi commit durabil. Un concurent așteaptă un interval limitat sau primește 503 cu retry pe aceeași cheie. Workerul revendică evenimentul prin lease limitat, trimite email și salvează progresul după confirmare.

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#ffffff","actorBorder":"#000000","actorTextColor":"#000000","signalColor":"#000000","signalTextColor":"#000000"}}}%%
sequenceDiagram
 actor C as Client
 participant A as Shop API
 participant D as DB lider
 participant W as Notification Worker
 participant E as Furnizor email
 C->>A: POST comandă, token, cheie K
 A->>A: Verifică identitate și input
 A->>D: Începe tranzacție, revendică K, blochează stoc
 alt Stoc și preț acceptate
 A->>D: Salvează comandă, rezervare, răspuns și outbox
 D-->>A: Commit confirmat
 A-->>C: 201 și orderId
 W->>D: Revendică evenimentul cu lease
 W->>E: Trimite cu eventId stabil
 E-->>W: Confirmare
 W->>D: Marchează trimis
 else Stoc insuficient sau preț schimbat
 A->>D: Rollback
 A-->>C: 409 Conflict
 end
```

Succesul feature-ului este commitul durabil; succesul notificării este separat.

## 6. Eșec și recuperare

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#ffffff","actorBorder":"#000000","actorTextColor":"#000000","signalColor":"#000000","signalTextColor":"#000000"}}}%%
sequenceDiagram
 actor C as Client
 participant A as Shop API
 participant D as DB lider
 C->>A: POST cu K
 A->>D: Tranzacție cu K
 D-->>A: Commit confirmat
 Note over A: Procesul se oprește înainte de răspuns
 C->>A: Retry cu același K prin altă instanță
 A->>D: Caută owner și K
 D-->>A: Răspuns salvat și hash
 A->>A: Verifică hash identic
 A-->>C: 201 cu același orderId
```

Dacă prima tranzacție nu a fost comisă, retry-ul poate crea o singură comandă. Dacă rezultatul commitului nu este cunoscut, nu se returnează succes până la confirmarea înregistrării. Dacă liderul nu este disponibil, 503; nici Redis, nici replica de catalog nu autorizează rezervarea. La timeout email, workerul păstrează evenimentul și reîncearcă după backoff 2, 4, 8 secunde până la maximum 5 minute între încercări; după 10 încercări alertează operatorul și păstrează evenimentul pentru reluare manuală. Lease de 30 secunde, verificare la 5 secunde; workerul nu confirmă un lease pierdut. Retrimiterea folosește event_id identic; fără deduplicare la furnizor pot exista emailuri duplicate, dar nu comenzi duplicate. UI afișează încărcare, apoi confirmare, conflict explicit sau rezultat necunoscut cu opțiune de retry sigur.

## 7. Alternative și ADR-02

| Criteriu | A: tranzacție cu blocare pesimistă | B: tranzacție cu actualizare condiționată optimistă |
|---|---|---|
| Mecanism | Blochează rândurile, verifică disponibilul și prețul | Compară versiunile și disponibilul la UPDATE; rollback și retry la conflict |
| Corectitudine | Atomicitate, cheie unică, outbox | Aceleași invariante, cheie unică și outbox |
| Performanță | Așteptare la produse populare; blocări scurte | Mai puțină așteptare explicită; retry costisitor la conflict |
| Recuperare | Cheie stabilă și outbox | Aceeași recuperare |
| Cost | Ordine globală de blocare și timeout | Gestionarea conflictelor, versionare și buget retry |

**Alegere propusă:** A pentru simplitatea verificării rezervării multi-produs și a prețurilor la sarcina inițială. Dezavantajul este așteptarea la produse foarte populare. Dacă testele nu ating Q2, se reevaluează B; niciuna nu garantează latența fără măsurare.

## 8. Implementare, testare și operare

1. Schema cu unicitate, tranzacție și invariante; 2. contract și validare; 3. rezervarea atomică și replay; 4. outbox cu lease; 5. monitorizare și rollout gradual.

| Test | Rezultat acceptat |
|---|---|
| 100 solicitări concurente pentru o unitate | Exact o confirmare, reserved=1 |
| Două linii, una fără stoc | Nicio rezervare și nicio comandă |
| Aceeași cheie simultan | Un singur order_id |
| Aceeași cheie, corp diferit după succes | 409 |
| Oprire după commit | Retry returnează identificatorul inițial |
| Anulare concurentă cu expedierea | O singură tranziție terminală |
| Citire cu alt proprietar | 404, fără date private |
| Worker oprit și repornit | Evenimentul este reluat, fără rezervare nouă |
| Redis gol și sarcină mixtă | Corectitudine păstrată; verificarea Q1/Q2 |

Indicatori: P95 plasare, conflicte, timeout, durata blocărilor, duplicate detectate, vârsta celui mai vechi outbox, erori furnizor. Rollback: oprește plasările noi prin feature flag, păstrează starea durabilă și permite citirea comenzilor și recuperarea workerului.

## 9. Riscuri și întrebări

| Tip | Element | Responsabil | Acțiune/termen |
|---|---|---|---|
| Risc | Deadlock sau așteptare excesivă | Backend | Ordine deterministă și teste înainte de release |
| Risc | Commit pierdut la failover | DBA | Validare replicare durabilă înainte de producție |
| Risc | Email duplicat | Backend | Confirmă deduplicarea furnizorului înainte de integrare |
| Întrebare | Retenție chei și comenzi | Product/juridic | Decide înainte de schema finală |
| Întrebare | Volum real pentru produs popular | QA/Product | Testează înainte de aprobarea ADR |

Statutul rămâne propus până la review, răspuns la întrebările blocante și validarea criteriilor. Nu este necesar cod de aplicație pentru această lucrare.
