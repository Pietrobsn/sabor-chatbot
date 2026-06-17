# Sabor ChatBot

Chatbot para WhatsApp Cloud API com respostas locais e IA opcional. Ele recebe mensagens no webhook `/webhook`, usa um perfil editavel do negocio e responde pelo endpoint oficial de mensagens do WhatsApp.

## O que ja vem pronto

- Webhook de verificacao da Meta (`GET /webhook`).
- Recebimento de mensagens (`POST /webhook`).
- Resposta com OpenAI Responses API quando `AI_ENABLED=true`.
- Memoria curta por contato em SQLite.
- Deduplicacao por `message_id`.
- Validacao opcional da assinatura `X-Hub-Signature-256`.
- Perfil do negocio em `data/business_profile.json`.
- Respostas comuns sem chamada de IA para reduzir custo.
- Endpoint local para testar conversa sem WhatsApp (`POST /chat/test`).
- Estatisticas simples de atendimento (`GET /stats`).
- Templates para loja, servicos e suplementos em `data/templates/`.

## Como rodar no Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Depois edite o `.env` com suas chaves reais.

## Variaveis principais

- `OPENAI_API_KEY`: chave da OpenAI.
- `AI_ENABLED`: deixe `false` para custo zero de IA; coloque `true` para usar IA em perguntas abertas.
- `OPENAI_MODEL`: modelo usado para responder. O padrao economico e `gpt-5.4-nano`.
- `AI_MAX_OUTPUT_TOKENS`: limite do tamanho das respostas da IA.
- `VERIFY_TOKEN`: token secreto que voce tambem coloca no painel da Meta.
- `WHATSAPP_TOKEN`: token de acesso da WhatsApp Cloud API.
- `WHATSAPP_PHONE_NUMBER_ID`: ID do numero remetente no painel da Meta.
- `WHATSAPP_API_VERSION`: versao da Graph API, por exemplo `v25.0`.
- `META_APP_SECRET`: segredo do app Meta para validar a assinatura do webhook.
- `STATIC_ROUTER_ENABLED`: liga respostas simples sem IA para baixar custo.
- `ADMIN_TOKEN`: opcional; se preencher, protege endpoints de teste/admin com `X-Admin-Token`.

## Ligar no WhatsApp

1. Crie ou abra seu app no Meta for Developers e habilite WhatsApp Cloud API.
2. Pegue `WHATSAPP_TOKEN` e `WHATSAPP_PHONE_NUMBER_ID`.
3. Coloque uma URL publica HTTPS apontando para este app.
4. No painel da Meta, configure o callback como:

```text
https://seu-dominio.com/webhook
```

5. Use o mesmo `VERIFY_TOKEN` do `.env`.
6. Assine o campo/evento de mensagens (`messages`).

Durante desenvolvimento local, voce precisa expor `http://localhost:5000` com um tunel HTTPS ou fazer deploy em algum servidor. Para producao, prefira deploy real com HTTPS fixo.

## Editar o comportamento

Mude `data/business_profile.json` com endereco, horario, areas de entrega, formas de pagamento e catalogo. O perfil atual esta preparado para uma loja de suplementos. Veja `docs/SUPLEMENTOS.md`.

Exemplo de item de catalogo:

```json
{
  "category": "Creatina",
  "name": "Creatina Monohidratada 300g",
  "price": "R$ 89,90",
  "description": "Marca X, sem sabor",
  "tags": ["creatina", "monohidratada"]
}
```

Para economizar, cadastre respostas frequentes em `quick_replies`. Elas nao chamam IA:

```json
{
  "triggers": ["cupom", "promocao", "promo"],
  "response": "Hoje nao temos cupom ativo, mas posso chamar um atendente para confirmar."
}
```

Veja tambem `docs/CUSTOS.md` para a estrategia de venda barata.

## Testar sem WhatsApp

Com o servidor rodando:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/chat/test -ContentType 'application/json' -Body '{"message":"Tem creatina?"}'
```

Outros endpoints uteis:

- `GET /profile`: mostra o perfil carregado.
- `POST /profile/reload`: recarrega `data/business_profile.json` sem reiniciar o servidor.
- `GET /stats`: mostra volume basico de mensagens.
- `GET /messages/recent`: mostra mensagens recentes salvas no SQLite.

Se `ADMIN_TOKEN` estiver preenchido no `.env`, envie o header `X-Admin-Token`.

## Usar outro tipo de negocio

Copie um template para `data/business_profile.json` e edite:

```powershell
Copy-Item data\templates\loja_generica.json data\business_profile.json
Copy-Item data\templates\servicos.json data\business_profile.json
Copy-Item data\templates\suplementos.json data\business_profile.json
```

## Modo custo zero de IA

O projeto comeca com:

```env
AI_ENABLED=false
STATIC_ROUTER_ENABLED=true
```

Assim ele responde apenas pelo roteador local e pelas respostas cadastradas, sem chamada para OpenAI. Quando nao souber responder, ele chama um atendente pelo texto de `human_handoff`.

Para ligar IA depois:

```env
AI_ENABLED=true
OPENAI_API_KEY=sua-chave
```

## Testes

```powershell
python -m unittest discover -s tests
```

## Ferramentas locais

Testar uma mensagem pelo terminal:

```powershell
python scripts\simulate_chat.py "Tem creatina?"
```

Validar o perfil antes de usar em cliente real:

```powershell
python scripts\validate_profile.py
```

## Observacoes importantes

- O WhatsApp normalmente permite responder mensagens livres dentro da janela de atendimento ao cliente. Fora dela, voce pode precisar de templates aprovados pela Meta.
- Nunca publique seu `.env`.
- Para producao em Windows, voce pode rodar com Waitress:

```powershell
waitress-serve --host=0.0.0.0 --port=5000 app:app
```
