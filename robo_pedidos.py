"""
Robô de processamento de pedidos — projeto de portfólio (RPA com Python)
============================================================================

O que este robô faz, passo a passo — como um robô de RPA faria:
  1. Abre a planilha de pedidos (dados/pedidos.csv)
  2. Lê cada linha e valida os dados (e-mail, quantidade, preço, data)
  3. Calcula o total de cada pedido válido
  4. Grava os pedidos válidos num banco SQLite (pedidos.db)
  5. Gera um resumo por produto (relatorio/resumo.csv)
  6. Separa os pedidos com erro (relatorio/erros.csv)
  7. Registra tudo num log, passo a passo (relatorio/log.txt)

Como rodar (só Python 3, sem instalar nada — só biblioteca padrão):
    python robo_pedidos.py

O que ele demonstra para um recrutador:
  - Python: leitura de CSV, validação, funções, tratamento de erros
  - SQL: criação de tabela, INSERT e SELECT com GROUP BY no SQLite
  - Automação / RPA: um processo repetitivo inteiro feito sem intervenção
    manual, com log e relatório no final — o mesmo raciocínio de uma
    ferramenta como UiPath ou Power Automate, só que em código.

Uso:
    python robo_pedidos.py [--entrada dados/pedidos.csv] [--banco pedidos.db]
"""

import argparse
import csv
import sqlite3
from collections import defaultdict
from datetime import datetime
from pathlib import Path

PASTA = Path(__file__).parent
LOG_LINHAS = []


def log(mensagem: str) -> None:
    """Registra um passo do robô na tela e no log final."""
    agora = datetime.now().strftime("%H:%M:%S")
    linha = f"[{agora}] {mensagem}"
    LOG_LINHAS.append(linha)
    print(linha)


def email_valido(email: str) -> bool:
    """Validação simples: precisa ter @ e um ponto depois dele."""
    if "@" not in email:
        return False
    usuario, _, dominio = email.partition("@")
    return bool(usuario) and "." in dominio


def validar_pedido(linha: dict) -> list[str]:
    """Devolve a lista de problemas da linha (vazia = pedido válido)."""
    erros = []
    if not email_valido(linha["email"].strip()):
        erros.append("e-mail inválido")
    try:
        quantidade = int(linha["quantidade"])
        if quantidade <= 0:
            erros.append("quantidade deve ser maior que zero")
    except ValueError:
        erros.append("quantidade não é um número")
    try:
        preco = float(linha["preco_unitario"])
        if preco <= 0:
            erros.append("preço deve ser maior que zero")
    except ValueError:
        erros.append("preço não é um número")
    try:
        datetime.strptime(linha["data"].strip(), "%Y-%m-%d")
    except ValueError:
        erros.append("data inválida (use AAAA-MM-DD)")
    return erros


def main() -> None:
    parser = argparse.ArgumentParser(description="Robô de processamento de pedidos")
    parser.add_argument("--entrada", default=str(PASTA / "dados" / "pedidos.csv"))
    parser.add_argument("--banco", default=str(PASTA / "pedidos.db"))
    args = parser.parse_args()

    entrada = Path(args.entrada)
    pasta_relatorio = PASTA / "relatorio"
    pasta_relatorio.mkdir(exist_ok=True)

    log("🤖 Robô iniciado — processamento de pedidos")
    log(f"Abrindo a planilha: {entrada.name}")

    validos, invalidos = [], []
    with entrada.open(newline="", encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            erros = validar_pedido(linha)
            if erros:
                linha["motivo"] = "; ".join(erros)
                invalidos.append(linha)
                log(f"  Pedido {linha['id']}: rejeitado — {linha['motivo']}")
                continue
            linha["total"] = round(
                int(linha["quantidade"]) * float(linha["preco_unitario"]), 2
            )
            validos.append(linha)
            log(f"  Pedido {linha['id']}: OK — {linha['cliente']}, total R$ {linha['total']:.2f}")

    log(f"Leitura concluída: {len(validos)} válidos, {len(invalidos)} com erro")

    # --- Grava no banco SQLite (a parte de SQL do projeto) ---
    log("Gravando pedidos válidos no banco SQLite (pedidos.db)...")
    conexao = sqlite3.connect(args.banco)
    cursor = conexao.cursor()
    cursor.execute("DROP TABLE IF EXISTS pedidos_processados")
    cursor.execute(
        """CREATE TABLE pedidos_processados (
               id INTEGER PRIMARY KEY,
               cliente TEXT, email TEXT, produto TEXT,
               quantidade INTEGER, preco_unitario REAL,
               total REAL, data TEXT)"""
    )
    cursor.executemany(
        """INSERT INTO pedidos_processados
           VALUES (:id, :cliente, :email, :produto,
                   :quantidade, :preco_unitario, :total, :data)""",
        validos,
    )
    conexao.commit()

    # Resumo por produto, direto do banco com SQL (GROUP BY + SUM)
    resumo = cursor.execute(
        """SELECT produto, COUNT(*) AS qtd_pedidos,
                  SUM(quantidade) AS qtd_itens,
                  ROUND(SUM(total), 2) AS valor_total
           FROM pedidos_processados
           GROUP BY produto ORDER BY valor_total DESC"""
    ).fetchall()
    conexao.close()
    log("Banco atualizado e resumo por produto calculado com SQL.")

    # --- Relatórios de saída ---
    with (pasta_relatorio / "resumo.csv").open("w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["produto", "qtd_pedidos", "qtd_itens", "valor_total"])
        escritor.writerows(resumo)

    with (pasta_relatorio / "erros.csv").open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(
            f, fieldnames=["id", "cliente", "email", "produto", "motivo"]
        )
        escritor.writeheader()
        for linha in invalidos:
            escritor.writerow({k: linha.get(k, "") for k in escritor.fieldnames})

    with (pasta_relatorio / "log.txt").open("w", encoding="utf-8") as f:
        f.write("\n".join(LOG_LINHAS) + "\n")

    valor_total = sum(linha["total"] for linha in validos)
    log("✅ Robô concluído.")
    log(f"   Pedidos processados: {len(validos)} | Rejeitados: {len(invalidos)}")
    log(f"   Valor total processado: R$ {valor_total:.2f}")
    log("   Relatórios em: relatorio/resumo.csv, relatorio/erros.csv e relatorio/log.txt")


if __name__ == "__main__":
    main()
