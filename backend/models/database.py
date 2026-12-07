from contextlib import contextmanager
import sqlite3
from werkzeug.security import generate_password_hash
from config import Config


def get_connection():
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def database_connection(commit: bool = False):
    """Gerencia o ciclo de vida da conexão SQLite com rollback em falhas e fechamento garantido."""
    conn = get_connection()
    try:
        yield conn
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with database_connection(commit=True) as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                senha_hash TEXT NOT NULL,
                perfil TEXT NOT NULL DEFAULT 'Administrador',
                criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                categoria TEXT NOT NULL,
                quantidade REAL NOT NULL DEFAULT 0,
                unidade TEXT NOT NULL,
                estoque_minimo REAL NOT NULL DEFAULT 0,
                criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                atualizado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS movimentacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                produto_id INTEGER NOT NULL,
                tipo TEXT NOT NULL CHECK (tipo IN ('entrada', 'saida')),
                quantidade REAL NOT NULL,
                observacao TEXT NOT NULL DEFAULT '',
                usuario TEXT NOT NULL DEFAULT 'Administrador',
                criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (produto_id) REFERENCES produtos (id) ON DELETE CASCADE
            )
            """
        )

        _seed_initial_data(cursor)


def _seed_initial_data(cursor):
    cursor.execute("SELECT COUNT(*) AS total FROM usuarios")
    if cursor.fetchone()["total"] == 0:
        usuarios_iniciais = [
            (
                "Administrador",
                "admin",
                generate_password_hash("admin123"),
                "Administrador",
            ),
            (
                "Operador de Estoque",
                "estoque",
                generate_password_hash("123456"),
                "Operador",
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO usuarios (nome, username, senha_hash, perfil)
            VALUES (?, ?, ?, ?)
            """,
            usuarios_iniciais,
        )

    cursor.execute("SELECT COUNT(*) AS total FROM produtos")
    if cursor.fetchone()["total"] == 0:
        produtos_iniciais = [
            ("Batata", "Alimentos", 15, "kg", 5),
            ("Refrigerante", "Bebidas", 10, "unidades", 5),
            ("Água", "Bebidas", 2, "caixas", 3),
            ("Filé Mignon", "Alimentos", 12, "kg", 6),
            ("Chopp Pilsen (Barril)", "Bebidas", 6, "unidades", 3),
        ]
        for nome, categoria, quantidade, unidade, estoque_minimo in produtos_iniciais:
            cursor.execute(
                """
                INSERT INTO produtos (nome, categoria, quantidade, unidade, estoque_minimo)
                VALUES (?, ?, ?, ?, ?)
                """,
                (nome, categoria, quantidade, unidade, estoque_minimo),
            )
            produto_id = cursor.lastrowid
            cursor.execute(
                """
                INSERT INTO movimentacoes (produto_id, tipo, quantidade, observacao, usuario)
                VALUES (?, 'entrada', ?, 'Estoque inicial cadastrado', 'Administrador')
                """,
                (produto_id, quantidade),
            )
