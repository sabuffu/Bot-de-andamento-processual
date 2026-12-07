"""Consulta a última movimentação de um processo na API Pública do DataJud (CNJ).

Uso:
    python consulta.py 0000000-00.0000.8.26.0000
    python consulta.py 00000000000000000000 tjsp   (informando o tribunal)
"""

import os
import re
import sys

import requests
from dotenv import load_dotenv

URL_BASE = "https://api-publica.datajud.cnj.jus.br/api_publica_{tribunal}/_search"

# Quantos segundos esperar pela resposta. O DataJud às vezes é lento, então damos folga.
TEMPO_LIMITE = 90

# Siglas das UFs na ordem do código "TR" usado pela Justiça Estadual (J = 8).
UFS_JUSTICA_ESTADUAL = [
    "ac", "al", "ap", "am", "ba", "ce", "dft", "es", "go", "ma", "mt", "ms", "mg",
    "pa", "pb", "pr", "pe", "pi", "rj", "rn", "rs", "ro", "rr", "sc", "se", "sp", "to",
]


def limpar_numero(numero):
    """Remove pontos, traços e espaços, deixando só os 20 dígitos do número CNJ."""
    digitos = re.sub(r"\D", "", numero)
    if len(digitos) != 20:
        raise ValueError(f"O número do processo deve ter 20 dígitos (recebi {len(digitos)}).")
    return digitos


def descobrir_tribunal(numero):
    """Descobre o tribunal pelo próprio número no padrão CNJ: NNNNNNN-DD.AAAA.J.TR.OOOO.

    O dígito J indica o ramo da Justiça e os dois dígitos TR indicam o tribunal.
    Aqui tratamos os casos mais comuns: Justiça Estadual, Federal e do Trabalho.
    """
    justica = numero[13]
    tr = int(numero[14:16])

    if justica == "8" and 1 <= tr <= len(UFS_JUSTICA_ESTADUAL):
        return "tj" + UFS_JUSTICA_ESTADUAL[tr - 1]
    if justica == "4":
        return f"trf{tr}"
    if justica == "5":
        return f"trt{tr}"
    return None


def buscar_processo(numero, tribunal, chave):
    """Envia a busca ao DataJud e devolve a lista de resultados encontrados."""
    resposta = requests.post(
        URL_BASE.format(tribunal=tribunal),
        headers={
            "Authorization": f"APIKey {chave}",
            "Content-Type": "application/json",
        },
        json={"query": {"match": {"numeroProcesso": numero}}},
        timeout=TEMPO_LIMITE,
    )
    resposta.raise_for_status()  # gera um erro se o tribunal responder com falha
    return resposta.json()["hits"]["hits"]


def movimento_mais_recente(resultados):
    """Junta os movimentos de todos os resultados e devolve o de data mais recente.

    Um mesmo processo pode aparecer mais de uma vez (por exemplo, 1º e 2º grau),
    por isso olhamos todos os resultados.
    """
    movimentos = []
    for resultado in resultados:
        movimentos.extend(resultado["_source"].get("movimentos", []))

    if not movimentos:
        return None
    # As datas vêm no formato ISO (ex.: "2024-03-15T10:30:00.000Z"), que pode ser
    # comparado como texto: a maior string é a data mais recente.
    return max(movimentos, key=lambda m: m.get("dataHora", ""))


def formatar_data(data_iso):
    """Converte "2024-03-15T10:30:00.000Z" em "15/03/2024 10:30"."""
    data, _, hora = data_iso.partition("T")
    ano, mes, dia = data.split("-")
    return f"{dia}/{mes}/{ano} {hora[:5]}".strip()


class ErroConsulta(Exception):
    """Erro com uma mensagem já pronta para mostrar ao usuário."""


def consultar(numero_digitado, tribunal=None, chave=None):
    """Faz a consulta completa e devolve um dicionário com o resultado.

    É usada tanto pela linha de comando (main) quanto pelo bot do Telegram.
    Qualquer problema vira um ErroConsulta com uma explicação em português.
    """
    if chave is None:
        load_dotenv()  # lê as variáveis do arquivo .env
        chave = os.getenv("DATAJUD_API_KEY")
    if not chave:
        raise ErroConsulta("Defina DATAJUD_API_KEY no arquivo .env (veja o .env.example).")

    try:
        numero = limpar_numero(numero_digitado)
    except ValueError as erro:
        raise ErroConsulta(str(erro)) from erro

    tribunal = tribunal.lower() if tribunal else descobrir_tribunal(numero)
    if not tribunal:
        raise ErroConsulta(
            "Não consegui identificar o tribunal pelo número. "
            "Informe a sigla depois do número, ex.: <numero> stj"
        )

    try:
        resultados = buscar_processo(numero, tribunal, chave)
    except requests.Timeout as erro:
        raise ErroConsulta(
            f"O DataJud ({tribunal}) demorou mais de {TEMPO_LIMITE} segundos para responder. "
            "Isso costuma ser instabilidade do CNJ: tente de novo em alguns minutos."
        ) from erro
    except requests.HTTPError as erro:
        status = erro.response.status_code
        if status == 429:
            raise ErroConsulta(
                "O DataJud recusou por excesso de consultas (erro 429). A chave pública é "
                "compartilhada por todo mundo; espere alguns minutos e tente de novo."
            ) from erro
        if status >= 500:
            raise ErroConsulta(
                f"O servidor do DataJud ({tribunal}) está com problemas "
                f"(erro {status}). Não é falha sua: tente de novo mais tarde."
            ) from erro
        raise ErroConsulta(f"Erro ao consultar o DataJud ({tribunal}): {erro}") from erro
    except requests.RequestException as erro:
        raise ErroConsulta(f"Erro ao consultar o DataJud ({tribunal}): {erro}") from erro

    if not resultados:
        raise ErroConsulta(f"Processo {numero} não encontrado no {tribunal.upper()}.")

    movimento = movimento_mais_recente(resultados)
    if not movimento:
        raise ErroConsulta("O processo foi encontrado, mas não tem movimentações registradas.")

    return {"numero": numero, "tribunal": tribunal, "movimento": movimento}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)

    tribunal = sys.argv[2] if len(sys.argv) > 2 else None
    try:
        resultado = consultar(sys.argv[1], tribunal)
    except ErroConsulta as erro:
        sys.exit(str(erro))

    movimento = resultado["movimento"]
    print(f"Processo: {resultado['numero']} ({resultado['tribunal'].upper()})")
    print(f"Última movimentação: {movimento.get('nome', 'sem nome')}")
    print(f"Data: {formatar_data(movimento.get('dataHora', ''))}")


if __name__ == "__main__":
    main()
