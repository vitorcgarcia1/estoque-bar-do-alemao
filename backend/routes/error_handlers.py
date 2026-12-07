from flask import jsonify


def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request(_err):
        return jsonify({"sucesso": False, "erro": "Requisição inválida."}), 400

    @app.errorhandler(404)
    def not_found(_err):
        return jsonify({"sucesso": False, "erro": "Recurso não encontrado."}), 404

    @app.errorhandler(405)
    def method_not_allowed(_err):
        return jsonify({"sucesso": False, "erro": "Método HTTP não permitido."}), 405

    @app.errorhandler(500)
    def internal_server_error(_err):
        return (
            jsonify(
                {
                    "sucesso": False,
                    "erro": "Erro interno no servidor. Tente novamente em instantes.",
                }
            ),
            500,
        )
