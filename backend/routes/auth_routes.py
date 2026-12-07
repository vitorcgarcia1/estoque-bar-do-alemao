from flask import Blueprint, jsonify, request
from services.auth_service import AuthService

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def obter_usuario_requisicao() -> str:
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header.split(" ", 1)[1].strip()
        usuario = AuthService.validar_token(token)
        if usuario:
            return usuario["nome"]
    return "Administrador"


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True) or {}
    username = (dados.get("username") or dados.get("usuario") or "").strip()
    senha = dados.get("senha") or ""

    try:
        resultado = AuthService.autenticar(username, senha)
        return jsonify({"sucesso": True, **resultado}), 200
    except ValueError as err:
        return jsonify({"sucesso": False, "erro": str(err)}), 401


@auth_bp.route("/me", methods=["GET"])
def me():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return jsonify({"sucesso": False, "erro": "Token não informado."}), 401

    token = auth_header.split(" ", 1)[1].strip()
    usuario = AuthService.validar_token(token)
    if not usuario:
        return jsonify({"sucesso": False, "erro": "Sessão expirada ou inválida."}), 401

    return jsonify({"sucesso": True, "usuario": usuario}), 200


@auth_bp.route("/logout", methods=["POST"])
def logout():
    return jsonify({"sucesso": True, "mensagem": "Sessão encerrada."}), 200
