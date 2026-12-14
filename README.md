# Bot-de-andamento-processual
Bot de telegram/whatsapp que consulta o andamento processual no site do tribunal e retorna em termos simples.

## Como usar (Etapa 1: consulta ao DataJud)

1. Crie e ative um ambiente virtual: `python -m venv venv` e depois `venv\Scripts\activate` (Windows) ou `source venv/bin/activate` (Linux/Mac).
2. Instale as dependências: `pip install -r requirements.txt`
3. Copie `.env.example` para `.env` e coloque a chave pública do DataJud, disponível na [página do CNJ](https://datajud-wiki.cnj.jus.br/api-publica/acesso).
4. Rode informando o número do processo (com ou sem pontos e traços):

```
python consulta.py 0000000-00.0000.8.26.0000
```

O tribunal é descoberto pelo próprio número (Justiça Estadual, Federal e do Trabalho). Para outros ramos, informe a sigla usada no endereço da API: `python consulta.py <numero> stj`.

## Como usar (bot do Telegram)

O bot recebe o número do processo pelo Telegram e responde com a última movimentação, a data e uma explicação em palavras simples. Por enquanto ele só responde quando alguém pergunta: o acompanhamento automático (avisar quando o processo mexer) vem depois, junto com o banco de dados.

### 1. Criar o bot no Telegram e pegar o token

1. No Telegram, procure por **@BotFather** (o perfil oficial tem um selo azul) e abra a conversa.
2. Mande `/newbot`.
3. Escolha um nome de exibição (ex.: `Andamento Processual`) e depois um nome de usuário que termine em `bot` (ex.: `andamento_samuel_bot`).
4. O BotFather responde com um **token**, parecido com `123456789:ABCdefGhIJKlmNoPQRstuVWXyz`. Copie esse token.

> O token funciona como uma senha: quem tiver o token controla o bot. Ele fica só no arquivo `.env`, que o `.gitignore` já impede de ir para o GitHub. Se ele vazar, mande `/revoke` ao BotFather para gerar outro.

### 2. Colocar o token no `.env`

Abra o arquivo `.env` (o mesmo onde já está a chave do DataJud) e acrescente a linha:

```
TELEGRAM_BOT_TOKEN=cole_o_token_aqui
```

### 3. Instalar a nova dependência e ligar o bot

No PowerShell, dentro da pasta do projeto:

```
venv\Scripts\activate
pip install -r requirements.txt
python bot.py
```

Quando aparecer `Bot ligado!`, abra a conversa com o seu bot no Telegram, toque em **Iniciar** e mande um número de processo. Se o tribunal não for descoberto pelo número, mande a sigla depois dele, ex.: `00000000000000000000 stj`.

O bot só funciona enquanto o PowerShell estiver aberto com `python bot.py` rodando. Para desligar, aperte `Ctrl+C`.

### Explicações em linguagem simples

As explicações ficam no arquivo `explicacoes.py`, em uma lista de pares (trecho do nome da movimentação, explicação). Para ensinar uma nova explicação ao bot, basta acrescentar uma linha nessa lista.
