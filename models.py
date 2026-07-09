from __future__ import annotations

from decimal import Decimal
from typing import Optional

from sqlalchemy import ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)


class Endereco(Base):
    __tablename__ = "enderecos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    cidade: Mapped[str] = mapped_column(String(100), nullable=False)
    bairro: Mapped[str] = mapped_column(String(100), nullable=False)
    rua: Mapped[str] = mapped_column(String(120), nullable=False)
    numero: Mapped[str] = mapped_column(String(20), nullable=False)
    referencia: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)

    clientes: Mapped[list[Cliente]] = relationship(back_populates="endereco")


class Cliente(Base):
    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    codigo_cliente: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)

    endereco_id: Mapped[int] = mapped_column(ForeignKey("enderecos.id"), nullable=False)
    endereco: Mapped[Endereco] = relationship(back_populates="clientes")

    pedidos: Mapped[list[Pedido]] = relationship(back_populates="cliente", cascade="all, delete-orphan")

    def apresentar(self) -> None:
        print(f"Boa noite, meu nome é {self.nome}, eu gostaria de fazer um pedido.")


class Item(Base):
    __tablename__ = "itens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    valor: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    codigo: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)

    # Pode ser: "lanche" ou "bebida"
    categoria: Mapped[str] = mapped_column(String(20), nullable=False)

    # Campos usados por lanche
    tipo: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)       # Simples, Duplo, Triplo
    adicional: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Campo usado por bebida
    tipo_ml: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    pedido_itens: Mapped[list[PedidoItem]] = relationship(back_populates="item")

    ACRESCIMO_POR_TIPO = {
        "Simples": Decimal("0.00"),
        "Duplo": Decimal("4.00"),
        "Triplo": Decimal("6.00"),
    }
    LIMITE_ML_PARA_ACRESCIMO = 500
    ACRESCIMO_VOLUME_GRANDE = Decimal("2.00")

    def calcular_preco_total(self) -> Decimal:
        if self.categoria == "lanche":
            if self.tipo not in self.ACRESCIMO_POR_TIPO:
                raise ValueError(f"Tipo de lanche inválido: {self.tipo!r}")
            return self.valor + self.ACRESCIMO_POR_TIPO[self.tipo]

        if self.categoria == "bebida":
            if self.tipo_ml and self.tipo_ml > self.LIMITE_ML_PARA_ACRESCIMO:
                return self.valor + self.ACRESCIMO_VOLUME_GRANDE
            return self.valor

        return self.valor


class Pedido(Base):
    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    codigo_pedido: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Aberto")

    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id"), nullable=False)
    cliente: Mapped[Cliente] = relationship(back_populates="pedidos")

    itens: Mapped[list[PedidoItem]] = relationship(back_populates="pedido", cascade="all, delete-orphan")

    def adicionar_item(self, item: Item, quantidade: int = 1) -> None:
        self.itens.append(PedidoItem(item=item, quantidade=quantidade))

    def calcular_total_pedido(self) -> Decimal:
        return sum((pedido_item.calcular_subtotal_pedido() for pedido_item in self.itens), Decimal("0.00"))

    def pedir(self) -> None:
        self.status = "Confirmado"


class PedidoItem(Base):
    __tablename__ = "pedido_itens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    quantidade: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id"), nullable=False)
    item_id: Mapped[int] = mapped_column(ForeignKey("itens.id"), nullable=False)

    pedido: Mapped[Pedido] = relationship(back_populates="itens")
    item: Mapped[Item] = relationship(back_populates="pedido_itens")

    def calcular_subtotal_pedido(self) -> Decimal:
        return self.item.calcular_preco_total() * self.quantidade


class Funcionario(Base):
    __tablename__ = "funcionarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    funcao: Mapped[str] = mapped_column(String(100), nullable=False)
    contrato: Mapped[str] = mapped_column(String(30), nullable=False)
    nivel_acesso: Mapped[int] = mapped_column(Integer, nullable=False)

    setor: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    turno: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    numero_entregas: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    saldo: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=Decimal("0.00"))
    orcamento_brinde: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2), nullable=True)
    percentual_investido: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)
    senha_hash: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    def finalizar_entrega(self) -> None:
        self.saldo = (self.saldo or Decimal("0.00")) + Decimal("5.00")
        self.numero_entregas = (self.numero_entregas or 0) + 1
