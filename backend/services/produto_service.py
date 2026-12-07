from models.produto import ProdutoModel
from models.movimentacao import MovimentacaoModel
from services.validators import sanitizar_texto, validar_numero


class ProdutoService:
    @staticmethod
    def listar_produtos(busca: str = "", categoria: str = "", status: str = ""):
        return ProdutoModel.listar(busca=busca, categoria=categoria, status=status)

    @staticmethod
    def obter_resumo_estoque(busca: str = "", categoria: str = "", status: str = ""):
        todos = ProdutoModel.listar()
        filtrados = ProdutoModel.listar(busca=busca, categoria=categoria, status=status)
        alertas = [p for p in todos if p["status"] == "baixo"]
        categorias = sorted({p["categoria"] for p in todos})

        return {
            "itens": filtrados,
            "resumo": {
                "total_produtos": len(todos),
                "estoque_normal": len(todos) - len(alertas),
                "estoque_baixo": len(alertas),
            },
            "alertas": alertas,
            "categorias": categorias,
        }

    @staticmethod
    def buscar_detalhes(produto_id: int):
        produto = ProdutoModel.buscar_por_id(produto_id)
        if not produto:
            raise LookupError("Produto não encontrado.")
        movimentacoes = MovimentacaoModel.listar(produto_id=produto_id, limite=20)
        return {
            "produto": produto,
            "movimentacoes": movimentacoes,
        }

    @staticmethod
    def cadastrar_ou_movimentar(dados: dict, usuario: str = "Administrador"):
        nome = sanitizar_texto(dados.get("nome"), "Nome do produto", max_len=100)
        categoria = sanitizar_texto(dados.get("categoria"), "Categoria", max_len=60)
        unidade = sanitizar_texto(
            dados.get("unidade"), "Unidade de medida", max_len=30, minusculo=True
        )
        observacao = sanitizar_texto(
            dados.get("observacao"), "Observação", obrigatorio=False, max_len=240
        )
        tipo_mov = (dados.get("tipo_movimentacao") or "entrada").strip().lower()

        if tipo_mov not in ("entrada", "saida"):
            raise ValueError("Tipo de movimentação deve ser 'entrada' ou 'saida'.")

        quantidade = validar_numero(dados.get("quantidade"), "Quantidade")
        estoque_minimo = validar_numero(
            dados.get("estoque_minimo"), "Estoque mínimo", permitir_zero=True
        )

        existente = ProdutoModel.buscar_por_nome(nome)

        if existente:
            qtd_atual = float(existente["quantidade"])
            if tipo_mov == "saida":
                if quantidade > qtd_atual:
                    raise ValueError(
                        f"Estoque insuficiente para '{existente['nome']}'. Disponível: {existente['quantidade']} {existente['unidade']}."
                    )
                nova_qtd = round(qtd_atual - quantidade, 4)
            else:
                nova_qtd = round(qtd_atual + quantidade, 4)

            ProdutoModel.atualizar(
                existente["id"],
                nome=existente["nome"],
                categoria=categoria,
                unidade=unidade,
                estoque_minimo=estoque_minimo,
            )
            produto_atualizado = ProdutoModel.atualizar_quantidade(
                existente["id"], nova_qtd
            )
            mov = MovimentacaoModel.criar(
                produto_id=existente["id"],
                tipo=tipo_mov,
                quantidade=quantidade,
                observacao=observacao
                or f"{'Entrada' if tipo_mov == 'entrada' else 'Saída'} registrada via cadastro de produto",
                usuario=usuario,
            )
            return {
                "acao": "movimentado",
                "mensagem": f"Movimentação de {'entrada' if tipo_mov == 'entrada' else 'saída'} registrada para {produto_atualizado['nome']}!",
                "produto": produto_atualizado,
                "movimentacao": mov,
            }

        if tipo_mov == "saida":
            raise ValueError(
                "Não é possível registrar saída para um produto ainda não cadastrado. Selecione 'Entrada' para criar o produto."
            )

        novo_produto = ProdutoModel.criar(
            nome=nome,
            categoria=categoria,
            quantidade=quantidade,
            unidade=unidade,
            estoque_minimo=estoque_minimo,
        )
        mov = MovimentacaoModel.criar(
            produto_id=novo_produto["id"],
            tipo="entrada",
            quantidade=quantidade,
            observacao=observacao or "Cadastro inicial do produto",
            usuario=usuario,
        )
        return {
            "acao": "criado",
            "mensagem": "Produto cadastrado com sucesso!",
            "produto": novo_produto,
            "movimentacao": mov,
        }

    @staticmethod
    def atualizar_produto(produto_id: int, dados: dict):
        existente = ProdutoModel.buscar_por_id(produto_id)
        if not existente:
            raise LookupError("Produto não encontrado.")

        nome = sanitizar_texto(
            dados.get("nome", existente["nome"]), "Nome do produto", max_len=100
        )
        categoria = sanitizar_texto(
            dados.get("categoria", existente["categoria"]), "Categoria", max_len=60
        )
        unidade = sanitizar_texto(
            dados.get("unidade", existente["unidade"]),
            "Unidade de medida",
            max_len=30,
            minusculo=True,
        )
        estoque_minimo = validar_numero(
            dados.get("estoque_minimo", existente["estoque_minimo"]),
            "Estoque mínimo",
            permitir_zero=True,
        )

        outro = ProdutoModel.buscar_por_nome(nome)
        if outro and outro["id"] != produto_id:
            raise ValueError(f"Já existe outro produto cadastrado com o nome '{nome}'.")

        return ProdutoModel.atualizar(
            produto_id=produto_id,
            nome=nome,
            categoria=categoria,
            unidade=unidade,
            estoque_minimo=estoque_minimo,
        )

    @staticmethod
    def excluir_produto(produto_id: int):
        excluido = ProdutoModel.excluir(produto_id)
        if not excluido:
            raise LookupError("Produto não encontrado.")
        return True
