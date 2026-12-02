from datetime import date, datetime
from typing import Literal
from fastapi import FastAPI, Depends, HTTPException, Query, Path, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(title='Personal Investment Dashboard', version='1.0.0', description='STUB: date fictive, fara baza de date sau autentificare de productie.')
bearer = HTTPBearer(auto_error=False)
class ErrorDetail(BaseModel):
    code: str
    message: str
class Error(BaseModel):
    error: ErrorDetail
class Stock(BaseModel):
    stockId: str
    symbol: str
    name: str
    exchange: Literal['NASDAQ','NYSE']
    currency: Literal['USD']
    sector: str | None
    active: bool
class Price(BaseModel):
    stockId: str
    price: str | None
    currency: Literal['USD']
    providerTime: datetime | None
    freshness: Literal['delayed','extraDelayed','closed','unavailable']
class Point(BaseModel):
    sessionDate: date
    close: str
    providerTime: datetime
class History(BaseModel):
    items: list[Point]
    nextPage: int | None
    complete: bool
class StockPage(BaseModel):
    items: list[Stock]
    nextPage: int | None
class Trend(BaseModel):
    stock: Stock
    changePercent: str
class TrendPage(BaseModel):
    items: list[Trend]
    nextPage: int | None
class Overview(BaseModel):
    activeCount: int
    availablePriceCount: int
    asOf: datetime
class WatchItem(BaseModel):
    stockId: str
    addedAt: datetime
class WatchPage(BaseModel):
    items: list[WatchItem]
    nextPage: int | None

S={'stockId':'NASDAQ:AAPL','symbol':'AAPL','name':'Apple Inc.','exchange':'NASDAQ','currency':'USD','sector':'Technology','active':True}
P={'stockId':S['stockId'],'price':'195.42','currency':'USD','providerTime':'2026-12-02T14:45:00Z','freshness':'delayed'}
H={'items':[{'sessionDate':'2026-12-01','close':'194.18','providerTime':'2026-12-01T21:00:00Z'}],'nextPage':None,'complete':True}
W={'stockId':S['stockId'],'addedAt':'2026-12-02T15:00:00Z'}
EMPTY={'items':[],'nextPage':None}
WATCH={} # STUB ONLY: not durable, not shared between processes

def err(code,status):
    raise HTTPException(status, detail={'code':code,'message':code.replace('_',' ')})
@app.exception_handler(HTTPException)
async def http_error(request, exc):
    return JSONResponse(status_code=exc.status_code, content={'error':exc.detail if isinstance(exc.detail,dict) else {'code':'http_error','message':str(exc.detail)}},headers=exc.headers)
@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return JSONResponse(status_code=400,content={'error':{'code':'invalid_input','message':'Invalid request parameters'}})
def identity(c: HTTPAuthorizationCredentials | None=Depends(bearer)):
    if not c or c.credentials not in ('demo-alice','demo-bob'): err('authentication_required',401)
    return c.credentials

def responses(example=None, empty=False):
    r={s:{'model':Error,'content':{'application/json':{'example':{'error':{'code':c,'message':c.replace('_',' ')}}}}} for s,c in [(400,'invalid_input'),(401,'authentication_required'),(404,'not_found'),(429,'rate_limited'),(503,'service_unavailable')]}
    r[429]['headers']={'Retry-After':{'schema':{'type':'integer'},'description':'Seconds to wait'}}
    if example is not None:
        examples={'normal':{'value':example}}
        if empty: examples['empty']={'value':EMPTY}
        r[200]={'content':{'application/json':{'examples':examples}}}
    return r

def stock(stockId):
    if stockId!=S['stockId']: err('not_found',404)
    return S

def paged(items, page, limit):
    start=(page-1)*limit
    return {'items':items[start:start+limit],'nextPage':page+1 if start+limit<len(items) else None}

@app.get('/v1/market/overview',response_model=Overview,responses=responses({'activeCount':1,'availablePriceCount':1,'asOf':'2026-12-02T15:00:00Z'}))
def overview(owner=Depends(identity)):
    return {'activeCount':1,'availablePriceCount':1,'asOf':'2026-12-02T15:00:00Z'}
@app.get('/v1/stocks',response_model=StockPage,responses=responses({'items':[S],'nextPage':None},True))
def stocks(q:str|None=Query(None,min_length=1,max_length=80),exchange:Literal['NASDAQ','NYSE']|None=None,sector:str|None=Query(None,min_length=1,max_length=80),active:bool=True,page:int=Query(1,ge=1,le=10000),limit:int=Query(20,ge=1,le=100),owner=Depends(identity)):
    match=(not q or q.lower() in (S['name']+' '+S['symbol']).lower()) and (not exchange or exchange==S['exchange']) and (not sector or sector==S['sector']) and active==S['active']
    return paged([S] if match else [],page,limit)
@app.get('/v1/stocks/trending',response_model=TrendPage,responses=responses({'items':[{'stock':S,'changePercent':'0.64'}],'nextPage':None},True))
def trending(page:int=Query(1,ge=1,le=10000),limit:int=Query(20,ge=1,le=100),owner=Depends(identity)):
    return paged([{'stock':S,'changePercent':'0.64'}],page,limit)
@app.get('/v1/stocks/{stockId}',response_model=Stock,responses=responses(S))
def detail(stockId:str=Path(pattern=r'^(NASDAQ|NYSE):[A-Z0-9.-]{1,16}$'),owner=Depends(identity)):
    return stock(stockId)
@app.get('/v1/stocks/{stockId}/price',response_model=Price,responses=responses(P))
def price(stockId:str=Path(pattern=r'^(NASDAQ|NYSE):[A-Z0-9.-]{1,16}$'),owner=Depends(identity)):
    stock(stockId); return P # frozen demo clock 2026-12-02 15:00Z
@app.get('/v1/stocks/{stockId}/history',response_model=History,responses=responses(H))
def history(start:date,end:date,stockId:str=Path(pattern=r'^(NASDAQ|NYSE):[A-Z0-9.-]{1,16}$'),page:int=Query(1,ge=1,le=10000),limit:int=Query(20,ge=1,le=100),owner=Depends(identity)):
    stock(stockId)
    if not date(2025,12,2)<=start<=end<=date(2026,12,1): err('invalid_interval',400)
    # fixture has only one confirmed session; other intervals are incomplete
    return {**paged(H['items'] if start<=date(2026,12,1)<=end else [],page,limit),'complete':start==end==date(2026,12,1)}
@app.get('/v1/watchlist',response_model=WatchPage,responses=responses({'items':[W],'nextPage':None},True))
def watchlist(page:int=Query(1,ge=1,le=10000),limit:int=Query(20,ge=1,le=100),owner=Depends(identity)):
    return paged(sorted(WATCH.get(owner,{}).values(),key=lambda x:x['stockId']),page,limit)
@app.put('/v1/watchlist/items/{stockId}',response_model=WatchItem,responses=responses(W))
def add(stockId:str=Path(pattern=r'^(NASDAQ|NYSE):[A-Z0-9.-]{1,16}$'),owner=Depends(identity)):
    stock(stockId); return WATCH.setdefault(owner,{}).setdefault(stockId,W.copy())
@app.delete('/v1/watchlist/items/{stockId}',status_code=204,response_class=Response,responses=responses())
def remove(stockId:str=Path(pattern=r'^(NASDAQ|NYSE):[A-Z0-9.-]{1,16}$'),owner=Depends(identity)):
    WATCH.setdefault(owner,{}).pop(stockId,None); return Response(status_code=204)

# Validation returns 400, so remove FastAPI's automatically generated 422 contract.
original=app.openapi
def schema():
    doc=original()
    for path in doc['paths'].values():
        for op in path.values(): op['responses'].pop('422',None)
    return doc
app.openapi=schema
