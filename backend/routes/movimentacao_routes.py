from flask import Blueprint, jsonify, request
from routes.auth_routes import obter_usuario_requisicao
from services.movimentacao_service import MovimentacaoService

movimentacao_bp = Blueprint("movimentacoes", __name__, url_prefix="/api/movimentacoes")


@movimentacao_bp.route("", methods=["GET"])
def listar_movimentacoes():
    produto_id_raw = request.args.get("produto_id")
    produto_id = int(produto_id_raw) if produto_id_raw and produto_id_raw.isdigit() else None
    tipo = request.args.get("tipo", "")
    busca = request.args.get("busca", "")

    movimentacoes = MovimentacaoService.listar_movimentacoes(
        produto_id=produto_id, tipo=tipo, busca=busca
    )
    return jsonify({"sucesso": True, "movimentacoes": movimentacoes}), 200


@movimentacao_bp.route("", methods=["POST"])
def registrar_movimentacao():
    dados = request.get_json(silent=True) or {}
    usuario = obter_usuario_requisicao()
    try:
        resultado = MovimentacaoService.registrar_movimentacao(dados, usuario=usuario)
        return jsonify({"sucesso": True, **resultado}), 201
    except LookupError as err:
        return jsonify({"sucesso": False, "erro": str(err)}), 404
    except ValueError as err:
        return jsonify({"sucesso": False, "erro": str(err)}), 400
