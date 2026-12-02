
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import aliased
from sqlalchemy import or_

from app.schemas import PessoaCreate, PessoaResponse, PessoaUpdate

from app.database import get_db
from app.models import Pessoa, VinculoConjugal, Encontro

from app.schemas import (
    PessoaCreate,
    PessoaResponse,
    VinculoConjugalCreate,
    VinculoConjugalResponse,
    VinculoConjugalDetalheResponse,
    VinculoConjugalEncerrar,
    EncontroCreate,
    EncontroResponse,
    EncontroUpdate
)
app = FastAPI(title="API QUADRANTE")


@app.get("/")
def inicio():
    return {"mensagem": "API QUADRANTE funcionando!"}


@app.post("/pessoas", response_model=PessoaResponse, status_code=201)
def cadastrar_pessoa(
    pessoa: PessoaCreate,
    db: Session = Depends(get_db)
):
    nova_pessoa = Pessoa(**pessoa.model_dump())

    try:
        db.add(nova_pessoa)
        db.commit()
        db.refresh(nova_pessoa)

        return nova_pessoa

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Este CPF já está cadastrado."
        )


@app.get("/pessoas/{cpf}", response_model=PessoaResponse)
def consultar_pessoa(cpf: str, db: Session = Depends(get_db)):

    pessoa = db.query(Pessoa).filter(Pessoa.cpf == cpf).first()

    if pessoa is None:
        raise HTTPException(
            status_code=404,
            detail="Pessoa não encontrada."
        )

    return pessoa


@app.get("/pessoas", response_model=list[PessoaResponse])
def listar_pessoas(db: Session = Depends(get_db)):

    pessoas = db.query(Pessoa).order_by(Pessoa.nome_completo).all()

    return pessoas

@app.patch("/pessoas/{cpf}", response_model=PessoaResponse)
def atualizar_pessoa(
    cpf: str,
    dados: PessoaUpdate,
    db: Session = Depends(get_db)
):
    pessoa = db.query(Pessoa).filter(Pessoa.cpf == cpf).first()

    if pessoa is None:
        raise HTTPException(
            status_code=404,
            detail="Pessoa não encontrada."
        )

    dados_atualizacao = dados.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        raise HTTPException(
            status_code=400,
            detail="Informe pelo menos um campo para atualizar."
        )

    for campo, valor in dados_atualizacao.items():
        setattr(pessoa, campo, valor)

    try:
        db.commit()
        db.refresh(pessoa)
        return pessoa

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível atualizar. Verifique se o CPF já está cadastrado."
        )

@app.delete("/pessoas/{cpf}")
def excluir_pessoa(cpf: str, db: Session = Depends(get_db)):

    pessoa = db.query(Pessoa).filter(Pessoa.cpf == cpf).first()

    if pessoa is None:
        raise HTTPException(
            status_code=404,
            detail="Pessoa não encontrada."
        )

    try:
        db.delete(pessoa)
        db.commit()

        return {
            "mensagem": "Pessoa excluída com sucesso."
        }

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir esta pessoa porque existem vínculos associados."
        )


@app.post(
    "/vinculos-conjugais",
    response_model=VinculoConjugalResponse,
    status_code=201
)
def cadastrar_vinculo(
    dados: VinculoConjugalCreate,
    db: Session = Depends(get_db)
):
    # Verifica se as duas pessoas são diferentes
    if dados.pessoa_feminina_id == dados.pessoa_masculina_id:
        raise HTTPException(
            status_code=400,
            detail="As pessoas do vínculo devem ser diferentes."
        )

    # Busca a pessoa feminina
    pessoa_feminina = db.query(Pessoa).filter(
        Pessoa.id == dados.pessoa_feminina_id
    ).first()

    # Busca a pessoa masculina
    pessoa_masculina = db.query(Pessoa).filter(
        Pessoa.id == dados.pessoa_masculina_id
    ).first()

    # Verifica se ambas existem
    if pessoa_feminina is None or pessoa_masculina is None:
        raise HTTPException(
            status_code=404,
            detail="Uma ou ambas as pessoas não foram encontradas."
        )

    # Cria o objeto do vínculo
    novo_vinculo = VinculoConjugal(**dados.model_dump())

    try:
        db.add(novo_vinculo)
        db.commit()
        db.refresh(novo_vinculo)
        return novo_vinculo

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível cadastrar o vínculo. Verifique se alguma pessoa já possui outro vínculo ativo."
        )

@app.get(
    "/vinculos-conjugais/{vinculo_id}",
    response_model=VinculoConjugalDetalheResponse
)
def consultar_vinculo(
    vinculo_id: int,
    db: Session = Depends(get_db)
):
    pessoa_feminina = aliased(Pessoa)
    pessoa_masculina = aliased(Pessoa)

    resultado = (
        db.query(
            VinculoConjugal.id,
            VinculoConjugal.pessoa_feminina_id,
            pessoa_feminina.nome_completo.label("nome_feminino"),
            VinculoConjugal.pessoa_masculina_id,
            pessoa_masculina.nome_completo.label("nome_masculino"),
            VinculoConjugal.data_casamento,
            VinculoConjugal.ativo
        )
        .join(
            pessoa_feminina,
            pessoa_feminina.id == VinculoConjugal.pessoa_feminina_id
        )
        .join(
            pessoa_masculina,
            pessoa_masculina.id == VinculoConjugal.pessoa_masculina_id
        )
        .filter(VinculoConjugal.id == vinculo_id)
        .first()
    )

    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail="Vínculo conjugal não encontrado."
        )

    return dict(resultado._mapping)

@app.get(
    "/vinculos-conjugais/por-cpf/{cpf}",
    response_model=VinculoConjugalDetalheResponse
)
def consultar_vinculo_por_cpf(
    cpf: str,
    db: Session = Depends(get_db)
):
    pessoa_feminina = aliased(Pessoa)
    pessoa_masculina = aliased(Pessoa)

    resultado = (
        db.query(
            VinculoConjugal.id,
            VinculoConjugal.pessoa_feminina_id,
            pessoa_feminina.nome_completo.label("nome_feminino"),
            VinculoConjugal.pessoa_masculina_id,
            pessoa_masculina.nome_completo.label("nome_masculino"),
            VinculoConjugal.data_casamento,
            VinculoConjugal.ativo
        )
        .join(
            pessoa_feminina,
            pessoa_feminina.id == VinculoConjugal.pessoa_feminina_id
        )
        .join(
            pessoa_masculina,
            pessoa_masculina.id == VinculoConjugal.pessoa_masculina_id
        )
        .filter(
            or_(
                pessoa_feminina.cpf == cpf,
                pessoa_masculina.cpf == cpf
            )
        )
        .first()
    )

    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail="Vínculo conjugal não encontrado."
        )

    return dict(resultado._mapping)

@app.get(
    "/vinculos-conjugais",
    response_model=list[VinculoConjugalDetalheResponse]
)
def listar_vinculos(db: Session = Depends(get_db)):

    pessoa_feminina = aliased(Pessoa)
    pessoa_masculina = aliased(Pessoa)

    resultados = (
        db.query(
            VinculoConjugal.id,
            VinculoConjugal.pessoa_feminina_id,
            pessoa_feminina.nome_completo.label("nome_feminino"),
            VinculoConjugal.pessoa_masculina_id,
            pessoa_masculina.nome_completo.label("nome_masculino"),
            VinculoConjugal.data_casamento,
            VinculoConjugal.ativo
        )
        .join(
            pessoa_feminina,
            pessoa_feminina.id == VinculoConjugal.pessoa_feminina_id
        )
        .join(
            pessoa_masculina,
            pessoa_masculina.id == VinculoConjugal.pessoa_masculina_id
        )
        .order_by(VinculoConjugal.id)
        .all()
    )

    return [dict(resultado._mapping) for resultado in resultados]

@app.patch("/vinculos-conjugais/{vinculo_id}/encerrar")
def encerrar_vinculo(
    vinculo_id: int,
    dados: VinculoConjugalEncerrar,
    db: Session = Depends(get_db)
):
    vinculo = db.query(VinculoConjugal).filter(
        VinculoConjugal.id == vinculo_id
    ).first()

    if vinculo is None:
        raise HTTPException(
            status_code=404,
            detail="Vínculo conjugal não encontrado."
        )

    if not vinculo.ativo:
        raise HTTPException(
            status_code=409,
            detail="Este vínculo conjugal já está encerrado."
        )

    vinculo.ativo = False
    vinculo.data_fim = dados.data_fim

    try:
        db.commit()
        db.refresh(vinculo)
        return {
            "mensagem": "Vínculo conjugal encerrado com sucesso.",
            "vinculo": vinculo
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível encerrar o vínculo conjugal."
        )

@app.post("/encontros", response_model=EncontroResponse, status_code=201)
def criar_encontro(
    dados: EncontroCreate,
    db: Session = Depends(get_db)
):
    encontro = Encontro(
        nome=dados.nome,
        numero_edicao=dados.numero_edicao,
        ano=dados.ano
    )

    db.add(encontro)

    try:
        db.commit()
        db.refresh(encontro)
        return encontro

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Já existe um encontro com esse número de edição e ano."
        )


@app.get("/encontros", response_model=list[EncontroResponse])
def listar_encontros(db: Session = Depends(get_db)):
    encontros = db.query(Encontro).order_by(
        Encontro.ano.desc()
    ).all()

    return encontros


@app.get("/encontros/{encontro_id}", response_model=EncontroResponse)
def consultar_encontro(
    encontro_id: int,
    db: Session = Depends(get_db)
):
    encontro = db.query(Encontro).filter(
        Encontro.id == encontro_id
    ).first()

    if encontro is None:
        raise HTTPException(
            status_code=404,
            detail="Encontro não encontrado."
        )

    return encontro


@app.patch("/encontros/{encontro_id}", response_model=EncontroResponse)
def atualizar_encontro(
    encontro_id: int,
    dados: EncontroUpdate,
    db: Session = Depends(get_db)
):
    encontro = db.query(Encontro).filter(
        Encontro.id == encontro_id
    ).first()

    if encontro is None:
        raise HTTPException(
            status_code=404,
            detail="Encontro não encontrado."
        )

    atualizacoes = dados.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    for campo, valor in atualizacoes.items():
        setattr(encontro, campo, valor)

    try:
        db.commit()
        db.refresh(encontro)
        return encontro

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Já existe um encontro com esse número de edição e ano."
        )


@app.delete("/encontros/{encontro_id}")
def excluir_encontro(
    encontro_id: int,
    db: Session = Depends(get_db)
):
    encontro = db.query(Encontro).filter(
        Encontro.id == encontro_id
    ).first()

    if encontro is None:
        raise HTTPException(
            status_code=404,
            detail="Encontro não encontrado."
        )

    try:
        db.delete(encontro)
        db.commit()

        return {
            "mensagem": "Encontro excluído com sucesso."
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir este encontro porque existem registros vinculados a ele."
        )


