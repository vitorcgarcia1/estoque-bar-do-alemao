from models.produto import ProdutoModel
from models.movimentacao import MovimentacaoModel
from services.validators import sanitizar_texto, validar_numero


class MovimentacaoService:
    @staticmethod
    def listar_movimentacoes(produto_id=None, tipo: str = "", busca: str = ""):
        return MovimentacaoModel.listar(
            produto_id=produto_id, tipo=tipo, busca=busca, limite=200
        )

    @staticmethod
    def registrar_movimentacao(dados: dict, usuario: str = "Administrador"):
        produto_id = dados.get("produto_id")
        tipo = (dados.get("tipo") or "").strip().lower()
        observacao = sanitizar_texto(
            dados.get("observacao"), "Observação", obrigatorio=False, max_len=240
        )

        try:
            produto_id = int(produto_id)
        except (TypeError, ValueError):
            raise ValueError("Selecione um produto válido.")

        if tipo not in ("entrada", "saida"):
            raise ValueError("O tipo deve ser 'entrada' ou 'saida'.")

        quantidade = validar_numero(dados.get("quantidade"), "Quantidade")

        produto = ProdutoModel.buscar_por_id(produto_id)
        if not produto:
            raise LookupError("Produto não encontrado.")

        qtd_atual = float(produto["quantidade"])
        if tipo == "saida":
            if quantidade > qtd_atual:
                raise ValueError(
                    f"Estoque insuficiente para '{produto['nome']}'. Disponível: {produto['quantidade']} {produto['unidade']}."
                )
            nova_qtd = round(qtd_atual - quantidade, 4)
        else:
            nova_qtd = round(qtd_atual + quantidade, 4)

        produto_atualizado = ProdutoModel.atualizar_quantidade(produto_id, nova_qtd)
        mov = MovimentacaoModel.criar(
            produto_id=produto_id,
            tipo=tipo,
            quantidade=quantidade,
            observacao=observacao
            or ("Reposição de estoque" if tipo == "entrada" else "Consumo / saída de estoque"),
            usuario=usuario,
        )

        return {
            "mensagem": f"{'Entrada' if tipo == 'entrada' else 'Saída'} registrada com sucesso!",
            "produto": produto_atualizado,
            "movimentacao": mov,
        }
