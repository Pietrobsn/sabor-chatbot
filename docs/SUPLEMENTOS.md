# Loja de suplementos

O perfil atual em `data/business_profile.json` esta preparado para uma loja de suplementos com custo zero de IA por padrao.

## Antes de usar com cliente real

Edite estes campos:

- `business_name`
- `address`
- `opening_hours`
- `delivery_areas`
- `payment_methods`
- `catalog`
- `quick_replies`
- `faqs`

Os produtos estao com `preco a confirmar`. Troque pelos precos reais ou remova o campo `price` se preferir confirmar com atendente.

## O que o bot responde sem IA

- saudacao
- produtos do catalogo
- categorias como whey, creatina, pre-treino, hipercalorico e vitaminas
- objetivo do cliente, como ganhar massa ou emagrecer, sem prometer resultado
- entrega, retirada e pagamento
- promocoes cadastradas
- perguntas frequentes
- fechamento de pedido com coleta dos dados principais

## Regras importantes para suplementos

O bot nao deve:

- indicar dose personalizada
- prometer cura ou tratamento
- prometer emagrecimento ou ganho muscular garantido
- orientar uso para gravida, lactante, menor de idade, pessoa com doenca ou pessoa que usa medicamento

Nesses casos, ele encaminha para profissional de saude ou atendente.

## Como cadastrar produto

```json
{
  "category": "Creatina",
  "name": "Creatina Monohidratada 300g",
  "price": "R$ 89,90",
  "description": "Marca X, sem sabor"
}
```

## Como cadastrar FAQ

```json
{
  "triggers": ["produto original", "anvisa", "regularizado"],
  "response": "Trabalhamos com fornecedores confiaveis. Posso conferir rotulo, lote e informacoes do produto para voce."
}
```

## Como vender barato

Use o plano basico com:

```env
AI_ENABLED=false
STATIC_ROUTER_ENABLED=true
```

Venda a IA como adicional. Para muita loja pequena, catalogo bem cadastrado + FAQ + atendente quando necessario ja resolve boa parte do atendimento.
