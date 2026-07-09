"""
Configuração do banco de dados — SQLAlchemy
==========================================

Este arquivo centraliza a conexão com o banco MySQL e a criação de sessões
do SQLAlchemy.

Responsabilidades principais:
- Guardar a URL de conexão com o banco.
- Criar o engine, que representa a comunicação com o banco de dados.
- Criar a fábrica de sessões SessionLocal, usada pelo restante do sistema.

Este módulo é importado principalmente pelo main.py, que usa:
    from database import SessionLocal, engine

Resumo do fluxo:
    DATABASE_URL  ->  engine  ->  SessionLocal  ->  Session
"""

# create_engine cria o "motor" de conexão do SQLAlchemy.
# Ele não é uma conexão aberta permanente; ele gerencia conexões conforme
# o sistema precisa conversar com o banco.
from sqlalchemy import create_engine

# sessionmaker cria uma fábrica de sessões.
# Uma sessão representa uma "conversa" temporária com o banco, onde fazemos
# SELECT, INSERT, UPDATE, DELETE, commit e rollback.
from sqlalchemy.orm import sessionmaker


# ---------------------------------------------------------------------------
# URL DE CONEXÃO COM O BANCO
# ---------------------------------------------------------------------------

# String de conexão usada pelo SQLAlchemy para acessar o MySQL.
#
# Formato geral:
#     dialeto+driver://usuario:senha@host:porta/nome_do_banco
#
# Neste caso:
#     mysql       -> banco usado
#     pymysql     -> driver Python usado para conversar com o MySQL
#     root        -> usuário do banco
#     root        -> senha do banco
#     localhost   -> endereço onde o banco está rodando
#     3306        -> porta padrão do MySQL
#     app_db      -> nome do database
#
# Importante:
# Se você estiver usando Docker e o MySQL estiver em outra porta,
# por exemplo 3307, a URL ficaria:
#     mysql+pymysql://root:root@localhost:3307/app_db
DATABASE_URL = "mysql+pymysql://root:root@localhost:3306/app_db"


# ---------------------------------------------------------------------------
# ENGINE DO SQLALCHEMY
# ---------------------------------------------------------------------------

# O engine é o objeto principal de comunicação com o banco.
#
# Ele é usado para:
# - abrir conexões quando necessário;
# - executar comandos SQL;
# - criar tabelas com Base.metadata.create_all(bind=engine);
# - servir como base para as sessões do ORM.
engine = create_engine(
    DATABASE_URL,

    # echo=True mostra no terminal os comandos SQL gerados pelo SQLAlchemy.
    #
    # É muito útil para estudar e debugar, porque você consegue ver comandos
    # como SELECT, INSERT, UPDATE e DELETE sendo enviados ao banco.
    #
    # Em um sistema mais limpo, normalmente usamos echo=False.
    echo=False,

    # future=True ativa o comportamento moderno do SQLAlchemy 2.x.
    # Ajuda a manter o código alinhado com a API mais nova da biblioteca.
    future=True,
)


# ---------------------------------------------------------------------------
# FÁBRICA DE SESSÕES
# ---------------------------------------------------------------------------

# SessionLocal não é uma sessão aberta.
# Ela é uma fábrica que cria sessões quando chamada:
#
#     session = SessionLocal()
#
# No main.py, o código usa:
#
#     with SessionLocal() as session:
#         ...
#
# Esse formato abre uma sessão temporária e fecha automaticamente ao final
# do bloco.
SessionLocal = sessionmaker(
    # Diz que todas as sessões criadas por SessionLocal usarão este engine,
    # ou seja, conversarão com o banco definido em DATABASE_URL.
    bind=engine,

    # autoflush=False impede que o SQLAlchemy envie alterações pendentes
    # automaticamente antes de algumas consultas.
    #
    # Com False, o controle fica mais explícito: as alterações normalmente
    # só são enviadas de verdade no commit().
    autoflush=False,

    # autocommit=False significa que o SQLAlchemy NÃO fará commit automático.
    #
    # Isso é importante porque permite controlar transações manualmente:
    # - session.commit() confirma as alterações;
    # - session.rollback() desfaz alterações quando ocorre erro.
    autocommit=False,

    # expire_on_commit=False mantém os dados dos objetos acessíveis depois
    # do commit().
    #
    # Se fosse True, depois de um commit o SQLAlchemy poderia "expirar" os
    # atributos dos objetos, forçando uma nova consulta ao banco quando fossem
    # acessados novamente.
    #
    # Para aplicações simples de terminal, False costuma deixar o uso mais
    # previsível e confortável.
    expire_on_commit=False,
)
