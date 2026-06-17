import re
import unicodedata
from typing import Any


def find_static_reply(text: str, profile: dict[str, Any]) -> str | None:
    normalized = _normalize(text)

    custom = _custom_quick_reply(normalized, profile.get("quick_replies", []))
    if custom:
        return custom

    handoff = profile.get("human_handoff", "Posso chamar um atendente para continuar.")

    if _is_safety_advice_request(normalized, profile):
        return profile.get("safety_reply") or (
            "Posso explicar informacoes gerais, mas nao consigo orientar um caso "
            "individual de saude, dose, tratamento ou uso junto com medicamentos. "
            "O ideal e falar com medico ou nutricionista. Posso chamar um atendente?"
        )

    if _has_any(normalized, ["atendente", "humano", "pessoa", "gerente", "suporte"]):
        return handoff

    if _is_greeting(normalized):
        business_name = profile.get("business_name", "Sabor")
        return f"Oi! Sou o atendimento da {business_name}. Como posso ajudar?"

    if _has_any(normalized, ["obrigado", "obrigada", "valeu", "brigado", "brigada"]):
        return "Por nada! Se precisar de mais alguma coisa, estou por aqui."

    if _has_any(normalized, ["quem sao", "quem e", "sobre a loja", "sobre voces", "o que fazem"]):
        return _about_reply(profile)

    faq = _custom_quick_reply(normalized, profile.get("faqs", []))
    if faq:
        return faq

    item_match = _item_match(normalized, profile)
    if item_match:
        return item_match

    service_match = _service_match(normalized, profile)
    if service_match:
        return service_match

    category = _category_reply(normalized, profile)
    if category:
        return category

    if _is_help_request(normalized):
        return _options_reply(profile)

    if _has_any(
        normalized,
        ["catalogo", "cardapio", "produtos", "produto", "preco", "precos", "valor", "valores"],
    ):
        return _catalog_reply(profile)

    if _has_any(normalized, ["servico", "servicos", "atendimento", "agenda", "agendar", "marcar"]):
        return _services_reply(profile)

    if _has_any(normalized, ["pedido", "pedir", "comprar", "fechar pedido", "orcamento", "cotacao"]):
        return _order_reply(profile)

    if _has_any(normalized, ["horario", "funcionamento", "abre", "aberto", "fecha"]):
        return _field_reply(
            profile,
            "opening_hours",
            "Nosso horario de atendimento e: {value}",
            "Ainda nao tenho o horario cadastrado. Posso chamar um atendente para confirmar.",
        )

    if _has_any(normalized, ["endereco", "localizacao", "onde fica", "retirada", "buscar"]):
        return _field_reply(
            profile,
            "address",
            "Nosso endereco e: {value}",
            "Ainda nao tenho o endereco cadastrado. Posso chamar um atendente para confirmar.",
        )

    if _has_any(normalized, ["entrega", "delivery", "bairro", "taxa", "frete", "envio"]):
        areas = _as_list(profile.get("delivery_areas"))
        if areas:
            return "Atendemos entrega/envio para: " + ", ".join(areas) + "."

        return "Ainda nao tenho as areas de entrega cadastradas. Posso chamar um atendente para confirmar."

    if _has_any(
        normalized,
        ["pagamento", "pagar", "pix", "cartao", "dinheiro", "debito", "credito", "parcelar"],
    ):
        methods = _as_list(profile.get("payment_methods"))
        if methods:
            return "Aceitamos: " + ", ".join(methods) + "."

        return "Ainda nao tenho as formas de pagamento cadastradas. Posso chamar um atendente para confirmar."

    return None


def _custom_quick_reply(normalized: str, quick_replies: Any) -> str | None:
    if not isinstance(quick_replies, list):
        return None

    for item in quick_replies:
        if not isinstance(item, dict):
            continue

        response = item.get("response") or item.get("answer")
        triggers = item.get("triggers") or []
        if not response or not isinstance(triggers, list):
            continue

        if any(_trigger_matches(normalized, str(trigger)) for trigger in triggers):
            return str(response)

    return None


def _trigger_matches(normalized_text: str, trigger: str) -> bool:
    normalized_trigger = _normalize(trigger)
    if not normalized_trigger:
        return False

    if normalized_trigger in normalized_text:
        return True

    raw_words = re.findall(r"[a-z0-9]+", normalized_trigger)
    trigger_tokens = _meaningful_tokens(normalized_trigger)
    text_tokens = _meaningful_tokens(normalized_text)
    if len(raw_words) >= 3 and len(trigger_tokens) < 2:
        return False

    return bool(trigger_tokens) and trigger_tokens.issubset(text_tokens)


def _field_reply(
    profile: dict[str, Any],
    field: str,
    template: str,
    fallback: str,
) -> str:
    value = str(profile.get(field, "")).strip()
    if value:
        return template.format(value=value)

    return fallback


def _catalog_reply(profile: dict[str, Any]) -> str:
    catalog = _catalog(profile)
    if not catalog:
        return "Ainda nao tenho catalogo cadastrado. Posso chamar um atendente para enviar."

    items = []
    for item in catalog[:12]:
        formatted = _format_catalog_item(item)
        if formatted:
            items.append(formatted)

    if not items:
        return "Ainda nao tenho catalogo cadastrado. Posso chamar um atendente para enviar."

    suffix = ""
    if len(catalog) > len(items):
        suffix = "\n\nTenho mais opcoes tambem. Quer ver alguma categoria especifica?"

    return "Catalogo:\n" + "\n".join(f"- {item}" for item in items) + suffix


def _services_reply(profile: dict[str, Any]) -> str | None:
    services = profile.get("services") or []
    if not isinstance(services, list) or not services:
        return "Ainda nao tenho servicos cadastrados. Posso chamar um atendente para explicar melhor."

    items = []
    for service in services[:10]:
        formatted = _format_service(service)
        if formatted:
            items.append(formatted)

    if not items:
        return "Ainda nao tenho servicos cadastrados. Posso chamar um atendente para explicar melhor."

    return "Servicos disponiveis:\n" + "\n".join(f"- {item}" for item in items)


def _item_match(normalized: str, profile: dict[str, Any]) -> str | None:
    catalog = _catalog(profile)
    if not isinstance(catalog, list):
        return None

    matches = []
    query_tokens = _meaningful_tokens(normalized)

    for item in catalog:
        if not isinstance(item, dict):
            continue

        haystack = _normalize(
            " ".join(
                [
                    str(item.get("name", "")),
                    str(item.get("brand", "")),
                    str(item.get("category", "")),
                    str(item.get("description", "")),
                    " ".join(_as_list(item.get("tags"))),
                ]
            )
        )
        haystack_tokens = _meaningful_tokens(haystack)

        if not query_tokens or not haystack_tokens:
            continue

        score = len(query_tokens & haystack_tokens)
        if score == 0:
            continue

        formatted = _format_catalog_item(item)
        if formatted:
            matches.append((score, formatted))

    if not matches:
        return None

    matches.sort(key=lambda pair: pair[0], reverse=True)
    lines = [line for _, line in matches[:3]]
    return "Encontrei no catalogo:\n" + "\n".join(f"- {line}" for line in lines)


def _service_match(normalized: str, profile: dict[str, Any]) -> str | None:
    services = profile.get("services") or []
    if not isinstance(services, list):
        return None

    matches = []
    query_tokens = _meaningful_tokens(normalized)

    for service in services:
        if not isinstance(service, dict):
            continue

        haystack = _normalize(
            " ".join(
                [
                    str(service.get("name", "")),
                    str(service.get("description", "")),
                    str(service.get("category", "")),
                    " ".join(_as_list(service.get("tags"))),
                ]
            )
        )
        haystack_tokens = _meaningful_tokens(haystack)
        score = len(query_tokens & haystack_tokens)
        if score == 0:
            continue

        formatted = _format_service(service)
        if formatted:
            matches.append((score, formatted))

    if not matches:
        return None

    matches.sort(key=lambda pair: pair[0], reverse=True)
    lines = [line for _, line in matches[:3]]
    return "Encontrei estes servicos:\n" + "\n".join(f"- {line}" for line in lines)


def _category_reply(normalized: str, profile: dict[str, Any]) -> str | None:
    categories = profile.get("categories") or []
    if not isinstance(categories, list):
        return None

    for category in categories:
        if not isinstance(category, dict):
            continue

        name = str(category.get("name", "")).strip()
        description = str(category.get("description", "")).strip()
        triggers = category.get("triggers") or category.get("aliases") or []
        if name:
            triggers = [*triggers, name]

        normalized_triggers = [_normalize(str(trigger)) for trigger in triggers]
        if not any(trigger and trigger in normalized for trigger in normalized_triggers):
            continue

        lines = []
        if name:
            lines.append(name)
        if description:
            lines.append(description)

        products = _items_for_category(profile, name, normalized_triggers)
        if products:
            lines.append("Opcoes cadastradas:")
            lines.extend(f"- {product}" for product in products[:4])

        lines.append("Quer que eu separe alguma opcao ou prefere falar com um atendente?")
        return "\n".join(lines)

    return None


def _items_for_category(
    profile: dict[str, Any],
    category_name: str,
    triggers: list[str],
) -> list[str]:
    items = []
    lookup = {_normalize(category_name), *triggers}

    for item in _catalog(profile):
        if not isinstance(item, dict):
            continue

        haystack = _normalize(
            " ".join(
                [
                    str(item.get("name", "")),
                    str(item.get("description", "")),
                    str(item.get("category", "")),
                    " ".join(_as_list(item.get("tags"))),
                ]
            )
        )

        if not any(term and term in haystack for term in lookup):
            continue

        formatted = _format_catalog_item(item, include_description=False)
        if formatted:
            items.append(formatted)

    return items


def _order_reply(profile: dict[str, Any]) -> str:
    fields = profile.get("order_fields")
    if not isinstance(fields, list) or not fields:
        fields = ["produto/servico", "nome", "entrega ou retirada", "forma de pagamento"]

    return (
        "Claro. Para eu encaminhar certinho, me envie: "
        + ", ".join(str(field) for field in fields)
        + ". Um atendente confirma disponibilidade e total antes de finalizar."
    )


def _options_reply(profile: dict[str, Any]) -> str:
    options = ["produtos/catalogo", "precos", "horario", "endereco", "entrega", "pagamento"]
    if profile.get("services"):
        options.insert(1, "servicos")
    if profile.get("faqs"):
        options.append("duvidas frequentes")

    return "Posso ajudar com: " + ", ".join(options) + "."


def _about_reply(profile: dict[str, Any]) -> str:
    name = profile.get("business_name", "o negocio")
    description = str(profile.get("description", "")).strip()
    if description:
        return f"{name}: {description}"

    return f"Sou o atendimento de {name}. Posso te ajudar com informacoes, produtos, servicos e pedidos."


def _is_safety_advice_request(normalized: str, profile: dict[str, Any]) -> bool:
    if not profile.get("safety_notes") and not profile.get("sensitive_terms"):
        return False

    sensitive_terms = [
        "gravida",
        "gestante",
        "amamentando",
        "remedio",
        "medicamento",
        "antidepressivo",
        "pressao",
        "diabetes",
        "diabetico",
        "rim",
        "rins",
        "figado",
        "cardiaco",
        "doenca",
        "ansiedade",
        "gastrite",
        "colesterol",
        "efeito colateral",
        "contraindicacao",
        "contra indicacao",
        "posso tomar",
        "dose",
        "dosagem",
        "cura",
        "trata",
        "tratamento",
    ]
    sensitive_terms.extend(_as_list(profile.get("sensitive_terms")))
    return _has_any(normalized, sensitive_terms)


def _format_catalog_item(item: Any, include_description: bool = True) -> str:
    if not isinstance(item, dict):
        return str(item).strip()

    name = str(item.get("name", "")).strip()
    brand = str(item.get("brand", "")).strip()
    price = str(item.get("price", "")).strip()
    description = str(item.get("description", "")).strip()
    availability = str(item.get("availability", "")).strip()

    line = name
    if brand:
        line = f"{line} ({brand})"
    if price:
        line = f"{line} - {price}"
    if availability:
        line = f"{line} [{availability}]"
    if include_description and description:
        line = f"{line}: {description}"

    return line.strip()


def _format_service(service: Any) -> str:
    if not isinstance(service, dict):
        return str(service).strip()

    name = str(service.get("name", "")).strip()
    price = str(service.get("price", "")).strip()
    duration = str(service.get("duration", "")).strip()
    description = str(service.get("description", "")).strip()

    line = name
    if price:
        line = f"{line} - {price}"
    if duration:
        line = f"{line} ({duration})"
    if description:
        line = f"{line}: {description}"

    return line.strip()


def _catalog(profile: dict[str, Any]) -> list[Any]:
    catalog = profile.get("catalog")
    if isinstance(catalog, list) and catalog:
        return catalog

    menu = profile.get("menu")
    if isinstance(menu, list):
        return menu

    return []


def _is_greeting(normalized: str) -> bool:
    compact = re.sub(r"[^a-z0-9 ]", " ", normalized).strip()
    words = set(compact.split())
    greetings = {"oi", "ola", "opa", "eai", "bom", "boa"}
    return bool(words & greetings) and len(words) <= 5


def _is_help_request(normalized: str) -> bool:
    if "o que voce faz" in normalized or "comandos" in normalized:
        return True

    words = set(re.findall(r"[a-z0-9]+", normalized))
    help_words = {"opcoes", "ajuda", "menu"}
    return bool(words & help_words) and len(words) <= 4


def _has_any(text: str, needles: list[str]) -> bool:
    return any(_normalize(needle) in text for needle in needles)


def _normalize(text: str) -> str:
    without_accents = "".join(
        char
        for char in unicodedata.normalize("NFKD", text.lower())
        if not unicodedata.combining(char)
    )
    return re.sub(r"\s+", " ", without_accents).strip()


def _meaningful_tokens(text: str) -> set[str]:
    stopwords = {
        "tem",
        "com",
        "sem",
        "uma",
        "uns",
        "das",
        "dos",
        "pra",
        "para",
        "quero",
        "queria",
        "pode",
        "mandar",
        "manda",
        "qual",
        "quanto",
        "custa",
        "preco",
        "valor",
        "sobre",
        "produto",
        "produtos",
        "servico",
        "servicos",
        "voces",
        "voce",
        "isso",
        "esse",
        "essa",
        "loja",
    }
    words = re.findall(r"[a-z0-9]+", text)
    return {word for word in words if len(word) >= 4 and word not in stopwords}


def _as_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]

    if isinstance(value, str) and value.strip():
        return [value.strip()]

    return []
