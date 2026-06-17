# Estrategia de baixo custo

Este projeto foi ajustado para vender chatbot barato sem perder controle da margem.

## Da para ser de graca?

Da para ficar com custo zero de IA:

```text
AI_ENABLED=false
STATIC_ROUTER_ENABLED=true
```

Nesse modo, o bot so usa regras locais, catalogo, servicos, horario, endereco, pagamento, entrega e `quick_replies`. Se nao souber responder, ele encaminha para atendente.

No WhatsApp oficial, o menor custo vem de atendimento receptivo: o cliente chama primeiro e voce responde com mensagens comuns dentro da janela de atendimento. Evite campanhas e mensagens iniciadas pela empresa no plano barato.

## Modelo recomendado

O padrao do `.env.example` e:

```text
AI_ENABLED=false
OPENAI_MODEL=gpt-5.4-nano
AI_MAX_OUTPUT_TOKENS=280
MAX_HISTORY_MESSAGES=6
STATIC_ROUTER_ENABLED=true
```

Com `AI_ENABLED=false`, o modelo nem e usado. Use `gpt-5.4-nano` quando ligar IA para clientes simples. Ele e o melhor ponto de partida entre qualidade e custo para atendimento.

Se o cliente for muito simples e o preco precisar ficar no minimo absoluto, teste:

```text
OPENAI_MODEL=gpt-5-nano
```

Suba para `gpt-5.4-mini` apenas quando o cliente tiver perguntas mais complexas, muitos produtos parecidos ou precisar de respostas melhores.

## Como o sistema economiza

1. Perguntas comuns nao chamam IA:
   - catalogo
   - servicos
   - horario
   - endereco
   - entrega
   - formas de pagamento
   - saudacao
   - chamar atendente
   - respostas cadastradas em `quick_replies`

2. A IA recebe historico curto:
   - `MAX_HISTORY_MESSAGES=6` evita reenviar conversa gigante.

3. Resposta limitada:
   - `AI_MAX_OUTPUT_TOKENS=280` segura o custo de saida.

4. Prompt mais estavel:
   - o perfil do negocio fica no inicio do prompt, ajudando cache quando o catalogo crescer.

## Regra pratica para vender

Para planos baratos, eu venderia assim:

- Plano R$ 150/mes: atendimento automatico basico sem IA, catalogo, servicos, horario, entrega, pagamento e ate um limite de conversas.
- Add-on IA: cobrar a parte quando o cliente quiser respostas abertas.
- Cobrar extra por volume alto, muitos numeros, integracao com pedidos, CRM, painel, disparos ou campanhas.
- Evitar vender "mensagens ilimitadas" no comeco.

Sugestao de limite inicial:

```text
R$ 150/mes inclui ate 1.000 mensagens recebidas de clientes.
Depois disso, cobrar adicional por faixa.
```

O limite protege sua margem porque seu custo real depende de:

- chamadas da IA
- mensagens cobradas pela Meta/WhatsApp
- hospedagem
- suporte humano

## Caminho mais barato para comecar

1. Vender primeiro como automacao de atendimento, nao como IA.
2. Cliente sempre inicia a conversa pelo WhatsApp, link, QR code, Instagram ou site.
3. Responder com mensagens comuns dentro da janela de atendimento.
4. Nao fazer disparo em massa no plano barato.
5. Cadastrar muitas `quick_replies`.
6. Ligar IA so para clientes que pagarem add-on.

## Onde cadastrar respostas sem IA

Edite `data/business_profile.json`:

```json
"quick_replies": [
  {
    "triggers": ["cupom", "promocao", "promo"],
    "response": "Hoje temos promocao na pizza grande. Quer ver as opcoes?"
  }
]
```

Quanto mais perguntas comuns voce cadastrar aqui, menor fica o custo.

## O que nao vender barato no inicio

- Disparo em massa.
- Campanha de marketing.
- IA respondendo audio/imagem.
- Integracao com pagamento.
- Integracao com sistema de estoque.
- Relatorios avancados.
- Atendimento 24h com suporte seu garantido.

Essas coisas aumentam custo, risco e tempo de suporte. Vende como adicional.
