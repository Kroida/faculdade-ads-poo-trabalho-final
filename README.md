# Sistema de Lanchonete - SQLAlchemy CRUD

Sistema de gerenciamento de lanchonete desenvolvido em Python utilizando SQLAlchemy ORM para persistência de dados em MySQL. O sistema oferece uma interface de linha de comando (CLI) para operações CRUD de clientes, itens do cardápio, pedidos e funcionários.

## 📁 Estrutura do Projeto

```
POO/
├── main.py                      # Aplicação principal com interface CLI
├── models.py                    # Modelos SQLAlchemy ORM
├── database.py                  # Configuração de conexão com banco de dados
├── requirements.txt             # Dependências Python
├── docker-compose.yml           # Configuração Docker para MySQL
├── documentation/               # Versões documentadas dos arquivos
│   ├── main_documentado.py
│   ├── models_documentado.py
│   └── database_documentado.py
└── README.md                    # Este arquivo
```

## 🚀 Tecnologias Utilizadas

- **Python 3.x**
- **SQLAlchemy 2.0.51** - ORM para mapeamento objeto-relacional
- **PyMySQL 1.2.0** - Driver MySQL para Python
- **MySQL 8.4** - Banco de dados relacional
- **Docker** - Containerização do banco de dados

## 📋 Descrição dos Arquivos

### `main.py`
Arquivo principal da aplicação que contém toda a lógica de interface com o usuário e operações CRUD.

**Funcionalidades principais:**
- **Funções de entrada de dados:**
  - `ler_texto()` - Lê texto do usuário com validação de campos obrigatórios e valores padrão
  - `ler_int()` - Lê números inteiros com validação
  - `ler_decimal()` - Lê valores decimais (aceita vírgula ou ponto como separador)
  - `confirmar()` - Solicita confirmação do usuário (s/N)
  - `pausar()` - Pausa a execução aguardando ENTER

- **CRUD de Clientes:**
  - `listar_clientes()` - Lista todos os clientes com endereços
  - `criar_cliente()` - Cria novo cliente com endereço completo
  - `atualizar_cliente()` - Atualiza dados de cliente existente
  - `deletar_cliente()` - Remove cliente do sistema

- **CRUD de Itens:**
  - `listar_itens()` - Lista itens do cardápio com preços calculados
  - `criar_item()` - Cria novo item (lanche/bebida/outro)
  - `atualizar_item()` - Atualiza dados de item existente
  - `deletar_item()` - Remove item do cardápio

- **CRUD de Pedidos:**
  - `listar_pedidos()` - Lista pedidos com itens e totais
  - `criar_pedido()` - Cria novo pedido selecionando cliente e itens
  - `atualizar_pedido()` - Atualiza status do pedido
  - `deletar_pedido()` - Remove pedido do sistema

- **CRUD de Funcionários:**
  - `listar_funcionarios()` - Lista funcionários com dados completos
  - `criar_funcionario()` - Cadastra novo funcionário
  - `atualizar_funcionario()` - Atualiza dados de funcionário
  - `registrar_entrega()` - Registra entrega e atualiza saldo do motoboy
  - `deletar_funcionario()` - Remove funcionário do sistema

- **Menus:**
  - `menu_crud()` - Menu genérico reutilizável para operações CRUD
  - `main()` - Menu principal do sistema

### `models.py`
Define os modelos SQLAlchemy ORM que representam as tabelas do banco de dados.

**Modelos definidos:**

- **Base** - Classe base declarativa do SQLAlchemy

- **Usuario** (não utilizado no main.py)
  - `id`, `nome`, `email` (único)

- **Endereco**
  - `id`, `cidade`, `bairro`, `rua`, `numero`, `referencia`
  - Relacionamento: um-para-muitos com Cliente

- **Cliente**
  - `id`, `nome`, `codigo_cliente` (único)
  - Relacionamento: muitos-para-um com Endereco, um-para-muitos com Pedido
  - Método: `apresentar()` - Simula apresentação do cliente

- **Item**
  - `id`, `nome`, `valor`, `codigo` (único), `categoria`
  - Campos específicos: `tipo` (Simples/Duplo/Triplo), `adicional`, `tipo_ml`
  - Relacionamento: um-para-muitos com PedidoItem
  - Lógica de preço:
    - Lanches: acréscimo por tipo (Simples: R$0, Duplo: R$4, Triplo: R$6)
    - Bebidas: acréscimo de R$2 se volume > 500ml
  - Método: `calcular_preco_total()` - Calcula preço final com acréscimos

- **Pedido**
  - `id`, `codigo_pedido` (único), `status` (padrão: "Aberto")
  - Relacionamento: muitos-para-um com Cliente, um-para-muitos com PedidoItem
  - Métodos:
    - `adicionar_item()` - Adiciona item ao pedido
    - `calcular_total_pedido()` - Soma total do pedido
    - `pedir()` - Confirma o pedido (status: "Confirmado")

- **PedidoItem** (tabela de associação)
  - `id`, `quantidade`
  - Relacionamento: muitos-para-um com Pedido e Item
  - Método: `calcular_subtotal_pedido()` - Calcula subtotal do item

- **Funcionario**
  - `id`, `nome`, `funcao`, `contrato`, `nivel_acesso`
  - Campos opcionais: `setor`, `turno`, `orcamento_brinde`, `percentual_investido`, `senha_hash`
  - Campos de controle: `numero_entregas`, `saldo`
  - Método: `finalizar_entrega()` - Incrementa entregas e adiciona R$5 ao saldo

### `database.py`
Configuração da conexão com o banco de dados MySQL.

**Componentes:**
- `DATABASE_URL` - String de conexão MySQL (mysql+pymysql://root:root@localhost:3306/app_db)
- `engine` - Engine SQLAlchemy com configurações de echo e future=True
- `SessionLocal` - Factory de sessões do banco de dados

### `requirements.txt`
Dependências Python do projeto:
- `greenlet==3.5.3` - Suporte a coroutines
- `PyMySQL==1.2.0` - Driver MySQL
- `SQLAlchemy==2.0.51` - ORM
- `typing_extensions==4.16.0` - Extensões de typing

### `docker-compose.yml`
Configuração Docker para container MySQL.

**Serviços:**
- **mysql**
  - Imagem: mysql:8.4
  - Credenciais: root/root, app_user/app_password
  - Database: app_db
  - Porta: 3306:3306
  - Volume: mysql_data (persistência)

### `documentation/`
Contém versões documentadas dos arquivos principais com comentários detalhados em português explicando cada função e classe.

## 🔧 Instalação e Configuração

### Pré-requisitos
- Python 3.x instalado
- Docker e Docker Compose instalados
- pip (gerenciador de pacotes Python)

### Passo a passo

1. **Clone ou navegue até o diretório do projeto:**
   ```bash
   cd c:/Users/Kroid/Desktop/POO
   ```

2. **Inicie o container MySQL com Docker:**
   ```bash
   docker-compose up -d
   ```

3. **Crie um ambiente virtual (opcional mas recomendado):**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   ```

4. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Execute a aplicação:**
   ```bash
   python main.py
   ```

## 💻 Como Usar

Ao executar `python main.py`, você verá o menu principal:

```
============================================================
🍔 SISTEMA DE LANCHONETE - SQLALCHEMY CRUD
============================================================
1 - CRUD Clientes
2 - CRUD Itens
3 - CRUD Pedidos
4 - CRUD Funcionários
0 - Sair
```

### Menu Clientes
Gerencie os clientes da lanchonete:
- **1 - Listar clientes**: Visualize todos os clientes cadastrados
- **2 - Criar cliente**: Cadastre novo cliente com endereço completo
- **3 - Atualizar cliente**: Modifique dados de cliente existente
- **4 - Deletar cliente**: Remova cliente do sistema

### Menu Itens
Gerencie o cardápio:
- **1 - Listar itens**: Visualize todos os itens com preços calculados
- **2 - Criar item**: Adicione novo item (lanche/bebida/outro)
- **3 - Atualizar item**: Modifique dados de item existente
- **4 - Deletar item**: Remova item do cardápio

### Menu Pedidos
Gerencie os pedidos:
- **1 - Listar pedidos**: Visualize todos os pedidos com itens e totais
- **2 - Criar pedido**: Crie novo pedido selecionando cliente e itens
- **3 - Atualizar pedido**: Altere status do pedido
- **4 - Deletar pedido**: Remova pedido do sistema

### Menu Funcionários
Gerencie os funcionários:
- **1 - Listar funcionários**: Visualize todos os funcionários
- **2 - Criar funcionário**: Cadastre novo funcionário
- **3 - Atualizar funcionário**: Modifique dados de funcionário
- **4 - Registrar entrega**: Registre entrega e atualize saldo do motoboy
- **5 - Deletar funcionário**: Remova funcionário do sistema

## 🗄️ Estrutura do Banco de Dados

O sistema utiliza as seguintes tabelas:

- **usuarios** - Usuários do sistema (não utilizado atualmente)
- **enderecos** - Endereços de clientes
- **clientes** - Clientes cadastrados
- **itens** - Itens do cardápio
- **pedidos** - Pedidos realizados
- **pedido_itens** - Itens de cada pedido (tabela associativa)
- **funcionarios** - Funcionários da lanchonete

## 📝 Regras de Negócio

### Preços dos Itens
- **Lanches:**
  - Simples: sem acréscimo
  - Duplo: +R$4.00
  - Triplo: +R$6.00
- **Bebidas:**
  - Até 500ml: sem acréscimo
  - Acima de 500ml: +R$2.00

### Entregas
- Cada entrega registrada adiciona R$5.00 ao saldo do motoboy
- O número de entregas é incrementado automaticamente

### Pedidos
- Status padrão: "Aberto"
- Ao confirmar pedido: status muda para "Confirmado"
- O total é calculado somando os subtotais de todos os itens

## 🛠️ Personalização

### Alterar conexão do banco
Edite `database.py` e modifique a `DATABASE_URL`:
```python
DATABASE_URL = "mysql+pymysql://usuario:senha@host:porta/database"
```

### Alterar configurações Docker
Edite `docker-compose.yml` para modificar:
- Senhas do MySQL
- Nome do database
- Portas expostas
- Configurações de volume

## 📄 Licença

Este projeto foi desenvolvido para fins educacionais como parte de um curso de Programação Orientada a Objetos (POO).
