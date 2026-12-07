"""Bot do Telegram que responde com a última movimentação de um processo.

Como funciona:
    1. A pessoa manda o número do processo para o bot (com ou sem pontos e traços).
    2. O bot consulta o DataJud usando as funções do consulta.py.
    3. O bot responde com a última movimentação, a data e uma explicação simples.

Para rodar:
    python bot.py

O bot fica ligado enquanto a janela do terminal estiver aberta (Ctrl+C para parar).
"""

import asyncio
import html
import logging
import os
import re

from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from consulta import ErroConsulta, consultar, formatar_data
from explicacoes import explicar

# Mostra no terminal o que o bot está fazendo (útil para acompanhar e achar erros).
logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)
# A biblioteca httpx registra cada conexão com o Telegram; deixamos só os avisos.
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("bot")

BOAS_VINDAS = (
    "Olá! Eu consulto o andamento de processos judiciais no DataJud (CNJ).\n\n"
    "Me mande o número do processo, com ou sem pontos e traços, por exemplo:\n"
    "0000000-00.0000.8.26.0000\n\n"
    "Se eu não descobrir o tribunal sozinho, mande a sigla depois do número, "
    "por exemplo: 00000000000000000000 stj"
)


def montar_resposta(resultado):
    """Transforma o resultado da consulta em uma mensagem amigável (em HTML)."""
    movimento = resultado["movimento"]
    nome = movimento.get("nome", "sem nome")

    linhas = [
        f"<b>Processo:</b> {resultado['numero']} ({resultado['tribunal'].upper()})",
        f"<b>Última movimentação:</b> {html.escape(nome)}",
        f"<b>Data:</b> {formatar_data(movimento.get('dataHora', ''))}",
    ]

    # Alguns movimentos trazem detalhes extras, ex.: "tipo de documento: Petição".
    for complemento in movimento.get("complementosTabelados", []):
        descricao = complemento.get("descricao", "").replace("_", " ")
        valor = complemento.get("nome", "")
        if valor:
            linhas.append(f"<b>Detalhe:</b> {html.escape(descricao)}: {html.escape(valor)}")

    explicacao = explicar(nome)
    if explicacao:
        linhas.append("")
        linhas.append(f"💬 <b>Em palavras simples:</b> {html.escape(explicacao)}")

    return "\n".join(linhas)


async def comando_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responde aos comandos /start e /ajuda."""
    await update.message.reply_text(BOAS_VINDAS)


async def receber_mensagem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recebe o texto, consulta o processo e responde."""
    texto = update.message.text.strip()

    # Separa o número da sigla opcional do tribunal (ex.: "0000... stj").
    partes = texto.split()
    tribunal = None
    if len(partes) > 1 and re.fullmatch(r"[A-Za-z]+\d*", partes[-1]):
        tribunal = partes.pop()
    numero = " ".join(partes)

    # Sem nenhum dígito, provavelmente não é um número de processo.
    if not re.search(r"\d", numero):
        await update.message.reply_text(BOAS_VINDAS)
        return

    await update.message.reply_text("🔎 Consultando o DataJud, isso pode levar alguns segundos...")
    await update.message.chat.send_action(ChatAction.TYPING)

    log.info("Consulta recebida: %s (tribunal: %s)", numero, tribunal or "automático")
    try:
        # A consulta usa a biblioteca requests, que "trava" enquanto espera a resposta.
        # asyncio.to_thread a executa em paralelo, assim o bot continua atendendo
        # outras pessoas enquanto o DataJud responde.
        resultado = await asyncio.to_thread(
            consultar, numero, tribunal, context.bot_data["chave_datajud"]
        )
    except ErroConsulta as erro:
        log.info("Consulta terminou com aviso: %s", erro)
        await update.message.reply_text(f"⚠️ {erro}")
        return
    except Exception:
        log.exception("Erro inesperado na consulta")
        await update.message.reply_text(
            "⚠️ Aconteceu um erro inesperado. Tente de novo em alguns minutos."
        )
        return

    log.info(
        "Consulta concluída: %s (%s) -> %s",
        resultado["numero"], resultado["tribunal"].upper(), resultado["movimento"].get("nome"),
    )
    await update.message.reply_text(montar_resposta(resultado), parse_mode=ParseMode.HTML)


def main():
    load_dotenv()  # lê as variáveis do arquivo .env
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chave_datajud = os.getenv("DATAJUD_API_KEY")
    if not token:
        raise SystemExit("Defina TELEGRAM_BOT_TOKEN no arquivo .env (veja o .env.example).")
    if not chave_datajud:
        raise SystemExit("Defina DATAJUD_API_KEY no arquivo .env (veja o .env.example).")

    app = Application.builder().token(token).build()
    app.bot_data["chave_datajud"] = chave_datajud

    app.add_handler(CommandHandler(["start", "ajuda", "help"], comando_start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receber_mensagem))

    log.info("Bot ligado! Abra o Telegram e mande um número de processo. Ctrl+C para parar.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
