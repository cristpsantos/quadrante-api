
from sqlalchemy import (
    BigInteger,
    String,
    Date,
    DateTime,
    Identity,
    Boolean,
    ForeignKey,
    Integer,
    func
)

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# Classe base para os modelos do projeto
class Base(DeclarativeBase):
    pass


# Modelo que representa a tabela pessoas
class Pessoa(Base):
    __tablename__ = "pessoas"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    cpf: Mapped[str] = mapped_column(
        String(11),
        unique=True,
        nullable=False
    )

    nome_completo: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    nome_cracha: Mapped[str] = mapped_column(
        String(80),
        nullable=False
    )

    sexo: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    data_nascimento: Mapped[Date] = mapped_column(
        Date,
        nullable=False
    )

    celular: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    profissao: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp()
    )

    updated_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp()
    )

class VinculoConjugal(Base):
    __tablename__ = "vinculos_conjugais"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    pessoa_feminina_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("pessoas.id"),
        nullable=False
    )

    pessoa_masculina_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("pessoas.id"),
        nullable=False
    )

    data_casamento: Mapped[Date | None] = mapped_column(
        Date,
        nullable=True
    )

    ativo: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default="true"
    )

    data_fim: Mapped[Date | None] = mapped_column(
        Date,
        nullable=True
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp()
    )

    updated_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp()
    )


class Encontro(Base):
    __tablename__ = "encontros"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    nome: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    numero_edicao: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    ano: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    inscricoes_abertas: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default="false"
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp()
    )

    updated_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp()
    )


class Equipe(Base):
    __tablename__ = "equipes"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    ativo: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default="true"
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp()
    )

    updated_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp()
    )


