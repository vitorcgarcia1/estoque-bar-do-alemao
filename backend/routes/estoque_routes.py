import csv
import io
from flask import Blueprint, Response, jsonify, request
from services.produto_service import ProdutoService
from services.validators import neutralizar_formula_csv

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


@estoque_bp.route("/exportar", methods=["GET"])
def exportar_estoque_csv():
    busca = request.args.get("busca", "")
    categoria = request.args.get("categoria", "")
    status = request.args.get("status", "")
    dados = ProdutoService.obter_resumo_estoque(
        busca=busca, categoria=categoria, status=status
    )

    buffer = io.StringIO()
    buffer.write("\ufeff")  # UTF-8 BOM para abrir acentos corretamente no Excel
    writer = csv.writer(buffer, delimiter=";")
    writer.writerow(
        ["Produto", "Categoria", "Quantidade Atual", "Unidade", "Estoque Mínimo", "Status"]
    )
    for item in dados["itens"]:
        writer.writerow(
            [
                neutralizar_formula_csv(item["nome"]),
                neutralizar_formula_csv(item["categoria"]),
                item["quantidade"],
                neutralizar_formula_csv(item["unidade"]),
                item["estoque_minimo"],
                neutralizar_formula_csv(item["status_label"]),
            ]
        )

    return Response(
        buffer.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": "attachment; filename=estoque_bar_do_alemao.csv"
        },
    )
