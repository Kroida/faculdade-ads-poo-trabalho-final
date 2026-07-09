from __future__ import annotations

from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from database import SessionLocal, engine
from models import Base, Cliente, Endereco, Funcionario, Item, Pedido, PedidoItem


# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

def criar_tabelas() -> None:
    Base.metadata.create_all(bind=engine)


def pausar() -> None:
    input("\nPressione ENTER para continuar...")


def ler_texto(label: str, obrigatorio: bool = True, padrao: str | None = None) -> str | None:
    while True:
        sufixo = f" [{padrao}]" if padrao is not None else ""
        valor = input(f"{label}{sufixo}: ").strip()

        if not valor and padrao is not None:
            return padrao

        if valor:
            return valor

        if not obrigatorio:
            return None

        print("⚠️ Campo obrigatório.")


def ler_int(label: str, obrigatorio: bool = True, padrao: int | None = None) -> int | None:
    while True:
        texto = ler_texto(label, obrigatorio=obrigatorio, padrao=str(padrao) if padrao is not None else None)
        if texto is None:
            return None
        try:
            return int(texto)
        except ValueError:
            print("⚠️ Digite um número inteiro válido.")


def ler_decimal(label: str, obrigatorio: bool = True, padrao: Decimal | None = None) -> Decimal | None:
    while True:
        texto = ler_texto(label, obrigatorio=obrigatorio, padrao=str(padrao) if padrao is not None else None)
        if texto is None:
            return None
        texto = texto.replace(",", ".")
        try:
            return Decimal(texto)
        except InvalidOperation:
            print("⚠️ Digite um valor decimal válido. Ex.: 18.50")


def confirmar(pergunta: str) -> bool:
    resposta = input(f"{pergunta} [s/N]: ").strip().lower()
    return resposta == "s"


# ---------------------------------------------------------------------------
# Clientes
# ---------------------------------------------------------------------------

def listar_clientes(session: Session) -> None:
    clientes = session.scalars(
        select(Cliente).options(joinedload(Cliente.endereco)).order_by(Cliente.id)
    ).all()

    if not clientes:
        print("📭 Nenhum cliente cadastrado.")
        return

    print("\n👥 CLIENTES")
    for cliente in clientes:
        endereco = cliente.endereco
        print(
            f"#{cliente.id} | {cliente.nome} | código: {cliente.codigo_cliente} | "
            f"{endereco.rua}, {endereco.numero} - {endereco.bairro}/{endereco.cidade}"
        )


def criar_cliente(session: Session) -> None:
    print("\n➕ NOVO CLIENTE")
    endereco = Endereco(
        cidade=ler_texto("Cidade"),
        bairro=ler_texto("Bairro"),
        rua=ler_texto("Rua"),
        numero=ler_texto("Número"),
        referencia=ler_texto("Referência", obrigatorio=False),
    )
    cliente = Cliente(
        nome=ler_texto("Nome do cliente"),
        codigo_cliente=ler_texto("Código do cliente. Ex.: CLI001"),
        endereco=endereco,
    )
    session.add(cliente)
    salvar(session, "Cliente criado com sucesso! ✅")


def atualizar_cliente(session: Session) -> None:
    listar_clientes(session)
    cliente_id = ler_int("ID do cliente")
    cliente = session.get(Cliente, cliente_id)

    if not cliente:
        print("❌ Cliente não encontrado.")
        return

    cliente.nome = ler_texto("Nome", padrao=cliente.nome)
    cliente.codigo_cliente = ler_texto("Código", padrao=cliente.codigo_cliente)
    cliente.endereco.cidade = ler_texto("Cidade", padrao=cliente.endereco.cidade)
    cliente.endereco.bairro = ler_texto("Bairro", padrao=cliente.endereco.bairro)
    cliente.endereco.rua = ler_texto("Rua", padrao=cliente.endereco.rua)
    cliente.endereco.numero = ler_texto("Número", padrao=cliente.endereco.numero)
    cliente.endereco.referencia = ler_texto("Referência", obrigatorio=False, padrao=cliente.endereco.referencia or "")

    salvar(session, "Cliente atualizado com sucesso! ✅")


def deletar_cliente(session: Session) -> None:
    listar_clientes(session)
    cliente_id = ler_int("ID do cliente")
    cliente = session.get(Cliente, cliente_id)

    if not cliente:
        print("❌ Cliente não encontrado.")
        return

    if confirmar(f"Deseja deletar {cliente.nome}?"):
        session.delete(cliente)
        salvar(session, "Cliente deletado com sucesso! 🗑️")


# ---------------------------------------------------------------------------
# Itens
# ---------------------------------------------------------------------------

def listar_itens(session: Session) -> None:
    itens = session.scalars(select(Item).order_by(Item.id)).all()

    if not itens:
        print("📭 Nenhum item cadastrado.")
        return

    print("\n🍔 ITENS")
    for item in itens:
        extra = ""
        if item.categoria == "lanche":
            extra = f" | tipo: {item.tipo} | adicional: {item.adicional or '-'}"
        elif item.categoria == "bebida":
            extra = f" | ml: {item.tipo_ml or '-'}"

        print(
            f"#{item.id} | {item.nome} | código: {item.codigo} | "
            f"categoria: {item.categoria} | base: R${item.valor:.2f} | final: R${item.calcular_preco_total():.2f}{extra}"
        )


def criar_item(session: Session) -> None:
    print("\n➕ NOVO ITEM")
    categoria = ler_texto("Categoria: lanche/bebida/outro", padrao="lanche").lower()

    item = Item(
        nome=ler_texto("Nome"),
        valor=ler_decimal("Valor base"),
        codigo=ler_texto("Código. Ex.: LAN01"),
        categoria=categoria,
    )

    if categoria == "lanche":
        item.tipo = ler_texto("Tipo: Simples/Duplo/Triplo", padrao="Simples")
        item.adicional = ler_texto("Adicional", obrigatorio=False)
    elif categoria == "bebida":
        item.tipo_ml = ler_int("Volume em ml", obrigatorio=False)

    session.add(item)
    salvar(session, "Item criado com sucesso! ✅")


def atualizar_item(session: Session) -> None:
    listar_itens(session)
    item_id = ler_int("ID do item")
    item = session.get(Item, item_id)

    if not item:
        print("❌ Item não encontrado.")
        return

    item.nome = ler_texto("Nome", padrao=item.nome)
    item.valor = ler_decimal("Valor base", padrao=item.valor)
    item.codigo = ler_texto("Código", padrao=item.codigo)
    item.categoria = ler_texto("Categoria", padrao=item.categoria).lower()

    if item.categoria == "lanche":
        item.tipo = ler_texto("Tipo", padrao=item.tipo or "Simples")
        item.adicional = ler_texto("Adicional", obrigatorio=False, padrao=item.adicional or "")
        item.tipo_ml = None
    elif item.categoria == "bebida":
        item.tipo_ml = ler_int("Volume em ml", obrigatorio=False, padrao=item.tipo_ml)
        item.tipo = None
        item.adicional = None
    else:
        item.tipo = None
        item.adicional = None
        item.tipo_ml = None

    salvar(session, "Item atualizado com sucesso! ✅")


def deletar_item(session: Session) -> None:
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
# Pedidos
# ---------------------------------------------------------------------------

def listar_pedidos(session: Session) -> None:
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
        print(
            f"#{pedido.id} | {pedido.codigo_pedido} | cliente: {pedido.cliente.nome} | "
            f"status: {pedido.status} | total: R${pedido.calcular_total_pedido():.2f}"
        )
        for pedido_item in pedido.itens:
            print(f"   - {pedido_item.quantidade}x {pedido_item.item.nome}")


def criar_pedido(session: Session) -> None:
    print("\n➕ NOVO PEDIDO")
    listar_clientes(session)
    cliente_id = ler_int("ID do cliente")
    cliente = session.get(Cliente, cliente_id)

    if not cliente:
        print("❌ Cliente não encontrado.")
        return

    pedido = Pedido(
        codigo_pedido=ler_texto("Código do pedido. Ex.: PED001"),
        cliente=cliente,
    )

    while True:
        listar_itens(session)
        item_id = ler_int("ID do item para adicionar", obrigatorio=False)
        if item_id is None:
            break

        item = session.get(Item, item_id)
        if not item:
            print("❌ Item não encontrado.")
            continue

        quantidade = ler_int("Quantidade", padrao=1)
        pedido.adicionar_item(item, quantidade=quantidade)

        if not confirmar("Adicionar outro item?"):
            break

    if not pedido.itens:
        print("❌ Pedido cancelado: nenhum item foi adicionado.")
        return

    if confirmar("Confirmar pedido agora?"):
        pedido.pedir()

    session.add(pedido)
    salvar(session, f"Pedido criado! Total: R${pedido.calcular_total_pedido():.2f} ✅")


def atualizar_pedido(session: Session) -> None:
    listar_pedidos(session)
    pedido_id = ler_int("ID do pedido")
    pedido = session.get(Pedido, pedido_id)

    if not pedido:
        print("❌ Pedido não encontrado.")
        return

    pedido.codigo_pedido = ler_texto("Código", padrao=pedido.codigo_pedido)
    pedido.status = ler_texto("Status", padrao=pedido.status)
    salvar(session, "Pedido atualizado com sucesso! ✅")


def deletar_pedido(session: Session) -> None:
    listar_pedidos(session)
    pedido_id = ler_int("ID do pedido")
    pedido = session.get(Pedido, pedido_id)

    if not pedido:
        print("❌ Pedido não encontrado.")
        return

    if confirmar(f"Deseja deletar o pedido {pedido.codigo_pedido}?"):
        session.delete(pedido)
        salvar(session, "Pedido deletado com sucesso! 🗑️")


# ---------------------------------------------------------------------------
# Funcionários
# ---------------------------------------------------------------------------

def listar_funcionarios(session: Session) -> None:
    funcionarios = session.scalars(select(Funcionario).order_by(Funcionario.id)).all()

    if not funcionarios:
        print("📭 Nenhum funcionário cadastrado.")
        return

    print("\n🧑‍🍳 FUNCIONÁRIOS")
    for funcionario in funcionarios:
        print(
            f"#{funcionario.id} | {funcionario.nome} | {funcionario.funcao} | "
            f"contrato: {funcionario.contrato} | nível: {funcionario.nivel_acesso} | "
            f"entregas: {funcionario.numero_entregas} | saldo: R${funcionario.saldo:.2f}"
        )


def criar_funcionario(session: Session) -> None:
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
    listar_funcionarios(session)
    funcionario_id = ler_int("ID do funcionário")
    funcionario = session.get(Funcionario, funcionario_id)

    if not funcionario:
        print("❌ Funcionário não encontrado.")
        return

    funcionario.nome = ler_texto("Nome", padrao=funcionario.nome)
    funcionario.funcao = ler_texto("Função", padrao=funcionario.funcao)
    funcionario.contrato = ler_texto("Contrato", padrao=funcionario.contrato)
    funcionario.nivel_acesso = ler_int("Nível de acesso", padrao=funcionario.nivel_acesso)
    funcionario.setor = ler_texto("Setor", obrigatorio=False, padrao=funcionario.setor or "")
    funcionario.turno = ler_texto("Turno", obrigatorio=False, padrao=funcionario.turno or "")
    funcionario.numero_entregas = ler_int("Número de entregas", padrao=funcionario.numero_entregas or 0)
    funcionario.saldo = ler_decimal("Saldo", padrao=funcionario.saldo or Decimal("0.00"))
    salvar(session, "Funcionário atualizado com sucesso! ✅")


def registrar_entrega(session: Session) -> None:
    listar_funcionarios(session)
    funcionario_id = ler_int("ID do motoboy/funcionário")
    funcionario = session.get(Funcionario, funcionario_id)

    if not funcionario:
        print("❌ Funcionário não encontrado.")
        return

    funcionario.finalizar_entrega()
    salvar(session, f"Entrega registrada! Saldo atual: R${funcionario.saldo:.2f} 🛵")


def deletar_funcionario(session: Session) -> None:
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
# Menus
# ---------------------------------------------------------------------------

def salvar(session: Session, mensagem: str) -> None:
    try:
        session.commit()
        print(mensagem)
    except IntegrityError as erro:
        session.rollback()
        print("❌ Erro de integridade. Verifique códigos duplicados ou vínculos existentes.")
        print(f"Detalhe técnico: {erro.orig}")
    except Exception as erro:
        session.rollback()
        print("❌ Erro inesperado. Alterações revertidas.")
        print(f"Detalhe técnico: {erro}")


def menu_crud(titulo: str, acoes: dict[str, tuple[str, callable]]) -> None:
    while True:
        print(f"\n{'=' * 60}")
        print(titulo)
        print('=' * 60)
        for chave, (descricao, _) in acoes.items():
            print(f"{chave} - {descricao}")
        print("0 - Voltar")

        opcao = input("Escolha uma opção: ").strip()
        if opcao == "0":
            return

        acao = acoes.get(opcao)
        if not acao:
            print("⚠️ Opção inválida.")
            continue

        with SessionLocal() as session:
            acao[1](session)
        pausar()


def main() -> None:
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
            menu_crud("👥 CRUD CLIENTES", {
                "1": ("Listar clientes", listar_clientes),
                "2": ("Criar cliente", criar_cliente),
                "3": ("Atualizar cliente", atualizar_cliente),
                "4": ("Deletar cliente", deletar_cliente),
            })
        elif opcao == "2":
            menu_crud("🍔 CRUD ITENS", {
                "1": ("Listar itens", listar_itens),
                "2": ("Criar item", criar_item),
                "3": ("Atualizar item", atualizar_item),
                "4": ("Deletar item", deletar_item),
            })
        elif opcao == "3":
            menu_crud("🧾 CRUD PEDIDOS", {
                "1": ("Listar pedidos", listar_pedidos),
                "2": ("Criar pedido", criar_pedido),
                "3": ("Atualizar pedido", atualizar_pedido),
                "4": ("Deletar pedido", deletar_pedido),
            })
        elif opcao == "4":
            menu_crud("🧑‍🍳 CRUD FUNCIONÁRIOS", {
                "1": ("Listar funcionários", listar_funcionarios),
                "2": ("Criar funcionário", criar_funcionario),
                "3": ("Atualizar funcionário", atualizar_funcionario),
                "4": ("Registrar entrega", registrar_entrega),
                "5": ("Deletar funcionário", deletar_funcionario),
            })
        elif opcao == "0":
            print("👋 Encerrando o sistema. Até a próxima!")
            break
        else:
            print("⚠️ Opção inválida.")


if __name__ == "__main__":
    main()