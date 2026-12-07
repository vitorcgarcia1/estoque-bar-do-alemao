from models.database import get_connection


class UsuarioModel:
    @staticmethod
    def buscar_por_username(username: str):
        conn = get_connection()
        try:
            row = conn.execute(
                """
                SELECT id, nome, username, senha_hash, perfil, criado_em
                FROM usuarios
                WHERE LOWER(username) = LOWER(?)
                """,
                (username.strip(),),
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    @staticmethod
    def buscar_por_id(usuario_id: int):
        conn = get_connection()
        try:
            row = conn.execute(
                """
                SELECT id, nome, username, perfil, criado_em
                FROM usuarios
                WHERE id = ?
                """,
                (usuario_id,),
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()
