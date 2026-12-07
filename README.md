# Bar do Alemão - Controle de Estoque

Sistema web completo de controle de estoque desenvolvido para o **Bar do Alemão (Parmegiana de Itu - Piracicaba)**, com backend em **Python (Flask + SQLite)** e frontend em **HTML, CSS e JavaScript puro**.

## Funcionalidades Principais

- **Autenticação de usuários** com senha criptografada (`Werkzeug`) e token assinado (`itsdangerous`).
- **Consulta de Estoque** com busca, filtros por categoria e status, alertas automáticos para itens abaixo do estoque mínimo e modal de detalhes/edição.
- **Cadastro de Produtos** com suporte a novos cadastros ou movimentação direta em produtos existentes.
- **Movimentações (Entrada e Saída)** com histórico completo, responsável, observação e bloqueio contra saldo negativo.
- **Exportação em CSV** (`UTF-8` compatível com Excel) respeitando os filtros ativos na tela de consulta.

## Estrutura do Projeto

```text
bar-do-alemao/
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── models/
│   │   ├── database.py
│   │   ├── usuario.py
│   │   ├── produto.py
│   │   └── movimentacao.py
│   ├── routes/
│   │   ├── auth_routes.py
│   │   ├── produto_routes.py
│   │   ├── estoque_routes.py
│   │   └── movimentacao_routes.py
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── produto_service.py
│   │   └── movimentacao_service.py
│   └── tests/
│       └── test_api.py
├── frontend/
│   ├── index.html
│   ├── produtos.html
│   ├── estoque.html
│   ├── movimentacoes.html
│   ├── assets/
│   │   ├── faviconAlemao.png
│   │   ├── loginTelaAlemao.png
│   │   └── logo.svg
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
├── requirements.txt
└── README.md
```

## Como Executar

1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

2. Inicie o servidor backend (que também serve o frontend automaticamente):
   ```bash
   python backend/app.py
   ```

3. Acesse no navegador:
   ```text
   http://127.0.0.1:5000
   ```

## Testes Automatizados

Para executar a suíte de testes unitários e de integração da API (usando banco SQLite isolado em memória/temporário):

```bash
python -m unittest discover -s backend/tests -v
```

## Acesso Padrão (Login)

- **Usuário:** `admin` | **Senha:** `admin123` (Administrador)
- **Usuário:** `estoque` | **Senha:** `123456` (Operador de Estoque)

## Endpoints da API

- `GET /api/health` — Verificação de status do servidor
- `POST /api/auth/login` — Autenticação de usuário
- `GET /api/auth/me` — Validação da sessão atual
- `GET /api/estoque` — Consulta de estoque, resumo e alertas de estoque baixo
- `GET /api/estoque/alertas` — Lista apenas produtos abaixo do estoque mínimo
- `GET /api/estoque/exportar` — Exporta relatório de estoque filtrado em CSV
- `GET /api/produtos` — Lista produtos (com filtros de busca, categoria e status)
- `GET /api/produtos/<id>` — Detalhes do produto e últimas movimentações
- `POST /api/produtos` — Cadastra novo produto ou registra movimentação em produto existente
- `PUT /api/produtos/<id>` — Edita dados do produto
- `DELETE /api/produtos/<id>` — Remove produto
- `GET /api/movimentacoes` — Histórico de entradas e saídas
- `POST /api/movimentacoes` — Registra nova entrada ou saída de estoque


Autor: Vitorcgarcia1
