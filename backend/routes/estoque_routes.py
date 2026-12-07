from flask import Blueprint, jsonify, request
from services.produto_service import ProdutoService

estoque_bp = Blueprint("estoque", __name__, url_prefix="/api/estoque")


@estoque_bp.route("", methods=["GET"])
def consultar_estoque():
    busca = request.args.get("busca", "")
    categoria = request.args.get("categoria", "")
    status = request.args.get("status", "")
    dados = ProdutoService.obter_resumo_estoque(
        busca=busca, categoria=categoria, status=status
    )
    return jsonify({"sucesso": True, **dados}), 200


@estoque_bp.route("/alertas", methods=["GET"])
def listar_alertas():
    dados = ProdutoService.obter_resumo_estoque()
    return jsonify({"sucesso": True, "alertas": dados["alertas"]}), 200
