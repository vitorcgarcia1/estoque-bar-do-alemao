from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash
from config import Config
from models.usuario import UsuarioModel


class AuthService:
    @staticmethod
    def _serializer():
        return URLSafeTimedSerializer(Config.SECRET_KEY, salt="bar-do-alemao-auth")

    @staticmethod
    def autenticar(username: str, senha: str) -> dict:
        if not username or not senha:
            raise ValueError("Informe usuário e senha para entrar.")

        usuario = UsuarioModel.buscar_por_username(username)
        if not usuario or not check_password_hash(usuario["senha_hash"], senha):
            raise ValueError("Usuário ou senha inválidos.")

        payload = {
            "id": usuario["id"],
            "nome": usuario["nome"],
            "username": usuario["username"],
            "perfil": usuario["perfil"],
        }
        token = AuthService._serializer().dumps(payload)

        return {
            "token": token,
            "usuario": payload,
        }

    @staticmethod
    def validar_token(token: str):
        if not token:
            return None
        try:
            data = AuthService._serializer().loads(
                token, max_age=Config.TOKEN_EXPIRATION_SECONDS
            )
            usuario = UsuarioModel.buscar_por_id(data["id"])
            return usuario
        except (BadSignature, SignatureExpired, KeyError):
            return None
