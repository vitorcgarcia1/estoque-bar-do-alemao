from routes.auth_routes import auth_bp
from routes.produto_routes import produto_bp
from routes.estoque_routes import estoque_bp
from routes.movimentacao_routes import movimentacao_bp
from routes.error_handlers import register_error_handlers


def register_routes(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(produto_bp)
    app.register_blueprint(estoque_bp)
    app.register_blueprint(movimentacao_bp)
    register_error_handlers(app)
