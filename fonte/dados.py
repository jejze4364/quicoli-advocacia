"""Dados cadastrais da Quicoli Advocacia.

Preencha os campos abaixo com as informações reais. Campos vazios não aparecem no
site, e o gerador lista o que ainda falta. Nunca preencha com dados aproximados:
número de OAB, CNPJ e títulos acadêmicos precisam ser exatos.
"""

DADOS = {
    # Identificação (obrigatórios antes de divulgar o site)
    "oab": "",                 # ex.: "OAB/SP 123.456"
    "cnpj": "",                # ex.: "12.345.678/0001-90"
    "registro_sociedade": "",  # registro da sociedade na OAB, ex.: "OAB/SP nº 45.678"
    "razao_social": "Fernanda Quicoli Sociedade Individual de Advocacia",

    # Contato
    "email": "contato@quicoliadvocacia.com.br",  # confirme que o domínio e a caixa existem
    "telefone": "",            # ex.: "(11) 3000-0000"
    "whatsapp": "",            # só números com DDI e DDD, ex.: "5511990000000"
    "endereco": "",            # ex.: "Av. Paulista, 1000, cj. 101 — Bela Vista"
    "cidade": "",              # ex.: "São Paulo – SP"
    "atendimento": "Segunda a sexta, das 9h às 18h",
    "linkedin": "",            # URL do perfil da Fernanda

    # Fundadora (somente informações verdadeiras e comprováveis)
    "formacao": [],            # ex.: ["Bacharel em Direito pela USP (2012)", "Pós-graduação em Direito Tributário pelo IBET"]
    "experiencia": [],         # ex.: ["Atuação de 2013 a 2020 no escritório X, na área societária"]
    "atuacao_institucional": [],  # comissões, docência, publicações
    "foto": "",                # caminho da foto em assets/, ex.: "assets/fernanda.jpg"

    # LGPD
    "encarregado": "",         # nome e e-mail do encarregado de dados
    "atualizacao_politicas": "10 de dezembro de 2026",
}

OBRIGATORIOS = ["oab", "cnpj", "telefone", "endereco", "cidade"]
