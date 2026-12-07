# Bar do Alemão - Controle de Estoque

Sistema web completo de controle de estoque desenvolvido para o **Bar do Alemão (Parmegiana de Itu - Piracicaba)**, com backend em **Python (Flask + SQLite)** e frontend em **HTML, CSS e JavaScript puro**.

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
│   └── services/
│       ├── auth_service.py
│       ├── produto_service.py
│       └── movimentacao_service.py
├── frontend/
│   ├── index.html
│   ├── produtos.html
│   ├── estoque.html
│   ├── movimentacoes.html
│   ├── assets/
│   │   ├── fachada-login.jpg
│   │   └── logo.svg
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
├── requirements.txt
└── README.md
```

## Como Executar

1. Instale as dependências (caso ainda não estejam instaladas):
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

## Acesso Padrão (Login)

- **Usuário:** `admin` | **Senha:** `admin123` (Administrador)
- **Usuário:** `estoque` | **Senha:** `123456` (Operador de Estoque)

## Endpoints da API

- `POST /api/auth/login` — Autenticação de usuário
- `GET /api/auth/me` — Validação da sessão atual
- `GET /api/estoque` — Consulta de estoque, resumo e alertas de estoque baixo
- `GET /api/produtos` — Lista produtos (com filtros de busca, categoria e status)
- `GET /api/produtos/<id>` — Detalhes do produto e últimas movimentações
- `POST /api/produtos` — Cadastra novo produto ou registra movimentação em produto existente
- `PUT /api/produtos/<id>` — Edita dados do produto
- `DELETE /api/produtos/<id>` — Remove produto
- `GET /api/movimentacoes` — Histórico de entradas e saídas
- `POST /api/movimentacoes` — Registra nova entrada ou saída de estoque


Autor: Vitorcgarcia1
