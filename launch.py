"""Local scenario API. No external data required."""
import os
from pathlib import Path
import sqlite3
import numpy as np
from fastapi import FastAPI,Request
from fastapi.responses import FileResponse,JSONResponse
from pydantic import BaseModel,ConfigDict,Field,ValidationError
from settings import load,save
from engine import analyze

class Inputs(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True,allow_inf_nan=False)
    seed:int=Field(15,ge=0,le=99999)
    noise:int=Field(10,ge=0,le=25)
    trim:int=Field(2,ge=0,le=5)

class Order(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True)
    revision:int=Field(ge=0)
    inputs:Inputs

def results(args):
    return analyze(**args.model_dump())

def create(port,path):
    app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
    host=f"127.0.0.1:{port}"
    def error(code):
        return JSONResponse({"error":"Request unavailable"},status_code=code)
    @app.middleware("http")
    async def guard(req:Request,call):
        if req.headers.get("host")!=host or req.headers.get("origin","http://"+host)!="http://"+host:
            return error(403)
        if req.method=="POST":
            if req.headers.get("x-lab")!="synthetic" or req.headers.get("content-type")!="application/json":
                return error(403)
            size=req.headers.get("content-length","")
            if not size.isdigit() or len(size)>5 or int(size)>4096 or "transfer-encoding" in req.headers:
                return error(413)
        try:
            response=await call(req)
        except Exception:
            return error(503)
        response.headers.update({"Cache-Control":"no-store","Referrer-Policy":"no-referrer",
        "X-Content-Type-Options":"nosniff","Content-Security-Policy":"default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"})
        return response
    @app.exception_handler(Exception)
    async def unknown(req,exc):
        return error(503)
    @app.get("/")
    def index():
        return FileResponse("ui/index.html")
    @app.get("/app.js")
    def bundle():
        return FileResponse(".runtime/app.js",media_type="text/javascript")
    @app.get("/app.css")
    def css():
        return FileResponse("ui/app.css",media_type="text/css")
    @app.get("/_stcore/health")
    def health():
        return {"ready":True}
    @app.get("/snapshot")
    def snapshot():
        revision,prefs=load(path,Inputs().model_dump())
        args=Inputs(**prefs)
        return dict(revision=revision,inputs=args.model_dump(),result=results(args))
    @app.post("/{action}")
    async def action(action:str,req:Request):
        if action not in ("price","save"):
            return error(404)
        try:
            order=Order.model_validate_json(await req.body())
            outcome=results(order.inputs)
        except (ValidationError,ValueError,ArithmeticError):
            return error(422)
        revision=order.revision
        if action=="save":
            try:
                revision=save(path,revision,order.inputs.model_dump())
            except ValueError:
                return error(409)
            except sqlite3.Error:
                return error(503)
        return dict(revision=revision,result=outcome,inputs=order.inputs.model_dump())
    return app

if __name__=="__main__":
    import uvicorn
    test=os.environ.get("LAB_BROWSER")=="1"
    port=int(os.environ["LAB_PORT"]) if test else 8815
    db=Path(".runtime")/(f"test-{port}.db" if test else "scenario.db")
    if test: (db.parent/f"pid-{port}").write_text(str(os.getpid()),encoding="ascii")
    uvicorn.run(create(port,db),host="127.0.0.1",port=port,access_log=False,log_level="warning")
