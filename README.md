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
