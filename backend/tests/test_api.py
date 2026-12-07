import os
import sys
import tempfile
import unittest

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)


class BarDoAlemaoApiTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(self.db_fd)
        os.environ["DATABASE_PATH"] = self.db_path

        from config import Config
        Config.DATABASE_PATH = self.db_path

        from app import create_app
        self.app = create_app()
        self.client = self.app.test_client()

        resp = self.client.post(
            "/api/auth/login",
            json={"username": "admin", "senha": "admin123"},
        )
        self.token = resp.get_json()["token"]
        self.auth_headers = {"Authorization": f"Bearer {self.token}"}

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_health_endpoint(self):
        resp = self.client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["status"], "online")

    def test_login_invalido_e_valido(self):
        resp_erro = self.client.post(
            "/api/auth/login",
            json={"username": "admin", "senha": "errada"},
        )
        self.assertEqual(resp_erro.status_code, 401)

        resp_me = self.client.get("/api/auth/me", headers=self.auth_headers)
        self.assertEqual(resp_me.status_code, 200)
        self.assertEqual(resp_me.get_json()["usuario"]["username"], "admin")

    def test_alerta_estoque_baixo_inicial(self):
        resp = self.client.get("/api/estoque")
        self.assertEqual(resp.status_code, 200)
        dados = resp.get_json()
        self.assertEqual(dados["resumo"]["total_produtos"], 5)
        self.assertEqual(dados["resumo"]["estoque_baixo"], 1)
        self.assertEqual(dados["alertas"][0]["nome"], "Água")

    def test_cadastro_movimentacao_e_bloqueio_saldo_negativo(self):
        resp_criacao = self.client.post(
            "/api/produtos",
            headers=self.auth_headers,
            json={
                "nome": "Arroz",
                "categoria": "Alimentos",
                "quantidade": 20,
                "unidade": "kg",
                "estoque_minimo": 5,
                "tipo_movimentacao": "entrada",
            },
        )
        self.assertEqual(resp_criacao.status_code, 201)
        produto_id = resp_criacao.get_json()["produto"]["id"]

        resp_saida_invalida = self.client.post(
            "/api/movimentacoes",
            headers=self.auth_headers,
            json={"produto_id": produto_id, "tipo": "saida", "quantidade": 50},
        )
        self.assertEqual(resp_saida_invalida.status_code, 400)

        resp_saida = self.client.post(
            "/api/movimentacoes",
            headers=self.auth_headers,
            json={
                "produto_id": produto_id,
                "tipo": "saida",
                "quantidade": 17,
                "observacao": "Preparo cozinha",
            },
        )
        self.assertEqual(resp_saida.status_code, 201)
        produto_atualizado = resp_saida.get_json()["produto"]
        self.assertEqual(produto_atualizado["quantidade"], 3)
        self.assertEqual(produto_atualizado["status"], "baixo")

    def test_edicao_e_exclusao_produto(self):
        resp_lista = self.client.get("/api/produtos")
        produto_id = resp_lista.get_json()["produtos"][0]["id"]

        resp_put = self.client.put(
            f"/api/produtos/{produto_id}",
            headers=self.auth_headers,
            json={"estoque_minimo": 10},
        )
        self.assertEqual(resp_put.status_code, 200)
        self.assertEqual(resp_put.get_json()["produto"]["estoque_minimo"], 10)

        resp_del = self.client.delete(
            f"/api/produtos/{produto_id}",
            headers=self.auth_headers,
        )
        self.assertEqual(resp_del.status_code, 200)

    def test_exportacao_csv_estoque(self):
        resp = self.client.get("/api/estoque/exportar")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("text/csv", resp.content_type)
        conteudo = resp.data.decode("utf-8-sig")
        self.assertIn("Produto;Categoria;Quantidade Atual", conteudo)
        self.assertIn("Batata;Alimentos", conteudo)
        self.assertIn("Água;Bebidas", conteudo)

    def test_sanitizacao_seguranca_e_headers_http(self):
        resp_xss = self.client.post(
            "/api/produtos",
            headers=self.auth_headers,
            json={
                "nome": "<script>alert(1)</script>",
                "categoria": "Alimentos",
                "quantidade": 5,
                "unidade": "kg",
                "estoque_minimo": 1,
                "tipo_movimentacao": "entrada",
            },
        )
        self.assertEqual(resp_xss.status_code, 400)
        self.assertIn("segurança", resp_xss.get_json()["erro"].lower())

        resp_health = self.client.get("/api/health")
        self.assertEqual(resp_health.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(resp_health.headers.get("X-Frame-Options"), "DENY")

        from services.validators import neutralizar_formula_csv
        self.assertEqual(neutralizar_formula_csv("=CMD('calc')"), "'=CMD('calc')")


if __name__ == "__main__":
    unittest.main()
