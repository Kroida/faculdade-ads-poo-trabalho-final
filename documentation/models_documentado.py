"""
Modelos ORM — Sistema de Lanchonete com SQLAlchemy
==================================================

Este arquivo define as classes que representam as tabelas do banco de dados.

No SQLAlchemy ORM, cada classe geralmente representa uma tabela.
Cada atributo mapeado representa uma coluna ou um relacionamento.

Responsabilidades principais:
- Declarar a classe Base usada pelo ORM.
- Definir as tabelas: usuarios, enderecos, clientes, itens, pedidos,
  pedido_itens e funcionarios.
- Configurar chaves primárias, chaves estrangeiras e relacionamentos.
- Implementar pequenas regras de negócio dentro das entidades.

Este arquivo é usado pelo main.py e pelo database.py de forma indireta:

    from models import Base, Cliente, Endereco, Funcionario, Item, Pedido, PedidoItem

Resumo dos relacionamentos principais:
- Endereco 1:N Cliente
- Cliente 1:N Pedido
- Pedido N:N Item por meio da tabela associativa PedidoItem
- Pedido 1:N PedidoItem
- Item 1:N PedidoItem
"""

# Permite usar nomes de classes em anotações antes que elas sejam declaradas.
#
# Exemplo:
# A classe Endereco usa list[Cliente] antes da classe Cliente aparecer no
# arquivo. Com esta importação, isso funciona melhor em versões modernas
# do Python.
from __future__ import annotations

# Decimal é usado para valores monetários.
# Ele evita problemas de precisão comuns com float.
#
# Exemplo clássico:
#     0.1 + 0.2
# com float pode gerar algo como 0.30000000000000004.
from decimal import Decimal

# Optional indica que um campo pode receber um valor ou None.
#
# Exemplo:
#     Optional[str]
# significa:
#     str | None
from typing import Optional

# ForeignKey cria uma chave estrangeira entre tabelas.
# Integer, Numeric e String definem tipos de coluna no banco.
from sqlalchemy import ForeignKey, Integer, Numeric, String

# DeclarativeBase é a base para criar modelos ORM.
# Mapped e mapped_column fazem o mapeamento tipado das colunas.
# relationship define vínculos entre classes/tabelas.
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


# ---------------------------------------------------------------------------
# BASE DO ORM
# ---------------------------------------------------------------------------

class Base(DeclarativeBase):
    """
    Classe base de todos os modelos ORM.

    Toda classe que herda de Base passa a ser conhecida pelo SQLAlchemy
    como uma tabela mapeada.

    No main.py, quando chamamos:

        Base.metadata.create_all(bind=engine)

    o SQLAlchemy olha para todas as classes que herdam de Base e cria
    as tabelas correspondentes no banco, caso ainda não existam.
    """
    pass


# ---------------------------------------------------------------------------
# USUÁRIO
# ---------------------------------------------------------------------------

class Usuario(Base):
    """
    Representa a tabela 'usuarios'.

    Esta classe está no projeto como exemplo de entidade simples:
    possui id, nome e email.

    No fluxo atual do sistema de lanchonete, ela não é usada diretamente
    pelo menu principal, mas continua sendo uma tabela válida do ORM.
    """

    # Nome real da tabela no banco de dados.
    __tablename__ = "usuarios"

    # Chave primária da tabela.
    #
    # primary_key=True indica que este campo identifica unicamente cada linha.
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    # Nome do usuário.
    #
    # nullable=False significa que o banco não aceita valor nulo nesta coluna.
    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # Email do usuário.
    #
    # unique=True impede que dois usuários tenham o mesmo email.
    email: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
    )


# ---------------------------------------------------------------------------
# ENDEREÇO
# ---------------------------------------------------------------------------

class Endereco(Base):
    """
    Representa a tabela 'enderecos'.

    Um endereço pode estar associado a um ou mais clientes.

    Relacionamento:
        Endereco 1:N Cliente

    Ou seja:
        um Endereco pode ter vários Clientes;
        cada Cliente aponta para um Endereco.
    """

    __tablename__ = "enderecos"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    cidade: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    bairro: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    rua: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    # Número é string porque pode conter valores como:
    # "123", "45A", "s/n", "Bloco B".
    numero: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # Campo opcional.
    # nullable=True permite que o banco aceite NULL.
    referencia: Mapped[Optional[str]] = mapped_column(
        String(200),
        nullable=True,
    )

    # Relacionamento reverso com Cliente.
    #
    # back_populates="endereco" conecta este relacionamento ao atributo
    # endereco da classe Cliente.
    #
    # Na prática:
    #     endereco.clientes
    # retorna a lista de clientes ligados a esse endereço.
    clientes: Mapped[list[Cliente]] = relationship(
        back_populates="endereco",
    )


# ---------------------------------------------------------------------------
# CLIENTE
# ---------------------------------------------------------------------------

class Cliente(Base):
    """
    Representa a tabela 'clientes'.

    Cada cliente possui:
    - dados próprios, como nome e código;
    - um endereço;
    - uma lista de pedidos.

    Relacionamentos:
        Cliente N:1 Endereco
        Cliente 1:N Pedido
    """

    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # Código único do cliente, como CLI001.
    #
    # unique=True evita dois clientes com o mesmo código.
    codigo_cliente: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        unique=True,
    )

    # Chave estrangeira apontando para enderecos.id.
    #
    # Este campo guarda no banco o ID do endereço associado ao cliente.
    endereco_id: Mapped[int] = mapped_column(
        ForeignKey("enderecos.id"),
        nullable=False,
    )

    # Relacionamento ORM com a classe Endereco.
    #
    # Permite acessar:
    #     cliente.endereco
    #
    # em vez de trabalhar manualmente com endereco_id.
    endereco: Mapped[Endereco] = relationship(
        back_populates="clientes",
    )

    # Lista de pedidos feitos pelo cliente.
    #
    # cascade="all, delete-orphan" significa:
    # - operações feitas no cliente podem ser propagadas aos pedidos;
    # - pedidos órfãos, sem cliente associado, podem ser deletados.
    pedidos: Mapped[list[Pedido]] = relationship(
        back_populates="cliente",
        cascade="all, delete-orphan",
    )

    def apresentar(self) -> None:
        """
        Exibe uma frase simulando a apresentação do cliente.

        Este método é uma pequena regra/comportamento da entidade Cliente.
        Ele não altera o banco de dados.
        """
        print(
            f"Boa noite, meu nome é {self.nome}, "
            "eu gostaria de fazer um pedido."
        )


# ---------------------------------------------------------------------------
# ITEM
# ---------------------------------------------------------------------------

class Item(Base):
    """
    Representa a tabela 'itens'.

    Um item pode ser:
    - lanche;
    - bebida;
    - outro.

    Também possui regras de preço:
    - lanches podem receber acréscimo conforme o tipo;
    - bebidas acima de determinado volume recebem acréscimo;
    - outros itens usam apenas o valor base.

    Relacionamento:
        Item 1:N PedidoItem
    """

    __tablename__ = "itens"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # Numeric(10, 2) cria um número decimal com:
    # - até 10 dígitos no total;
    # - 2 casas decimais.
    #
    # Ideal para dinheiro.
    valor: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    # Código único do item, como LAN01, BEB01 etc.
    codigo: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        unique=True,
    )

    # Categoria do item.
    #
    # Exemplos esperados:
    #     "lanche"
    #     "bebida"
    #     "outro"
    categoria: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # Campo usado quando categoria == "lanche".
    #
    # Exemplos:
    #     "Simples"
    #     "Duplo"
    #     "Triplo"
    tipo: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
    )

    # Campo opcional usado para lanches com algum adicional.
    adicional: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
    )

    # Campo usado quando categoria == "bebida".
    #
    # Exemplo:
    #     350
    #     500
    #     700
    tipo_ml: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
    )

    # Relacionamento com PedidoItem.
    #
    # Um mesmo item pode aparecer em vários pedidos diferentes.
    pedido_itens: Mapped[list[PedidoItem]] = relationship(
        back_populates="item",
    )

    # Tabela de acréscimos para lanches.
    #
    # A chave representa o tipo do lanche.
    # O valor representa quanto será somado ao preço base.
    ACRESCIMO_POR_TIPO = {
        "Simples": Decimal("0.00"),
        "Duplo": Decimal("4.00"),
        "Triplo": Decimal("6.00"),
    }

    # Bebidas acima desse volume recebem acréscimo.
    LIMITE_ML_PARA_ACRESCIMO = 500

    # Valor somado ao preço de bebidas grandes.
    ACRESCIMO_VOLUME_GRANDE = Decimal("2.00")

    def calcular_preco_total(self) -> Decimal:
        """
        Calcula o preço final do item considerando sua categoria.

        Regras:
        - Se for lanche, aplica acréscimo por tipo.
        - Se for bebida acima de 500 ml, aplica acréscimo de volume.
        - Se for outro tipo de item, retorna o valor base.

        Raises:
            ValueError: Quando o item for lanche e o tipo for inválido.

        Returns:
            Decimal com o preço final do item.
        """
        if self.categoria == "lanche":
            # Garante que o tipo informado existe na tabela de acréscimos.
            if self.tipo not in self.ACRESCIMO_POR_TIPO:
                raise ValueError(
                    f"Tipo de lanche inválido: {self.tipo!r}"
                )

            return self.valor + self.ACRESCIMO_POR_TIPO[self.tipo]

        if self.categoria == "bebida":
            # Se tipo_ml existir e for maior que o limite, soma acréscimo.
            if (
                self.tipo_ml
                and self.tipo_ml > self.LIMITE_ML_PARA_ACRESCIMO
            ):
                return self.valor + self.ACRESCIMO_VOLUME_GRANDE

            return self.valor

        # Categorias genéricas não possuem acréscimos.
        return self.valor


# ---------------------------------------------------------------------------
# PEDIDO
# ---------------------------------------------------------------------------

class Pedido(Base):
    """
    Representa a tabela 'pedidos'.

    Um pedido pertence a um cliente e possui vários itens por meio
    da tabela associativa PedidoItem.

    Relacionamentos:
        Pedido N:1 Cliente
        Pedido 1:N PedidoItem
        Pedido N:N Item, indiretamente por PedidoItem
    """

    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    # Código único do pedido, como PED001.
    codigo_pedido: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        unique=True,
    )

    # Status inicial do pedido.
    #
    # default="Aberto" faz com que novos pedidos comecem como "Aberto",
    # caso nenhum status seja informado.
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="Aberto",
    )

    # Chave estrangeira para clientes.id.
    cliente_id: Mapped[int] = mapped_column(
        ForeignKey("clientes.id"),
        nullable=False,
    )

    # Objeto Cliente associado ao pedido.
    cliente: Mapped[Cliente] = relationship(
        back_populates="pedidos",
    )

    # Lista de PedidoItem relacionados a este pedido.
    #
    # PedidoItem é a tabela de ligação entre Pedido e Item.
    #
    # cascade="all, delete-orphan" permite que, ao deletar um pedido,
    # seus registros de ligação em pedido_itens também sejam removidos.
    itens: Mapped[list[PedidoItem]] = relationship(
        back_populates="pedido",
        cascade="all, delete-orphan",
    )

    def adicionar_item(
        self,
        item: Item,
        quantidade: int = 1,
    ) -> None:
        """
        Adiciona um item ao pedido.

        Em vez de colocar o Item diretamente na lista, criamos um PedidoItem,
        porque a associação precisa guardar também a quantidade.

        Args:
            item: Objeto Item escolhido.
            quantidade: Quantidade do item no pedido.
        """
        self.itens.append(
            PedidoItem(
                item=item,
                quantidade=quantidade,
            )
        )

    def calcular_total_pedido(self) -> Decimal:
        """
        Calcula o valor total do pedido.

        O total é a soma dos subtotais de cada PedidoItem.

        Returns:
            Decimal com o total do pedido.
        """
        return sum(
            (
                pedido_item.calcular_subtotal_pedido()
                for pedido_item in self.itens
            ),
            Decimal("0.00"),
        )

    def pedir(self) -> None:
        """
        Confirma o pedido.

        Esta é uma regra simples de mudança de estado:
        o pedido deixa de estar "Aberto" e passa para "Confirmado".
        """
        self.status = "Confirmado"


# ---------------------------------------------------------------------------
# PEDIDOITEM
# ---------------------------------------------------------------------------

class PedidoItem(Base):
    """
    Representa a tabela 'pedido_itens'.

    Esta classe é uma tabela associativa entre Pedido e Item.

    Por que ela existe?
    Porque Pedido e Item possuem uma relação muitos-para-muitos:

        um Pedido pode ter vários Itens;
        um Item pode aparecer em vários Pedidos.

    Além disso, a associação precisa guardar a quantidade.
    Por isso não usamos apenas uma tabela automática simples.
    """

    __tablename__ = "pedido_itens"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    quantidade: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
    )

    # Chave estrangeira para pedidos.id.
    pedido_id: Mapped[int] = mapped_column(
        ForeignKey("pedidos.id"),
        nullable=False,
    )

    # Chave estrangeira para itens.id.
    item_id: Mapped[int] = mapped_column(
        ForeignKey("itens.id"),
        nullable=False,
    )

    # Pedido dono desta linha de associação.
    pedido: Mapped[Pedido] = relationship(
        back_populates="itens",
    )

    # Item associado nesta linha.
    item: Mapped[Item] = relationship(
        back_populates="pedido_itens",
    )

    def calcular_subtotal_pedido(self) -> Decimal:
        """
        Calcula o subtotal deste item dentro de um pedido.

        Fórmula:
            preço final do item * quantidade

        Returns:
            Decimal com o subtotal.
        """
        return self.item.calcular_preco_total() * self.quantidade


# ---------------------------------------------------------------------------
# FUNCIONÁRIO
# ---------------------------------------------------------------------------

class Funcionario(Base):
    """
    Representa a tabela 'funcionarios'.

    Guarda dados dos funcionários do sistema, incluindo informações
    operacionais como função, contrato, setor, turno, entregas e saldo.

    O método finalizar_entrega() implementa uma pequena regra de negócio:
    a cada entrega finalizada, soma R$5,00 ao saldo e incrementa o número
    de entregas.
    """

    __tablename__ = "funcionarios"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    funcao: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    contrato: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    # Pode representar níveis de permissão no sistema.
    #
    # Exemplo:
    #     1 = admin
    #     5 = usuário comum
    nivel_acesso: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # Campos opcionais.
    setor: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
    )

    turno: Mapped[Optional[str]] = mapped_column(
        String(30),
        nullable=True,
    )

    numero_entregas: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    saldo: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
    )

    # Campos extras opcionais.
    #
    # Eles não são usados diretamente no menu atual, mas já ficam mapeados
    # para futuras funcionalidades do sistema.
    orcamento_brinde: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 2),
        nullable=True,
    )

    percentual_investido: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(5, 2),
        nullable=True,
    )

    # Campo preparado para guardar hash de senha, não a senha em texto puro.
    #
    # Importante:
    # em sistemas reais, nunca salve senhas diretamente.
    # Use algoritmos próprios para hash de senha, como bcrypt ou argon2.
    senha_hash: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
    )

    def finalizar_entrega(self) -> None:
        """
        Registra a finalização de uma entrega.

        Regras:
        - Soma R$5,00 ao saldo do funcionário.
        - Incrementa em 1 o número de entregas.

        O uso de "or" protege contra valores None inesperados,
        embora as colunas tenham defaults definidos.
        """
        self.saldo = (
            self.saldo or Decimal("0.00")
        ) + Decimal("5.00")

        self.numero_entregas = (
            self.numero_entregas or 0
        ) + 1
