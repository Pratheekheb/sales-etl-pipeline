from fastapi import FastAPI
from api import api_etl,reports_api
from fastapi.middleware.cors import CORSMiddleware
app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"], #only frontend running on live srver VSCode can call the backend 
    allow_credentials=True, #allows sending cookies/headers if needed
    allow_methods=["*"], # all methods get/put/post/delete are allowed
    allow_headers=["*"] #any req header are allowed 

#its like telling my backend should trust the request coming from my frontend 

)
app.include_router(api_etl.router,prefix="/etl",tags=["ETL"])
app.include_router(reports_api.router,prefix="/reports",tags=["Reports"])
