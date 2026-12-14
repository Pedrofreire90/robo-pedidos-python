"""
Testes automatizados do robô de pedidos (unittest, biblioteca padrão).

Como rodar — sem instalar nada:
    python -m unittest test_robo_pedidos -v

O que estes testes provam:
  - a validação de e-mail aceita e-mails certos e rejeita os errados;
  - cada regra de validação (quantidade, preço, data) rejeita o pedido
    com o motivo certo;
  - os dados de exemplo continuam batendo: 9 pedidos válidos,
    3 rejeitados e R$ 4.762,80 no total.
"""

import csv
import unittest
from pathlib import Path

from robo_pedidos import email_valido, validar_pedido

PASTA = Path(__file__).parent


def pedido_valido(**mudancas):
    """Um pedido correto; cada teste muda só o campo que quer testar."""
    linha = {
        "id": "1",
        "cliente": "Ana Souza",
        "email": "ana.souza@email.com",
        "produto": "Mouse sem fio",
        "quantidade": "2",
        "preco_unitario": "89.90",
        "data": "2026-12-01",
    }
    linha.update(mudancas)
    return linha


class TestEmailValido(unittest.TestCase):
    def test_email_correto(self):
        self.assertTrue(email_valido("ana.souza@email.com"))

    def test_email_sem_arroba(self):
        self.assertFalse(email_valido("ana.souzaemail.com"))

    def test_email_sem_ponto_no_dominio(self):
        self.assertFalse(email_valido("diego.rocha@email"))

    def test_email_sem_usuario(self):
        self.assertFalse(email_valido("@email.com"))


class TestValidarPedido(unittest.TestCase):
    def test_pedido_valido_nao_tem_erros(self):
        self.assertEqual(validar_pedido(pedido_valido()), [])

    def test_quantidade_zero_e_rejeitada(self):
        erros = validar_pedido(pedido_valido(quantidade="0"))
        self.assertIn("quantidade deve ser maior que zero", erros)

    def test_quantidade_nao_numerica_e_rejeitada(self):
        erros = validar_pedido(pedido_valido(quantidade="duas"))
        self.assertIn("quantidade não é um número", erros)

    def test_preco_negativo_e_rejeitado(self):
        erros = validar_pedido(pedido_valido(preco_unitario="-129.90"))
        self.assertIn("preço deve ser maior que zero", erros)

    def test_preco_nao_numerico_e_rejeitado(self):
        erros = validar_pedido(pedido_valido(preco_unitario="caro"))
        self.assertIn("preço não é um número", erros)

    def test_data_invalida_e_rejeitada(self):
        erros = validar_pedido(pedido_valido(data="01/12/2026"))
        self.assertIn("data inválida (use AAAA-MM-DD)", erros)

    def test_varios_erros_de_uma_vez(self):
        erros = validar_pedido(
            pedido_valido(email="sem-arroba", quantidade="0", preco_unitario="-1")
        )
        self.assertEqual(len(erros), 3)


class TestDadosDeExemplo(unittest.TestCase):
    """Os números que o README e as candidaturas citam, conferidos."""

    def test_exemplo_tem_9_validos_3_rejeitados_e_total_certo(self):
        with (PASTA / "dados" / "pedidos.csv").open(
            newline="", encoding="utf-8"
        ) as arquivo:
            linhas = list(csv.DictReader(arquivo))

        validos = [linha for linha in linhas if not validar_pedido(linha)]
        rejeitados = [linha for linha in linhas if validar_pedido(linha)]
        total = round(
            sum(
                int(linha["quantidade"]) * float(linha["preco_unitario"])
                for linha in validos
            ),
            2,
        )

        self.assertEqual(len(validos), 9)
        self.assertEqual(len(rejeitados), 3)
        self.assertEqual(total, 4762.80)


if __name__ == "__main__":
    unittest.main()
