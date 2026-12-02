from datetime import date
from pydantic import BaseModel, Field
from datetime import datetime
from pydantic import ConfigDict
from sqlalchemy.orm import aliased


class PessoaCreate(BaseModel):
    cpf: str = Field(min_length=11, max_length=11)
    nome_completo: str = Field(min_length=3, max_length=150)
    nome_cracha: str = Field(min_length=2, max_length=80)
    sexo: str
    data_nascimento: date
    celular: str = Field(min_length=10, max_length=20)
    profissao: str = Field(min_length=2, max_length=100)

class PessoaResponse(BaseModel):
    id: int
    cpf: str
    nome_completo: str
    nome_cracha: str
    sexo: str
    data_nascimento: date
    celular: str
    profissao: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PessoaUpdate(BaseModel):
    cpf: str | None = Field(default=None, min_length=11, max_length=11)
    nome_completo: str | None = Field(default=None, min_length=3, max_length=150)
    nome_cracha: str | None = Field(default=None, min_length=2, max_length=80)
    sexo: str | None = None
    data_nascimento: date | None = None
    celular: str | None = Field(default=None, min_length=10, max_length=20)
    profissao: str | None = Field(default=None, min_length=2, max_length=100)

class VinculoConjugalCreate(BaseModel):
    pessoa_feminina_id: int
    pessoa_masculina_id: int
    data_casamento: date | None = None

class VinculoConjugalResponse(BaseModel):
    id: int
    pessoa_feminina_id: int
    pessoa_masculina_id: int
    data_casamento: date | None
    ativo: bool
    data_fim: date | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class VinculoConjugalDetalheResponse(BaseModel):
    id: int
    pessoa_feminina_id: int
    nome_feminino: str
    pessoa_masculina_id: int
    nome_masculino: str
    data_casamento: date | None
    ativo: bool

    model_config = ConfigDict(from_attributes=True)

class VinculoConjugalEncerrar(BaseModel):
    data_fim: date


class EncontroCreate(BaseModel):
    nome: str = Field(min_length=3, max_length=150)
    numero_edicao: int = Field(gt=0)
    ano: int = Field(gt=2000)


class EncontroUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=3, max_length=150)
    numero_edicao: int | None = Field(default=None, gt=0)
    ano: int | None = Field(default=None, gt=2000)


class EncontroResponse(BaseModel):
    id: int
    nome: str
    numero_edicao: int
    ano: int
    inscricoes_abertas: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EquipeCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=100)


class EquipeUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=100)
    ativo: bool | None = None


class EquipeResponse(BaseModel):
    id: int
    nome: str
    ativo: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
