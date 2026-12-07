from models.database import get_connection


class MovimentacaoModel:
    @staticmethod
    def formatar_movimentacao(row) -> dict:
        item = dict(row)
        qtd = float(item["quantidade"])
        item["quantidade"] = int(qtd) if qtd.is_integer() else qtd
        return item

    @staticmethod
    def listar(produto_id=None, tipo: str = "", busca: str = "", limite: int = 100):
        conn = get_connection()
        try:
            query = """
                SELECT
                    m.id,
                    m.produto_id,
                    p.nome AS produto_nome,
                    p.categoria AS produto_categoria,
                    p.unidade AS produto_unidade,
                    m.tipo,
                    m.quantidade,
                    m.observacao,
                    m.usuario,
                    m.criado_em
                FROM movimentacoes m
                INNER JOIN produtos p ON p.id = m.produto_id
                WHERE 1=1
            """
            params = []

            if produto_id is not None:
                query += " AND m.produto_id = ?"
                params.append(produto_id)

            if tipo in ("entrada", "saida"):
                query += " AND m.tipo = ?"
                params.append(tipo)

            if busca:
                query += " AND (LOWER(p.nome) LIKE LOWER(?) OR LOWER(m.observacao) LIKE LOWER(?) OR LOWER(m.usuario) LIKE LOWER(?))"
                termo = f"%{busca.strip()}%"
                params.extend([termo, termo, termo])

            query += " ORDER BY m.id DESC LIMIT ?"
            params.append(limite)

            rows = conn.execute(query, params).fetchall()
            return [MovimentacaoModel.formatar_movimentacao(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def criar(
        produto_id: int,
        tipo: str,
        quantidade: float,
        observacao: str = "",
        usuario: str = "Administrador",
    ):
        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                INSERT INTO movimentacoes (produto_id, tipo, quantidade, observacao, usuario)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    produto_id,
                    tipo,
                    quantidade,
                    (observacao or "").strip(),
                    (usuario or "Administrador").strip(),
                ),
            )
            conn.commit()
            mov_id = cursor.lastrowid

            row = conn.execute(
                """
                SELECT
                    m.id,
                    m.produto_id,
                    p.nome AS produto_nome,
                    p.categoria AS produto_categoria,
                    p.unidade AS produto_unidade,
                    m.tipo,
                    m.quantidade,
                    m.observacao,
                    m.usuario,
                    m.criado_em
                FROM movimentacoes m
                INNER JOIN produtos p ON p.id = m.produto_id
                WHERE m.id = ?
                """,
                (mov_id,),
            ).fetchone()
            return MovimentacaoModel.formatar_movimentacao(row)
        finally:
            conn.close()
