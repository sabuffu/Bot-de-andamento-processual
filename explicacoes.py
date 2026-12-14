"""Traduz o nome técnico de uma movimentação para linguagem simples.

Os tribunais usam nomes padronizados pelo CNJ (por exemplo, "Conclusão" ou
"Juntada de Petição"). Aqui guardamos uma explicação curta para os mais comuns.
A busca é por trecho do nome, sem diferenciar maiúsculas e acentos, e a
primeira regra que combinar é usada. Para melhorar o bot, basta acrescentar
novas linhas à lista EXPLICACOES.
"""

import unicodedata

# (trecho do nome da movimentação, explicação em linguagem simples)
# A ordem importa: coloque os trechos mais específicos antes dos mais gerais.
EXPLICACOES = [
    ("desarquivamento", "O processo foi tirado do arquivo e voltou a andar."),
    ("transito em julgado", "A decisão ficou definitiva: não cabe mais recurso."),
    ("baixa definitiva", "O processo foi encerrado e saiu da lista de processos ativos."),
    ("arquivamento", "O processo foi arquivado (guardado). Em geral, isso significa que terminou."),
    ("arquivado", "O processo foi arquivado (guardado). Em geral, isso significa que terminou."),
    ("conclusao", "O processo foi enviado ao juiz, que vai analisar e tomar uma decisão."),
    ("concluso", "O processo foi enviado ao juiz, que vai analisar e tomar uma decisão."),
    ("mero expediente", "O juiz deu uma ordem simples para o processo continuar andando."),
    ("despacho", "O juiz deu uma ordem simples para o processo continuar andando."),
    ("procedencia em parte", "O juiz deu razão em parte a quem entrou com a ação."),
    ("improcedencia", "O juiz decidiu contra o pedido de quem entrou com a ação."),
    ("procedencia", "O juiz decidiu a favor do pedido de quem entrou com a ação."),
    ("homologa", "O juiz aprovou oficialmente um acordo ou pedido das partes."),
    ("extincao", "O processo foi encerrado pelo juiz."),
    ("sentenca", "O juiz deu a decisão final desta fase do processo."),
    ("julgamento", "O processo foi julgado: saiu uma decisão sobre o pedido."),
    ("liminar", "O juiz decidiu um pedido urgente, antes da decisão final."),
    ("tutela", "O juiz decidiu um pedido urgente, antes da decisão final."),
    ("decisao", "O juiz tomou uma decisão sobre algum ponto do processo."),
    ("acordao", "Os desembargadores ou ministros publicaram a decisão do julgamento."),
    ("audiencia", "Há movimento relacionado a uma audiência (encontro com o juiz)."),
    ("pauta", "O processo foi colocado na lista de julgamentos de uma sessão."),
    ("peticao", "Uma das partes (ou o advogado) enviou um pedido ou manifestação."),
    ("juntada", "Um documento foi anexado ao processo."),
    ("publicacao", "Uma decisão ou intimação saiu no Diário da Justiça (ficou oficial)."),
    ("disponibilizacao", "Um texto foi enviado ao Diário da Justiça para publicação."),
    ("intimacao", "Alguém foi avisado oficialmente para tomar conhecimento ou fazer algo."),
    ("citacao", "A parte contrária foi chamada oficialmente para participar do processo."),
    ("mandado", "Foi emitida uma ordem para um oficial de justiça cumprir."),
    ("expedicao", "O cartório emitiu um documento (carta, ofício, mandado etc.)."),
    ("decurso", "Terminou um prazo sem que alguém se manifestasse."),
    ("prazo", "Começou ou terminou um prazo para alguém se manifestar."),
    ("recurso", "Alguém pediu para uma instância superior rever a decisão."),
    ("apelacao", "Alguém pediu para o tribunal rever a sentença."),
    ("agravo", "Alguém recorreu de uma decisão tomada durante o processo."),
    ("embargos", "Alguém questionou uma decisão (por exemplo, pedindo esclarecimento)."),
    ("remessa", "O processo foi enviado para outro setor ou órgão."),
    ("recebimento", "O processo chegou a um novo setor ou órgão."),
    ("redistribuicao", "O processo mudou de vara ou de juiz responsável."),
    ("distribuicao", "O processo foi registrado e enviado para uma vara ou juiz."),
    ("suspensao", "O processo foi pausado temporariamente."),
    ("pagamento", "Houve movimento relacionado a um pagamento."),
    ("alvara", "Foi liberada uma autorização (por exemplo, para sacar dinheiro)."),
    ("calculo", "Foram feitos ou pedidos cálculos de valores."),
    ("pericia", "Há movimento relacionado a uma perícia (análise de um especialista)."),
]


def _normalizar(texto):
    """Deixa o texto em minúsculas e sem acentos, para comparar com facilidade."""
    sem_acento = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sem_acento if not unicodedata.combining(c)).lower()


def explicar(nome_movimento):
    """Devolve a explicação simples do movimento, ou None se não houver."""
    nome = _normalizar(nome_movimento or "")
    for trecho, explicacao in EXPLICACOES:
        if trecho in nome:
            return explicacao
    return None
