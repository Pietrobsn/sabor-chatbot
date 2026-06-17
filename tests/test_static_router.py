import unittest

from services.static_router import find_static_reply


class StaticRouterTests(unittest.TestCase):
    def setUp(self):
        self.profile = {
            "business_name": "Sabor",
            "address": "Rua Teste, 123",
            "opening_hours": "Segunda a sabado, das 18h as 23h",
            "delivery_areas": ["Centro", "Jardim"],
            "payment_methods": ["Pix", "Cartao"],
            "menu": [
                {
                    "name": "Pizza grande de mussarela",
                    "price": "R$ 45,00",
                    "description": "Molho, mussarela e oregano",
                },
                {
                    "name": "Pizza grande de calabresa",
                    "price": "R$ 48,00",
                    "description": "Calabresa, cebola e oregano",
                }
            ],
            "quick_replies": [
                {
                    "triggers": ["cupom"],
                    "response": "Hoje nao temos cupom ativo.",
                }
            ],
        }

    def test_replies_menu_without_ai(self):
        reply = find_static_reply("Qual o cardapio?", self.profile)

        self.assertIn("Pizza grande de mussarela", reply)
        self.assertIn("R$ 45,00", reply)

    def test_replies_custom_quick_reply(self):
        reply = find_static_reply("Tem cupom?", self.profile)

        self.assertEqual(reply, "Hoje nao temos cupom ativo.")

    def test_returns_none_for_open_question(self):
        reply = find_static_reply("Quero uma sugestao para jantar", self.profile)

        self.assertIsNone(reply)

    def test_finds_specific_menu_item_without_ai(self):
        reply = find_static_reply("Tem calabresa?", self.profile)

        self.assertIn("Pizza grande de calabresa", reply)
        self.assertIn("R$ 48,00", reply)

    def test_replies_faq_without_ai(self):
        profile = {
            "business_name": "Loja Fit",
            "faqs": [
                {
                    "triggers": ["produto original", "anvisa"],
                    "response": "Trabalhamos com fornecedores confiaveis.",
                }
            ],
        }

        reply = find_static_reply("Esse produto original tem Anvisa?", profile)

        self.assertEqual(reply, "Trabalhamos com fornecedores confiaveis.")

    def test_replies_category_without_ai(self):
        profile = {
            "business_name": "Loja Fit",
            "categories": [
                {
                    "name": "Creatina",
                    "triggers": ["creatina"],
                    "description": "Suplemento popular entre praticantes de atividade fisica.",
                }
            ],
            "menu": [
                {
                    "category": "Creatina",
                    "name": "Creatina Monohidratada 300g",
                    "price": "R$ 89,90",
                    "description": "Pote 300g",
                }
            ],
        }

        reply = find_static_reply("Quais opcoes de creatina voces tem?", profile)

        self.assertIn("Creatina Monohidratada 300g", reply)
        self.assertIn("R$ 89,90", reply)

    def test_blocks_health_advice(self):
        profile = {
            "business_name": "Loja Fit",
            "safety_notes": ["Nao indicar dose personalizada."],
        }

        reply = find_static_reply("Tenho pressao alta, posso tomar pre treino?", profile)

        self.assertIn("nao consigo orientar", reply)
        self.assertIn("medico ou nutricionista", reply)


if __name__ == "__main__":
    unittest.main()
