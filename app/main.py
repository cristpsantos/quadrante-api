
from fastapi import FastAPI

from app.routers import (pessoas, 
                         vinculos_conjugais, 
                         encontros, 
                         equipes)

app = FastAPI(title="API QUADRANTE")

app.include_router(pessoas.router)
app.include_router(vinculos_conjugais.router)
app.include_router(encontros.router)
app.include_router(equipes.router)

@app.get("/")
def inicio():
    return {"mensagem": "API QUADRANTE funcionando!"}

