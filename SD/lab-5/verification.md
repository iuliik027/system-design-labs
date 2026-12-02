# Raport de verificare

OpenAPI a fost generat efectiv cu `python generate_openapi.py`. TestClient a confirmat: filtrul NASDAQ returnează un element, NYSE returnează o listă goală, limit=0 returnează 400, lipsa tokenului returnează 401, PUT returnează 200, alt proprietar nu vede elementul, DELETE returnează 204. Ruta Swagger UI /docs returnează 200. Acestea sunt teste ale stubului, nu ale unei baze de date reale.

Verificarea vizuală într-un browser nu a fost efectuată. Pentru finalizare: pornește uvicorn, deschide /docs, compară cele nouă operații cu inventarul, inspectează exemplele normal/empty pentru GET /v1/stocks și răspunsul 400. Poți adăuga o captură în assets/. Diagrama ER nu a fost randată efectiv.
