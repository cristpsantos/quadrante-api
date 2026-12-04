
from fastapi import FastAPI

from app.routers import (pessoas, 
                         vinculos_conjugais, 
                         encontros, 
                         equipes,
                         equipes_encontros,
                         inscricoes,
                         alocacoes_equipes,
                         coordenacoes_equipes
                         
                         )

app = FastAPI(title="API QUADRANTE")

app.include_router(pessoas.router)
app.include_router(vinculos_conjugais.router)
app.include_router(encontros.router)
app.include_router(equipes.router)
app.include_router(equipes_encontros.router)
app.include_router(inscricoes.router)
app.include_router(alocacoes_equipes.router)
app.include_router(coordenacoes_equipes.router)

@app.get("/")
def inicio():
    return {"mensagem": "API QUADRANTE funcionando!"}

