"""
Sistema de Lanchonete — CRUD com SQLAlchemy
===========================================

Este módulo implementa a interface de terminal (CLI) do sistema.

Responsabilidades principais:
- Criar as tabelas do banco de dados.
- Ler e validar dados digitados pelo usuário.
- Executar operações CRUD de clientes, itens, pedidos e funcionários.
- Controlar sessões do SQLAlchemy.
- Fazer commit e rollback das transações.
- Exibir os menus da aplicação.

O arquivo depende de:
- database.py: fornece o engine e a fábrica de sessões SessionLocal.
- models.py: fornece as classes ORM e as regras de negócio.

Fluxo geral:
    main()
      ├── criar_tabelas()
      └── menu principal
            └── menu_crud()
                  └── função CRUD escolhida pelo usuário
"""

# Permite usar anotações de tipo modernas sem que todos os tipos
# precisem ser resolvidos imediatamente durante a execução do arquivo.
from __future__ import annotations

# Decimal é usado para valores monetários, evitando problemas de precisão
# comuns ao tipo float. InvalidOperation trata entradas decimais inválidas.
from decimal import Decimal, InvalidOperation

# select() constrói consultas SQL usando a API moderna do SQLAlchemy.
from sqlalchemy import select

# Exceção específica para violações de integridade do banco, como:
# - códigos únicos duplicados;
# - chaves estrangeiras inválidas;
# - outras restrições definidas no banco.
from sqlalchemy.exc import IntegrityError

# Session representa uma sessão de trabalho com o banco.
# joinedload e selectinload fazem carregamento antecipado de relacionamentos
# para evitar consultas extras desnecessárias.
from sqlalchemy.orm import Session, joinedload, selectinload

# SessionLocal cria sessões; engine representa a conexão/configuração do banco.
from database import SessionLocal, engine

# Classes ORM que representam as tabelas e relacionamentos do sistema.
from models import Base, Cliente, Endereco, Funcionario, Item, Pedido, PedidoItem


# ---------------------------------------------------------------------------
# SETUP E FUNÇÕES AUXILIARES
# ---------------------------------------------------------------------------

def criar_tabelas() -> None:
    """
    Cria no banco todas as tabelas registradas na classe Base.

    O método create_all() verifica se cada tabela já existe antes de criá-la,
    portanto executar esta função várias vezes não recria tabelas existentes.

    Returns:
        None
    """
    Base.metadata.create_all(bind=engine)


def pausar() -> None:
    """
    Pausa a execução até o usuário pressionar ENTER.

    É usada depois de uma operação CRUD para que o usuário consiga ler
    o resultado antes de retornar ao menu.

    Returns:
        None
    """
    input("\nPressione ENTER para continuar...")


def ler_texto(
    label: str,
    obrigatorio: bool = True,
    padrao: str | None = None,
) -> str | None:
    """
    Lê uma entrada textual do terminal e aplica regras de obrigatoriedade.

    Args:
        label: Texto exibido antes da entrada do usuário.
        obrigatorio: Se True, não permite uma entrada vazia.
        padrao: Valor retornado quando o usuário apenas pressiona ENTER.

    Returns:
        O texto digitado, o valor padrão ou None quando o campo é opcional
        e nenhuma informação foi fornecida.
    """
    while True:
        # Mostra o valor padrão entre colchetes, quando ele existir.
        sufixo = f" [{padrao}]" if padrao is not None else ""
        valor = input(f"{label}{sufixo}: ").strip()

        # Se o usuário não digitou nada e existe um padrão, mantém o padrão.
        if not valor and padrao is not None:
            return padrao

        # Uma entrada não vazia é retornada normalmente.
        if valor:
            return valor

        # Campos opcionais podem retornar None.
        if not obrigatorio:
            return None

        # O laço continua até um campo obrigatório receber algum valor.
        print("⚠️ Campo obrigatório.")


def ler_int(
    label: str,
    obrigatorio: bool = True,
    padrao: int | None = None,
) -> int | None:
    """
    Lê e valida um número inteiro.

    A função reutiliza ler_texto() e tenta converter o resultado com int().
    Se a conversão falhar, exibe uma mensagem e solicita o valor novamente.

    Args:
        label: Texto exibido antes da entrada.
        obrigatorio: Define se o campo pode ficar vazio.
        padrao: Valor inteiro usado quando o usuário apenas pressiona ENTER.

    Returns:
        Um int válido ou None para campos opcionais vazios.
    """
    while True:
        texto = ler_texto(
            label,
            obrigatorio=obrigatorio,
            padrao=str(padrao) if padrao is not None else None,
        )

        if texto is None:
            return None

        try:
            return int(texto)
        except ValueError:
            print("⚠️ Digite um número inteiro válido.")


def ler_decimal(
    label: str,
    obrigatorio: bool = True,
    padrao: Decimal | None = None,
) -> Decimal | None:
    """
    Lê e valida um número decimal, especialmente valores monetários.

    Aceita tanto vírgula quanto ponto como separador decimal.

    Args:
        label: Texto exibido antes da entrada.
        obrigatorio: Define se o campo pode ficar vazio.
        padrao: Decimal usado quando o usuário apenas pressiona ENTER.

    Returns:
        Um Decimal válido ou None para campos opcionais vazios.
    """
    while True:
        texto = ler_texto(
            label,
            obrigatorio=obrigatorio,
            padrao=str(padrao) if padrao is not None else None,
        )

        if texto is None:
            return None

        # Normaliza o formato brasileiro "18,50" para "18.50".
        texto = texto.replace(",", ".")

        try:
            return Decimal(texto)
        except InvalidOperation:
            print("⚠️ Digite um valor decimal válido. Ex.: 18.50")


def confirmar(pergunta: str) -> bool:
    """
    Faz uma pergunta de confirmação no formato [s/N].

    Apenas a resposta exata "s" (ignorando maiúsculas/minúsculas)
    é considerada confirmação. Qualquer outra resposta significa "não".

    Args:
        pergunta: Pergunta exibida ao usuário.

    Returns:
        True se o usuário responder "s"; caso contrário, False.
    """
    resposta = input(f"{pergunta} [s/N]: ").strip().lower()
    return resposta == "s"


# ---------------------------------------------------------------------------
# CRUD DE CLIENTES
# ---------------------------------------------------------------------------

def listar_clientes(session: Session) -> None:
    """
    Lista todos os clientes e seus respectivos endereços.

    joinedload(Cliente.endereco) carrega o endereço na mesma consulta,
    evitando uma nova consulta ao banco para cada cliente.
    """
    clientes = session.scalars(
        select(Cliente)
        .options(joinedload(Cliente.endereco))
        .order_by(Cliente.id)
    ).all()

    if not clientes:
        print("📭 Nenhum cliente cadastrado.")
        return

    print("\n👥 CLIENTES")

    for cliente in clientes:
        endereco = cliente.endereco

        print(
            f"#{cliente.id} | {cliente.nome} | código: {cliente.codigo_cliente} | "
            f"{endereco.rua}, {endereco.numero} - "
            f"{endereco.bairro}/{endereco.cidade}"
        )


def criar_cliente(session: Session) -> None:
    """
    Coleta os dados, cria um Endereco e associa esse endereço a um Cliente.

    Como o relacionamento é configurado no ORM, adicionar o cliente à sessão
    também permite persistir o endereço associado conforme o cascade definido
    nos modelos.
    """
    print("\n➕ NOVO CLIENTE")

    # Primeiro cria o objeto de endereço em memória.
    endereco = Endereco(
        cidade=ler_texto("Cidade"),
        bairro=ler_texto("Bairro"),
        rua=ler_texto("Rua"),
        numero=ler_texto("Número"),
        referencia=ler_texto("Referência", obrigatorio=False),
    )

    # Depois cria o cliente e conecta os dois objetos pelo relacionamento ORM.
    cliente = Cliente(
        nome=ler_texto("Nome do cliente"),
        codigo_cliente=ler_texto("Código do cliente. Ex.: CLI001"),
        endereco=endereco,
    )

    # Marca o objeto para inserção no próximo commit.
    session.add(cliente)

    # Tenta confirmar a transação no banco.
    salvar(session, "Cliente criado com sucesso! ✅")


def atualizar_cliente(session: Session) -> None:
    """Atualiza os dados de um cliente existente e de seu endereço."""
    # Exibe os registros antes de pedir o ID para facilitar a escolha.
    listar_clientes(session)

    cliente_id = ler_int("ID do cliente")

    # session.get() busca pela chave primária.
    cliente = session.get(Cliente, cliente_id)

    if not cliente:
        print("❌ Cliente não encontrado.")
        return

    # O valor atual é usado como padrão. Pressionar ENTER mantém o dado.
    cliente.nome = ler_texto("Nome", padrao=cliente.nome)
    cliente.codigo_cliente = ler_texto(
        "Código",
        padrao=cliente.codigo_cliente,
    )

    # Atualiza diretamente o objeto relacionado Endereco.
    cliente.endereco.cidade = ler_texto(
        "Cidade",
        padrao=cliente.endereco.cidade,
    )
    cliente.endereco.bairro = ler_texto(
        "Bairro",
        padrao=cliente.endereco.bairro,
    )
    cliente.endereco.rua = ler_texto(
        "Rua",
        padrao=cliente.endereco.rua,
    )
    cliente.endereco.numero = ler_texto(
        "Número",
        padrao=cliente.endereco.numero,
    )
    cliente.endereco.referencia = ler_texto(
        "Referência",
        obrigatorio=False,
        padrao=cliente.endereco.referencia or "",
    )

    # O SQLAlchemy detecta as alterações nos objetos carregados.
    salvar(session, "Cliente atualizado com sucesso! ✅")


def deletar_cliente(session: Session) -> None:
    """Exclui um cliente após confirmação explícita do usuário."""
    listar_clientes(session)

    cliente_id = ler_int("ID do cliente")
    cliente = session.get(Cliente, cliente_id)

    if not cliente:
        print("❌ Cliente não encontrado.")
        return

    # A exclusão só ocorre se o usuário responder "s".
    if confirmar(f"Deseja deletar {cliente.nome}?"):
        session.delete(cliente)
        salvar(session, "Cliente deletado com sucesso! 🗑️")


# ---------------------------------------------------------------------------
# CRUD DE ITENS
# ---------------------------------------------------------------------------

def listar_itens(session: Session) -> None:
    """Lista os itens cadastrados e seus dados específicos por categoria."""
    itens = session.scalars(
        select(Item).order_by(Item.id)
    ).all()

    if not itens:
        print("📭 Nenhum item cadastrado.")
        return

    print("\n🍔 ITENS")

    for item in itens:
        # Texto extra varia conforme a categoria do produto.
        extra = ""

        if item.categoria == "lanche":
            extra = (
                f" | tipo: {item.tipo} "
                f"| adicional: {item.adicional or '-'}"
            )
        elif item.categoria == "bebida":
            extra = f" | ml: {item.tipo_ml or '-'}"

        # calcular_preco_total() é uma regra de negócio definida no modelo Item.
        print(
            f"#{item.id} | {item.nome} | código: {item.codigo} | "
            f"categoria: {item.categoria} | base: R${item.valor:.2f} | "
            f"final: R${item.calcular_preco_total():.2f}{extra}"
        )


def criar_item(session: Session) -> None:
    """Cria um novo item e solicita campos extras conforme sua categoria."""
    print("\n➕ NOVO ITEM")

    # Se o usuário apenas pressionar ENTER, a categoria será "lanche".
    categoria = ler_texto(
        "Categoria: lanche/bebida/outro",
        padrao="lanche",
    ).lower()

    item = Item(
        nome=ler_texto("Nome"),
        valor=ler_decimal("Valor base"),
        codigo=ler_texto("Código. Ex.: LAN01"),
        categoria=categoria,
    )

    # Campos específicos de lanches.
    if categoria == "lanche":
        item.tipo = ler_texto(
            "Tipo: Simples/Duplo/Triplo",
            padrao="Simples",
        )
        item.adicional = ler_texto(
            "Adicional",
            obrigatorio=False,
        )

    # Campo específico de bebidas.
    elif categoria == "bebida":
        item.tipo_ml = ler_int(
            "Volume em ml",
            obrigatorio=False,
        )

    session.add(item)
    salvar(session, "Item criado com sucesso! ✅")


def atualizar_item(session: Session) -> None:
    """Atualiza um item e limpa campos incompatíveis com sua categoria."""
    listar_itens(session)

    item_id = ler_int("ID do item")
    item = session.get(Item, item_id)

    if not item:
        print("❌ Item não encontrado.")
        return

    item.nome = ler_texto("Nome", padrao=item.nome)
    item.valor = ler_decimal("Valor base", padrao=item.valor)
    item.codigo = ler_texto("Código", padrao=item.codigo)
    item.categoria = ler_texto(
        "Categoria",
        padrao=item.categoria,
    ).lower()

    if item.categoria == "lanche":
        item.tipo = ler_texto(
            "Tipo",
            padrao=item.tipo or "Simples",
        )
        item.adicional = ler_texto(
            "Adicional",
            obrigatorio=False,
            padrao=item.adicional or "",
        )

        # Lanches não utilizam volume em mililitros.
        item.tipo_ml = None

    elif item.categoria == "bebida":
        item.tipo_ml = ler_int(
            "Volume em ml",
            obrigatorio=False,
            padrao=item.tipo_ml,
        )

        # Bebidas não utilizam tipo de lanche nem adicional.
        item.tipo = None
        item.adicional = None

    else:
        # Categorias genéricas não utilizam campos específicos.
        item.tipo = None
        item.adicional = None
        item.tipo_ml = None

    salvar(session, "Item atualizado com sucesso! ✅")


def deletar_item(session: Session) -> None:
    """Exclui um item após confirmação do usuário."""
    listar_itens(session)

    item_id = ler_int("ID do item")
    item = session.get(Item, item_id)

    if not item:
        print("❌ Item não encontrado.")
        return

    if confirmar(f"Deseja deletar {item.nome}?"):
        session.delete(item)
        salvar(session, "Item deletado com sucesso! 🗑️")


# ---------------------------------------------------------------------------
# CRUD DE PEDIDOS
# ---------------------------------------------------------------------------

def listar_pedidos(session: Session) -> None:
    """
    Lista pedidos, clientes e itens associados.

    Estratégias de carregamento:
    - joinedload(Pedido.cliente): carrega o cliente junto ao pedido.
    - selectinload(Pedido.itens): carrega a coleção de itens dos pedidos
      usando uma consulta adicional otimizada.
    - joinedload(PedidoItem.item): carrega o produto de cada PedidoItem.

    Isso evita o problema N+1, em que o sistema faria várias consultas
    adicionais dentro dos laços.
    """
    pedidos = session.scalars(
        select(Pedido)
        .options(
            joinedload(Pedido.cliente),
            selectinload(Pedido.itens).joinedload(PedidoItem.item),
        )
        .order_by(Pedido.id)
    ).all()

    if not pedidos:
        print("📭 Nenhum pedido cadastrado.")
        return

    print("\n🧾 PEDIDOS")

    for pedido in pedidos:
        # calcular_total_pedido() é uma regra de negócio do modelo Pedido.
        print(
            f"#{pedido.id} | {pedido.codigo_pedido} | "
            f"cliente: {pedido.cliente.nome} | "
            f"status: {pedido.status} | "
            f"total: R${pedido.calcular_total_pedido():.2f}"
        )

        # Exibe cada associação PedidoItem do pedido.
        for pedido_item in pedido.itens:
            print(
                f"   - {pedido_item.quantidade}x "
                f"{pedido_item.item.nome}"
            )


def criar_pedido(session: Session) -> None:
    """Cria um pedido, associa um cliente e adiciona um ou mais itens."""
    print("\n➕ NOVO PEDIDO")

    # Mostra os clientes disponíveis antes de solicitar o ID.
    listar_clientes(session)

    cliente_id = ler_int("ID do cliente")
    cliente = session.get(Cliente, cliente_id)

    if not cliente:
        print("❌ Cliente não encontrado.")
        return

    # O pedido começa associado ao cliente escolhido.
    pedido = Pedido(
        codigo_pedido=ler_texto("Código do pedido. Ex.: PED001"),
        cliente=cliente,
    )

    # Permite adicionar vários itens ao mesmo pedido.
    while True:
        listar_itens(session)

        # Como o campo não é obrigatório, ENTER encerra a inclusão de itens.
        item_id = ler_int(
            "ID do item para adicionar",
            obrigatorio=False,
        )

        if item_id is None:
            break

        item = session.get(Item, item_id)

        if not item:
            print("❌ Item não encontrado.")
            continue

        quantidade = ler_int("Quantidade", padrao=1)

        # Regra de negócio encapsulada no modelo Pedido.
        pedido.adicionar_item(item, quantidade=quantidade)

        if not confirmar("Adicionar outro item?"):
            break

    # Impede a criação de pedidos vazios.
    if not pedido.itens:
        print("❌ Pedido cancelado: nenhum item foi adicionado.")
        return

    # Se confirmado, altera o estado do pedido pela regra de negócio pedir().
    if confirmar("Confirmar pedido agora?"):
        pedido.pedir()

    session.add(pedido)

    salvar(
        session,
        f"Pedido criado! "
        f"Total: R${pedido.calcular_total_pedido():.2f} ✅",
    )


def atualizar_pedido(session: Session) -> None:
    """Atualiza o código e o status de um pedido existente."""
    listar_pedidos(session)

    pedido_id = ler_int("ID do pedido")
    pedido = session.get(Pedido, pedido_id)

    if not pedido:
        print("❌ Pedido não encontrado.")
        return

    pedido.codigo_pedido = ler_texto(
        "Código",
        padrao=pedido.codigo_pedido,
    )
    pedido.status = ler_texto(
        "Status",
        padrao=pedido.status,
    )

    salvar(session, "Pedido atualizado com sucesso! ✅")


def deletar_pedido(session: Session) -> None:
    """Exclui um pedido após confirmação do usuário."""
    listar_pedidos(session)

    pedido_id = ler_int("ID do pedido")
    pedido = session.get(Pedido, pedido_id)

    if not pedido:
        print("❌ Pedido não encontrado.")
        return

    if confirmar(
        f"Deseja deletar o pedido {pedido.codigo_pedido}?"
    ):
        session.delete(pedido)
        salvar(session, "Pedido deletado com sucesso! 🗑️")


# ---------------------------------------------------------------------------
# CRUD DE FUNCIONÁRIOS
# ---------------------------------------------------------------------------

def listar_funcionarios(session: Session) -> None:
    """Lista todos os funcionários cadastrados."""
    funcionarios = session.scalars(
        select(Funcionario).order_by(Funcionario.id)
    ).all()

    if not funcionarios:
        print("📭 Nenhum funcionário cadastrado.")
        return

    print("\n🧑‍🍳 FUNCIONÁRIOS")

    for funcionario in funcionarios:
        print(
            f"#{funcionario.id} | {funcionario.nome} | "
            f"{funcionario.funcao} | contrato: {funcionario.contrato} | "
            f"nível: {funcionario.nivel_acesso} | "
            f"entregas: {funcionario.numero_entregas} | "
            f"saldo: R${funcionario.saldo:.2f}"
        )


def criar_funcionario(session: Session) -> None:
    """Coleta os dados e cria um novo funcionário."""
    print("\n➕ NOVO FUNCIONÁRIO")

    funcionario = Funcionario(
        nome=ler_texto("Nome"),
        funcao=ler_texto("Função"),
        contrato=ler_texto("Contrato"),
        nivel_acesso=ler_int("Nível de acesso", padrao=5),
        setor=ler_texto("Setor", obrigatorio=False),
        turno=ler_texto("Turno", obrigatorio=False),
        numero_entregas=ler_int("Número de entregas", padrao=0),
        saldo=ler_decimal("Saldo", padrao=Decimal("0.00")),
    )

    session.add(funcionario)
    salvar(session, "Funcionário criado com sucesso! ✅")


def atualizar_funcionario(session: Session) -> None:
    """Atualiza os dados de um funcionário existente."""
    listar_funcionarios(session)

    funcionario_id = ler_int("ID do funcionário")
    funcionario = session.get(Funcionario, funcionario_id)

    if not funcionario:
        print("❌ Funcionário não encontrado.")
        return

    # Cada valor atual funciona como padrão para facilitar a edição.
    funcionario.nome = ler_texto(
        "Nome",
        padrao=funcionario.nome,
    )
    funcionario.funcao = ler_texto(
        "Função",
        padrao=funcionario.funcao,
    )
    funcionario.contrato = ler_texto(
        "Contrato",
        padrao=funcionario.contrato,
    )
    funcionario.nivel_acesso = ler_int(
        "Nível de acesso",
        padrao=funcionario.nivel_acesso,
    )
    funcionario.setor = ler_texto(
        "Setor",
        obrigatorio=False,
        padrao=funcionario.setor or "",
    )
    funcionario.turno = ler_texto(
        "Turno",
        obrigatorio=False,
        padrao=funcionario.turno or "",
    )
    funcionario.numero_entregas = ler_int(
        "Número de entregas",
        padrao=funcionario.numero_entregas or 0,
    )
    funcionario.saldo = ler_decimal(
        "Saldo",
        padrao=funcionario.saldo or Decimal("0.00"),
    )

    salvar(session, "Funcionário atualizado com sucesso! ✅")


def registrar_entrega(session: Session) -> None:
    """
    Registra uma entrega para um funcionário.

    A lógica de incremento de entregas e atualização do saldo fica
    encapsulada no método finalizar_entrega() do modelo Funcionario.
    """
    listar_funcionarios(session)

    funcionario_id = ler_int("ID do motoboy/funcionário")
    funcionario = session.get(Funcionario, funcionario_id)

    if not funcionario:
        print("❌ Funcionário não encontrado.")
        return

    # Executa a regra de negócio definida no modelo.
    funcionario.finalizar_entrega()

    salvar(
        session,
        f"Entrega registrada! "
        f"Saldo atual: R${funcionario.saldo:.2f} 🛵",
    )


def deletar_funcionario(session: Session) -> None:
    """Exclui um funcionário após confirmação do usuário."""
    listar_funcionarios(session)

    funcionario_id = ler_int("ID do funcionário")
    funcionario = session.get(Funcionario, funcionario_id)

    if not funcionario:
        print("❌ Funcionário não encontrado.")
        return

    if confirmar(f"Deseja deletar {funcionario.nome}?"):
        session.delete(funcionario)
        salvar(session, "Funcionário deletado com sucesso! 🗑️")


# ---------------------------------------------------------------------------
# TRANSAÇÕES E MENUS
# ---------------------------------------------------------------------------

def salvar(session: Session, mensagem: str) -> None:
    """
    Confirma uma transação e centraliza o tratamento de erros.

    Fluxo:
    1. Tenta executar commit().
    2. Se houver erro de integridade, executa rollback().
    3. Se houver qualquer outro erro, também executa rollback().

    O rollback é essencial porque uma sessão que falhou durante commit
    precisa ser revertida antes de poder continuar sendo utilizada.

    Args:
        session: Sessão ativa do SQLAlchemy.
        mensagem: Mensagem exibida após um commit bem-sucedido.
    """
    try:
        # Confirma INSERTs, UPDATEs e DELETEs pendentes.
        session.commit()
        print(mensagem)

    except IntegrityError as erro:
        # Desfaz a transação e restaura a sessão para um estado utilizável.
        session.rollback()

        print(
            "❌ Erro de integridade. Verifique códigos duplicados "
            "ou vínculos existentes."
        )
        print(f"Detalhe técnico: {erro.orig}")

    except Exception as erro:
        # Proteção genérica contra erros inesperados.
        session.rollback()

        print("❌ Erro inesperado. Alterações revertidas.")
        print(f"Detalhe técnico: {erro}")


def menu_crud(
    titulo: str,
    acoes: dict[str, tuple[str, callable]],
) -> None:
    """
    Exibe um menu CRUD genérico e executa a função escolhida.

    O dicionário 'acoes' segue este formato:

        {
            "1": ("Descrição da ação", funcao_a_executar),
            "2": ("Outra ação", outra_funcao),
        }

    Cada função armazenada no dicionário deve receber uma Session.

    Args:
        titulo: Título exibido no menu.
        acoes: Mapeamento entre opção, descrição e função.
    """
    while True:
        print(f"\n{'=' * 60}")
        print(titulo)
        print("=" * 60)

        # Percorre o dicionário e exibe as opções disponíveis.
        for chave, (descricao, _) in acoes.items():
            print(f"{chave} - {descricao}")

        print("0 - Voltar")

        opcao = input("Escolha uma opção: ").strip()

        # Encerra apenas este submenu e retorna ao menu principal.
        if opcao == "0":
            return

        # Busca a tupla correspondente à opção digitada.
        acao = acoes.get(opcao)

        if not acao:
            print("⚠️ Opção inválida.")
            continue

        # Abre uma nova sessão para a operação escolhida.
        # Ao sair do bloco with, a sessão é fechada automaticamente.
        with SessionLocal() as session:
            # acao[0] é a descrição; acao[1] é a função executável.
            acao[1](session)

        pausar()


def main() -> None:
    """
    Ponto principal da aplicação.

    Cria as tabelas e mantém o menu principal em execução até o usuário
    escolher a opção "0 - Sair".
    """
    # Garante que as tabelas existam antes de qualquer operação CRUD.
    criar_tabelas()

    while True:
        print("\n" + "=" * 60)
        print("🍔 SISTEMA DE LANCHONETE - SQLALCHEMY CRUD")
        print("=" * 60)
        print("1 - CRUD Clientes")
        print("2 - CRUD Itens")
        print("3 - CRUD Pedidos")
        print("4 - CRUD Funcionários")
        print("0 - Sair")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            # Cada entrada associa uma tecla a uma descrição e uma função.
            menu_crud(
                "👥 CRUD CLIENTES",
                {
                    "1": ("Listar clientes", listar_clientes),
                    "2": ("Criar cliente", criar_cliente),
                    "3": ("Atualizar cliente", atualizar_cliente),
                    "4": ("Deletar cliente", deletar_cliente),
                },
            )

        elif opcao == "2":
            menu_crud(
                "🍔 CRUD ITENS",
                {
                    "1": ("Listar itens", listar_itens),
                    "2": ("Criar item", criar_item),
                    "3": ("Atualizar item", atualizar_item),
                    "4": ("Deletar item", deletar_item),
                },
            )

        elif opcao == "3":
            menu_crud(
                "🧾 CRUD PEDIDOS",
                {
                    "1": ("Listar pedidos", listar_pedidos),
                    "2": ("Criar pedido", criar_pedido),
                    "3": ("Atualizar pedido", atualizar_pedido),
                    "4": ("Deletar pedido", deletar_pedido),
                },
            )

        elif opcao == "4":
            menu_crud(
                "🧑‍🍳 CRUD FUNCIONÁRIOS",
                {
                    "1": ("Listar funcionários", listar_funcionarios),
                    "2": ("Criar funcionário", criar_funcionario),
                    "3": ("Atualizar funcionário", atualizar_funcionario),
                    "4": ("Registrar entrega", registrar_entrega),
                    "5": ("Deletar funcionário", deletar_funcionario),
                },
            )

        elif opcao == "0":
            print("👋 Encerrando o sistema. Até a próxima!")
            break

        else:
            print("⚠️ Opção inválida.")


# Este bloco só executa main() quando o arquivo é iniciado diretamente.
# Se este módulo for importado por outro arquivo, main() não será executada.
if __name__ == "__main__":
    main()
