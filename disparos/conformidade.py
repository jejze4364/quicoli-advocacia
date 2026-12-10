"""Verificação automática de conformidade com o Provimento 205/2021 (OAB).

Não substitui a revisão da advogada: aponta termos e padrões que costumam
violar as regras de publicidade da advocacia. Um item com alerta não é enviado.
"""
import re
import unicodedata

# (padrão, motivo)
PROIBIDOS = [
    (r"\bgr[aá]tis\b|\bgratuit[oa]s?\b|\bsem custo\b|\bcortesia\b", "menciona gratuidade"),
    (r"\bdesconto", "menciona desconto"),
    (r"R\$\s?\d|\bhonor[aá]rios? (?:a partir|de apenas|acess[ií]veis)|\bparcel(?:e|amos) em\b|\bnossos? pre[cç]os?\b|\bpre[cç]os? (?:especiais?|acess[ií]veis|a partir)", "menciona preço ou condição de pagamento"),
    (r"\bgarant(?:id[oa]s?|imos|ia de resultado)\b|\b100\s?%", "promete resultado"),
    (r"\bvit[oó]ria|\bganhamos\b|\bconseguimos (?:reverter|recuperar|ganhar)", "cita resultado obtido"),
    (r"\bo melhor\b|\ba melhor\b|\bl[ií]der\b|\bn[uú]mero 1\b|\bmais completo\b", "usa superlativo ou comparação"),
    (r"\bespecialista\b", "usa 'especialista' (só com título que comprove)"),
    (r"\bcontrate\b|\bcontrate-nos\b|\bfeche (?:j[aá]|agora)\b|\b[uú]ltimas vagas\b|\bimperd[ií]vel\b|\bpromo[cç][aã]o\b",
     "convida a contratar (captação de clientela)"),
    (r"\bmeu cliente\b|\bnosso cliente\b|\bum cliente (?:nosso|meu)\b|\bcaso real\b", "cita cliente ou caso concreto"),
    (r"\blastro\b|\bconsultoria financeira\b", "divulga outra atividade junto com a advocacia"),
    (r"\boab\b.{0,20}\blogo|\bselo da oab\b", "usa símbolo da OAB"),
]


def _normalizar(texto):
    return unicodedata.normalize("NFC", texto)


def verificar(texto):
    """Devolve a lista de alertas encontrados no texto (vazia = ok)."""
    t = _normalizar(texto)
    alertas = []
    for padrao, motivo in PROIBIDOS:
        achado = re.search(padrao, t, flags=re.IGNORECASE)
        if achado:
            alertas.append(f"{motivo}: \"{achado.group(0)}\"")
    return alertas


if __name__ == "__main__":
    import sys
    texto = sys.stdin.read()
    problemas = verificar(texto)
    print("\n".join(problemas) if problemas else "Nenhum alerta.")
    sys.exit(1 if problemas else 0)
