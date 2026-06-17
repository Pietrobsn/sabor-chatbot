import json
from pathlib import Path
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROFILE = ROOT / "data" / "business_profile.json"


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PROFILE
    profile = _load_json(path)
    problems = validate_profile(profile)

    if not problems:
        print(f"OK: {path}")
        return 0

    print(f"Revise {path}:")
    for problem in problems:
        print(f"- {problem}")
    return 1


def validate_profile(profile: dict[str, Any]) -> list[str]:
    problems: list[str] = []

    for field in ["business_name", "description", "human_handoff"]:
        if not str(profile.get(field, "")).strip():
            problems.append(f"Campo obrigatorio vazio: {field}")

    catalog = profile.get("catalog") or profile.get("menu") or []
    if catalog and not isinstance(catalog, list):
        problems.append("catalog/menu precisa ser uma lista.")
    elif isinstance(catalog, list):
        for index, item in enumerate(catalog, start=1):
            if not isinstance(item, dict):
                continue
            if not str(item.get("name", "")).strip():
                problems.append(f"Produto #{index} sem name.")
            if str(item.get("price", "")).strip().lower() == "preco a confirmar":
                problems.append(f"Produto #{index} ainda esta com preco a confirmar.")

    for collection_name in ["quick_replies", "faqs"]:
        collection = profile.get(collection_name) or []
        if not isinstance(collection, list):
            problems.append(f"{collection_name} precisa ser uma lista.")
            continue

        for index, item in enumerate(collection, start=1):
            if not isinstance(item, dict):
                problems.append(f"{collection_name} #{index} precisa ser objeto.")
                continue
            if not item.get("triggers"):
                problems.append(f"{collection_name} #{index} sem triggers.")
            if not item.get("response") and not item.get("answer"):
                problems.append(f"{collection_name} #{index} sem response/answer.")

    return problems


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Perfil precisa ser um objeto JSON.")

    return data


if __name__ == "__main__":
    raise SystemExit(main())
