from models.database import get_connection


class ProdutoModel:
    @staticmethod
    def formatar_produto(row) -> dict:
        item = dict(row)
        quantidade = float(item["quantidade"])
        estoque_minimo = float(item["estoque_minimo"])
        item["quantidade"] = int(quantidade) if quantidade.is_integer() else quantidade
        item["estoque_minimo"] = (
            int(estoque_minimo) if estoque_minimo.is_integer() else estoque_minimo
        )
        item["status"] = "baixo" if quantidade < estoque_minimo else "normal"
        item["status_label"] = (
            "Estoque Baixo" if item["status"] == "baixo" else "Normal"
        )
        return item

    @staticmethod
    def listar(busca: str = "", categoria: str = "", status: str = ""):
        conn = get_connection()
        try:
            query = """
                SELECT id, nome, categoria, quantidade, unidade, estoque_minimo, criado_em, atualizado_em
                FROM produtos
                WHERE 1=1
            """
            params = []

            if busca:
                query += " AND (LOWER(nome) LIKE LOWER(?) OR LOWER(categoria) LIKE LOWER(?))"
                termo = f"%{busca.strip()}%"
                params.extend([termo, termo])

            if categoria and categoria.lower() != "todas":
                query += " AND LOWER(categoria) = LOWER(?)"
                params.append(categoria.strip())

            query += " ORDER BY id ASC"
            rows = conn.execute(query, params).fetchall()
            produtos = [ProdutoModel.formatar_produto(r) for r in rows]

            if status in ("normal", "baixo"):
                produtos = [p for p in produtos if p["status"] == status]

            return produtos
        finally:
            conn.close()

    @staticmethod
    def buscar_por_id(produto_id: int):
        conn = get_connection()
        try:
            row = conn.execute(
                """
                SELECT id, nome, categoria, quantidade, unidade, estoque_minimo, criado_em, atualizado_em
                FROM produtos
                WHERE id = ?
                """,
                (produto_id,),
            ).fetchone()
            return ProdutoModel.formatar_produto(row) if row else None
        finally:
            conn.close()

    @staticmethod
    def buscar_por_nome(nome: str):
        conn = get_connection()
        try:
            row = conn.execute(
                """
                SELECT id, nome, categoria, quantidade, unidade, estoque_minimo, criado_em, atualizado_em
                FROM produtos
                WHERE LOWER(TRIM(nome)) = LOWER(TRIM(?))
                """,
                (nome,),
            ).fetchone()
            return ProdutoModel.formatar_produto(row) if row else None
        finally:
            conn.close()

    @staticmethod
    def criar(nome: str, categoria: str, quantidade: float, unidade: str, estoque_minimo: float):
        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                INSERT INTO produtos (nome, categoria, quantidade, unidade, estoque_minimo)
                VALUES (?, ?, ?, ?, ?)
                """,
                (nome.strip(), categoria.strip(), quantidade, unidade.strip(), estoque_minimo),
            )
            conn.commit()
            produto_id = cursor.lastrowid
        finally:
            conn.close()
        return ProdutoModel.buscar_por_id(produto_id)

    @staticmethod
    def atualizar(produto_id: int, nome: str, categoria: str, unidade: str, estoque_minimo: float):
        conn = get_connection()
        try:
            conn.execute(
                """
                UPDATE produtos
                SET nome = ?,
                    categoria = ?,
                    unidade = ?,
                    estoque_minimo = ?,
                    atualizado_em = datetime('now', 'localtime')
                WHERE id = ?
                """,
                (nome.strip(), categoria.strip(), unidade.strip(), estoque_minimo, produto_id),
            )
            conn.commit()
        finally:
            conn.close()
        return ProdutoModel.buscar_por_id(produto_id)

    @staticmethod
    def atualizar_quantidade(produto_id: int, nova_quantidade: float):
        conn = get_connection()
        try:
            conn.execute(
                """
                UPDATE produtos
                SET quantidade = ?,
                    atualizado_em = datetime('now', 'localtime')
                WHERE id = ?
                """,
                (nova_quantidade, produto_id),
            )
            conn.commit()
        finally:
            conn.close()
        return ProdutoModel.buscar_por_id(produto_id)

    @staticmethod
    def excluir(produto_id: int) -> bool:
        conn = get_connection()
        try:
            cursor = conn.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()
