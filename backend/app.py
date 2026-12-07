import os
import sys

# Garante que imports relativos a backend/ funcionem independente do diretório de execução
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from config import Config, FRONTEND_DIR
from models.database import init_db
from routes import register_routes


def create_app() -> Flask:
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    init_db()
    register_routes(app)

    @app.after_request
    def apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"sucesso": True, "status": "online", "sistema": "Bar do Alemão - Controle de Estoque"}), 200

    # Serve os arquivos estáticos do frontend diretamente na mesma origem
    @app.route("/")
    def serve_index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.route("/<path:filename>")
    def serve_frontend(filename):
        full_path = os.path.join(FRONTEND_DIR, filename)
        if os.path.isfile(full_path):
            return send_from_directory(FRONTEND_DIR, filename)
        return jsonify({"sucesso": False, "erro": "Recurso não encontrado."}), 404

    return app


app = create_app()


if __name__ == "__main__":
    print(f"Bar do Alemão - Controle de Estoque rodando em http://{Config.HOST}:{Config.PORT}")
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
