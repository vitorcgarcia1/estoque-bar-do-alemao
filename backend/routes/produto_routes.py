from flask import Blueprint, jsonify, request
from routes.auth_routes import obter_usuario_requisicao
from services.produto_service import ProdutoService

produto_bp = Blueprint("produtos", __name__, url_prefix="/api/produtos")


@produto_bp.route("", methods=["GET"])
def listar_produtos():
    busca = request.args.get("busca", "")
    categoria = request.args.get("categoria", "")
    status = request.args.get("status", "")
    produtos = ProdutoService.listar_produtos(
        busca=busca, categoria=categoria, status=status
    )
    return jsonify({"sucesso": True, "produtos": produtos}), 200


@produto_bp.route("/<int:produto_id>", methods=["GET"])
def detalhes_produto(produto_id: int):
    try:
        detalhes = ProdutoService.buscar_detalhes(produto_id)
        return jsonify({"sucesso": True, **detalhes}), 200
    except LookupError as err:
        return jsonify({"sucesso": False, "erro": str(err)}), 404


@produto_bp.route("", methods=["POST"])
def criar_ou_movimentar_produto():
    dados = request.get_json(silent=True) or {}
    usuario = obter_usuario_requisicao()
    try:
        resultado = ProdutoService.cadastrar_ou_movimentar(dados, usuario=usuario)
        status_code = 201 if resultado["acao"] == "criado" else 200
        return jsonify({"sucesso": True, **resultado}), status_code
    except ValueError as err:
        return jsonify({"sucesso": False, "erro": str(err)}), 400


@produto_bp.route("/<int:produto_id>", methods=["PUT"])
def atualizar_produto(produto_id: int):
    dados = request.get_json(silent=True) or {}
    try:
        produto = ProdutoService.atualizar_produto(produto_id, dados)
        return jsonify(
            {
                "sucesso": True,
                "mensagem": "Produto atualizado com sucesso!",
                "produto": produto,
            }
        ), 200
    except LookupError as err:
        return jsonify({"sucesso": False, "erro": str(err)}), 404
    except ValueError as err:
        return jsonify({"sucesso": False, "erro": str(err)}), 400


@produto_bp.route("/<int:produto_id>", methods=["DELETE"])
def excluir_produto(produto_id: int):
    try:
        ProdutoService.excluir_produto(produto_id)
        return jsonify(
            {"sucesso": True, "mensagem": "Produto excluído com sucesso!"}
        ), 200
    except LookupError as err:
        return jsonify({"sucesso": False, "erro": str(err)}), 404
