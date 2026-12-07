import os
import sys
import unittest

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from models.produto import ProdutoModel
from models.movimentacao import MovimentacaoModel
from services.validators import (
    neutralizar_formula_csv,
    sanitizar_texto,
    validar_numero,
)


class ValidatorsUnitTestCase(unittest.TestCase):
    def test_sanitizar_texto_valido_e_controle(self):
        self.assertEqual(sanitizar_texto("  Batata\x00  ", "Nome"), "Batata")
        self.assertEqual(
            sanitizar_texto("  KG ", "Unidade", minusculo=True), "kg"
        )
        self.assertEqual(
            sanitizar_texto(None, "Observação", obrigatorio=False), ""
        )

    def test_sanitizar_texto_rejeita_obrigatorio_tamanho_e_xss(self):
        with self.assertRaises(ValueError):
            sanitizar_texto("   ", "Nome")
        with self.assertRaises(ValueError):
            sanitizar_texto("a" * 50, "Nome", max_len=20)
        with self.assertRaises(ValueError):
            sanitizar_texto("<script>alert(1)</script>", "Nome")
        with self.assertRaises(ValueError):
            sanitizar_texto("javascript:alert(1)", "Nome")

    def test_validar_numero_limites_e_invalidos(self):
        self.assertEqual(validar_numero("10.5", "Quantidade"), 10.5)
        self.assertEqual(
            validar_numero("0", "Estoque mínimo", permitir_zero=True), 0.0
        )
        for invalido in ("abc", None, float("nan"), float("inf"), 0, -5):
            with self.assertRaises(ValueError):
                validar_numero(invalido, "Quantidade")
        with self.assertRaises(ValueError):
            validar_numero(-1, "Estoque mínimo", permitir_zero=True)

    def test_neutralizar_formula_csv(self):
        self.assertEqual(neutralizar_formula_csv("Batata"), "Batata")
        self.assertEqual(neutralizar_formula_csv(None), "")
        self.assertEqual(neutralizar_formula_csv("=SUM(A1:A2)"), "'=SUM(A1:A2)")
        self.assertEqual(neutralizar_formula_csv("+123"), "'+123")
        self.assertEqual(neutralizar_formula_csv("@cmd"), "'@cmd")

    def test_formatacao_models(self):
        prod_normal = ProdutoModel.formatar_produto(
            {
                "id": 1,
                "nome": "Batata",
                "categoria": "Alimentos",
                "quantidade": 10.0,
                "unidade": "kg",
                "estoque_minimo": 5.0,
            }
        )
        self.assertEqual(prod_normal["quantidade"], 10)
        self.assertEqual(prod_normal["status"], "normal")

        prod_baixo = ProdutoModel.formatar_produto(
            {
                "id": 2,
                "nome": "Água",
                "categoria": "Bebidas",
                "quantidade": 1.5,
                "unidade": "caixas",
                "estoque_minimo": 3.0,
            }
        )
        self.assertEqual(prod_baixo["quantidade"], 1.5)
        self.assertEqual(prod_baixo["status"], "baixo")

        mov = MovimentacaoModel.formatar_movimentacao(
            {"id": 1, "quantidade": 4.0, "tipo": "entrada"}
        )
        self.assertEqual(mov["quantidade"], 4)


if __name__ == "__main__":
    unittest.main()
