# Online Shop Management System — proiectarea sistemului

**RFC-SHOP-01 | Versiunea 1.0 | Statut: propus | Nivel: înalt**

Document conex: [FEATURE-DESIGN.md](FEATURE-DESIGN.md).

## 1. Problema și domeniul

Clienții au nevoie de un catalog ușor de consultat și de posibilitatea de a comanda produse fără riscul confirmării unui stoc inexistent. Promisiunea produsului este afișarea ofertelor și înregistrarea sigură a comenzilor, cu un rezultat clar și acces privat la istoricul acestora.

Actorii sunt clientul autentificat, vizitatorul, administratorul magazinului și furnizorul extern de identitate. Administratorul întreține catalogul și stocul. Sistemul este destinat unui singur magazin, cu o singură monedă (MDL) și plata la livrare. Procesarea cardurilor, marketplace, recomandările AI, retururile automate și integrarea curierilor nu sunt obiective ale primei versiuni. Nu se gestionează date de card.

## 2. Cerințe funcționale

### MUST
- Vizitatorul poate căuta, filtra și consulta produsele active, cu paginare.
- Clientul autentificat poate modifica propriul coș și trimite o comandă.
- Sistemul verifică prețul acceptat de client și stocul la plasare; la schimbarea prețului cere reconfirmare.
- Comanda confirmată și rezervarea aferentă sunt salvate atomic; istoricul rămâne accesibil după repornire.
- Clientul poate consulta numai comenzile proprii; administratorul poate actualiza stocul cu autorizare și audit.
- Expedierea consumă rezervarea; anularea permisă înainte de expediere o eliberează o singură dată.

### SHOULD
- Catalogul public este servit din cache când copia este valabilă.
- Clientul primește o notificare după confirmare; indisponibilitatea notificărilor nu anulează comanda.

### MUST NOT
- Nu se confirmă stoc negativ sau o comandă duplicată din repetarea aceleiași solicitări.
- Nu se expun coșurile, comenzile sau datele personale în cache public.
- Nu se prezintă o operație neconfirmată de baza de date drept reușită.

## 3. Calitate și volum de lucru

Valorile de mai jos sunt ipoteze de proiectare pentru magazinul online, nu rezultate ale unor măsurători.

| ID | Măsură și țintă | Condiție |
|---|---|---|
| Q1 | P95 catalog ≤ 500 ms | 600 citiri/s, dependențe sănătoase, inclusiv cache rece |
| Q2 | P95 plasare ≤ 2 s | 20 comenzi/s, dependențe sănătoase, trafic catalog simultan |
| Q3 | Disponibilitate lunară ≥ 99,9% | Cereri valide, măsurare sintetică și trafic real; erorile 5xx și timeout sunt eșecuri |
| Q4 | Zero supravânzări și comenzi duplicate | Inclusiv concurență, retry și pierderea răspunsului |
| Q5 | Recuperare notificări în ≤ 60 s de la revenirea workerului | Dependențe sănătoase, volum nominal, P95 |

Ipoteză: 3000 utilizatori simultani, 0,2 citiri catalog/s/utilizator = 600 RPS. Rezervă 20% = 720 RPS. Dacă o instanță suportă 250 RPS catalog la încărcarea mixtă definită, sunt necesare ceil(720/250)+1 = 4 instanțe; după pierderea uneia rămân 750 RPS. Dacă o replică suportă 400 RPS, sunt necesare 3 replici pentru a păstra 800 RPS după pierderea uneia. Liderul nu este inclus în capacitatea publică. Aceste capacități trebuie confirmate prin teste mixte, fără a presupune cache hit. Pentru o lună de 30 zile, bugetul de indisponibilitate la 99,9% este 43,2 minute; nu este o garanție oferită de numărul de replici.

## 4. Arhitectură

### System View

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000"}}}%%
flowchart LR
 V[Client sau vizitator] -->|Catalog și comenzi| S[Online Shop System]
 A[Administrator] -->|Catalog și stoc| S
 S -->|Validare identitate| I[Furnizor identitate]
 S -->|Notificări| E[Furnizor email]
```

### Container View — varianta propusă

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000"}}}%%
flowchart TB
 U[Browser] -->|HTTPS| B
 I[Furnizor identitate]
 E[Furnizor email]
 subgraph S[Online Shop System]
 B[L7 Load Balancer] --> A[Shop API - 4 instanțe cu L1]
 A -->|Cache public| R[(Redis L2)]
 A -->|Catalog| D[(3 replici de citire)]
 A -->|Comenzi și stoc| P[(DB lider)]
 P -->|Replicare| D
 W[Notification Worker] -->|Citește outbox și salvează progres| P
 end
 A -->|Verifică token| I
 W -->|Trimite notificare| E
```

API-ul stateless verifică identitatea și rolul, servește catalogul și coordonează tranzacțiile. Load Balancer distribuie round robin numai către instanțe ready; cererile cu cost diferit pot dezechilibra sarcina. Workerul procesează notificările durabile separat. Redis și L1 sunt reconstruibile. Liderul păstrează starea autoritativă, replicile servesc numai catalogul public; o replică prea întârziată este exclusă. Scrierile confirmate necesită replicare durabilă sincronă la cel puțin un standby eligibil înainte de răspuns; failover cu fencing și alegerea unui nod care conține toate commiturile confirmate. În lipsa acestui mecanism scrierile sunt oprite. Citirile private folosesc liderul.

### Date autoritative

| Entitate | Identitate | Fapte stocate |
|---|---|---|
| Product | product_id | name, category_id, price_minor, currency, active, updated_at |
| Inventory | product_id | on_hand, reserved, version |
| CartItem | owner_id + product_id | quantity |
| Order | order_id | owner_id, status, total_minor, created_at, delivery_address |
| OrderLine | order_id + product_id | quantity, unit_price_minor |
| Reservation | order_id + product_id | quantity, status |
| RequestRecord | owner_id + idempotency_key | request_hash, order_id, response_status, response_body |
| Outbox | event_id | order_id, event_type, state, attempts, next_attempt_at |

Identitatea clientului este subiectul tokenului extern, nu un câmp ales de client. Sumele sunt întregi în bani; disponibil = on_hand − reserved, iar totalul se calculează din liniile comenzii și se fixează la confirmare. Cache-ul nu decide stocul. Datele personale sunt protejate prin acces restrâns și criptare; logurile nu conțin adrese sau tokenuri.

### Contract HTTP sumar

`GET /api/v1/products` (q, category, cursor, limit 1–100, implicit 20; ordine product_id); `GET /api/v1/products/{id}`; `GET /api/v1/cart`; `PUT /api/v1/cart/items/{productId}`; `DELETE /api/v1/cart/items/{productId}`; `POST /api/v1/orders`; `GET /api/v1/orders/{id}`; `GET /api/v1/orders` (cursor); `POST /api/v1/orders/{id}/cancel`; `PATCH /api/v1/admin/inventory/{productId}`; `POST /api/v1/admin/orders/{id}/ship`. Operațiile private cer Bearer token și verificarea proprietarului sau rolului administrator. Erori uniforme: `{"code":"OUT_OF_STOCK","message":"Stoc insuficient"}`. 400 input invalid, 401 neautentificat, 403 rol insuficient, 404 resursă inaccesibilă, 409 conflict, 429 limitare cu Retry-After, 503 indisponibilitate.

## 5. Flux principal și erori

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#ffffff","actorBorder":"#000000","actorTextColor":"#000000","signalColor":"#000000","signalTextColor":"#000000"}}}%%
sequenceDiagram
 actor C as Client
 participant S as Online Shop System
 participant I as Furnizor identitate
 C->>S: Caută și selectează produsul
 S-->>C: Catalog și preț afișat
 C->>S: Trimite comanda cu token și cheie de repetare
 S->>I: Verifică identitatea dacă este necesar
 alt Identitate validă și commit confirmat
 S-->>C: Comandă confirmată și identificator
 C->>S: Consultă comanda proprie
 S-->>C: Stare confirmată
 else Dependență indisponibilă sau commit necunoscut
 S-->>C: Rezultat indisponibil, repetă cu aceeași cheie
 end
```

Succesul este commitul comenzii și rezervării, nu răspunsul email. Dacă stocul lipsește, clientul primește 409; dacă Redis cade, catalogul folosește replicile în limita capacității; dacă liderul cade, nu se confirmă comenzi noi. Dacă identitatea nu poate fi verificată, accesul privat este refuzat temporar. La timeout clientul păstrează cheia inițială.

## 6. Alternative și ADR-01

| Criteriu | A: aplicație unică modulară cu joburi interne | B: API stateless și worker separat |
|---|---|---|
| Corectitudine | Tranzacție DB și outbox durabil | Aceeași tranzacție și outbox |
| Q1/Q2 | Pooluri separate și limitarea joburilor; necesită test | Resurse separate pentru notificări; necesită test |
| Q3/Q5 | Replici aplicație, joburi cu lease și retry | Replici API, worker cu lease și retry independent |
| Cost | Mai puține deploymenturi; concurență pentru resurse | Mai multe deploymenturi și monitorizare |

**Decizie propusă:** B, deoarece notificările și recuperarea lor nu trebuie să consume resursele API-ului în timpul vârfurilor. Dezavantaj: operare și depanare distribuită mai complexă. Ambele variante păstrează comenzile în DB, fără a depinde de cache.

## 7. Riscuri și întrebări deschise

| Tip | Problemă | Responsabil | Acțiune și termen |
|---|---|---|---|
| Risc | Supravânzare concurentă | Backend | Teste tranzacționale înainte de release |
| Risc | Pierdere commit la failover | DBA | Test de promovare și fencing înainte de producție |
| Risc | Cache rece suprasolicită DB | Platform | Test 720 RPS fără Redis înainte de release |
| Risc | Acces la comanda altui client | Security | Teste de autorizare înainte de release |
| Întrebare | Volumul 600/20 RPS este realist? | Product owner | Confirmă înainte de aprobarea RFC |
| Întrebare | Retenția datelor personale și comenzilor? | Product owner/juridic | Decide înainte de definirea schemei de producție |
| Întrebare | Furnizorul email acceptă idempotency key? | Backend | Verifică înainte de integrare |

## 8. Pregătirea implementării

1. Contracte API și schema tranzacțională; 2. catalog și autorizare; 3. plasare și rezervare conform documentului de feature; 4. worker și recuperare; 5. cache și replici; 6. teste concurente, sarcină mixtă și failover. Lansarea se face gradual; rollbackul dezactivează noile plasări fără a șterge comenzile sau rezervările existente.

Referință metodologică: [Lecture 10](https://github.com/iuliik027/system-design-labs/blob/main/lectures/lecture-10-engineering-design-documents-rfcs-and-adrs.md).
