import math
import re

CONTROL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]")
UNSAFE_HTML_RE = re.compile(r"[<>]|javascript:|on\w+\s*=", re.IGNORECASE)
CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def sanitizar_texto(
    valor,
    campo: str,
    obrigatorio: bool = True,
    max_len: int = 120,
    minusculo: bool = False,
) -> str:
    texto = "" if valor is None else str(valor)
    texto = CONTROL_CHARS_RE.sub("", texto).strip()

    if obrigatorio and not texto:
        raise ValueError(f"{campo} é obrigatório.")

    if len(texto) > max_len:
        raise ValueError(f"{campo} deve ter no máximo {max_len} caracteres.")

    if UNSAFE_HTML_RE.search(texto):
        raise ValueError(
            f"{campo} contém caracteres ou padrões não permitidos por segurança."
        )

    return texto.lower() if minusculo else texto


def validar_numero(valor, campo: str, permitir_zero: bool = False) -> float:
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"{campo} deve ser um número válido.")

    if not math.isfinite(numero):
        raise ValueError(f"{campo} deve ser um número finito válido.")

    if permitir_zero:
        if numero < 0:
            raise ValueError(f"{campo} não pode ser negativo.")
    else:
        if numero <= 0:
            raise ValueError(f"{campo} deve ser maior que zero.")

    return numero


def neutralizar_formula_csv(valor) -> str:
    texto = "" if valor is None else str(valor)
    if texto and texto.startswith(CSV_FORMULA_PREFIXES):
        return f"'{texto}"
    return texto
