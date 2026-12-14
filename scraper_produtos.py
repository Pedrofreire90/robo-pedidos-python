"""Scraper de exemplo — captura de dados com BeautifulSoup + Requests.

Mini-exercício da candidatura Serasa Experian (Desenvolvedor Python Júnior —
Captura e Sustentação): a mesma lógica do robô de pedidos, só muda a fonte
dos dados, que agora é uma página HTML em vez de um CSV.

Parte 1 — página local: lê pagina.html, extrai a tabela de produtos,
valida cada linha (preço tem que ser número maior que zero) e grava os
válidos em relatorio/produtos_capturados.csv e os inválidos, com o motivo,
em relatorio/erros_captura.csv.

Parte 2 — página real: baixa https://books.toscrape.com/ com Requests
(site feito para treinar scraping), extrai os 5 primeiros livros com
BeautifulSoup e grava em relatorio/livros_capturados.csv.

Como rodar:
    pip install -r requirements.txt
    python scraper_produtos.py
"""

import csv
import os

import requests
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
RELATORIO = os.path.join(BASE, "relatorio")


def validar_preco(texto):
    """Devolve o preço como float, ou None se não for um número maior que zero."""
    try:
        limpo = "".join(c for c in str(texto) if c.isdigit() or c in ".,-")
        preco = float(limpo.replace(",", ".").strip())
    except (ValueError, AttributeError):
        return None
    return preco if preco > 0 else None


def parte1_pagina_local():
    caminho = os.path.join(BASE, "pagina.html")
    with open(caminho, encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    validos, erros = [], []
    for linha in soup.select("#produtos tr")[1:]:  # pula o cabeçalho
        colunas = [c.get_text(strip=True) for c in linha.find_all("td")]
        if len(colunas) != 2:
            continue
        produto, preco_texto = colunas
        preco = validar_preco(preco_texto)
        if preco is None:
            erros.append({"produto": produto, "preco": preco_texto,
                          "motivo": "preço inválido (não é número maior que zero)"})
        else:
            validos.append({"produto": produto, "preco": f"{preco:.2f}"})

    os.makedirs(RELATORIO, exist_ok=True)
    with open(os.path.join(RELATORIO, "produtos_capturados.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["produto", "preco"])
        w.writeheader()
        w.writerows(validos)
    with open(os.path.join(RELATORIO, "erros_captura.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["produto", "preco", "motivo"])
        w.writeheader()
        w.writerows(erros)

    total = sum(float(v["preco"]) for v in validos)
    print("Parte 1 — pagina.html (tabela local)")
    print(f"  Válidos: {len(validos)} | Rejeitados: {len(erros)} | Total: R$ {total:.2f}")
    for e in erros:
        print(f"  Rejeitado: {e['produto']} — {e['motivo']}")
    return validos, erros


def parte2_site_real():
    url = "https://books.toscrape.com/"
    try:
        resposta = requests.get(url, timeout=15)
        resposta.encoding = "utf-8"  # o site declara UTF-8; sem isso o £ vira "Â£"
        resposta.raise_for_status()
    except requests.RequestException as exc:
        print(f"Parte 2 — {url} fora do ar ou sem internet ({exc}); parte 1 já vale como prática.")
        return []

    soup = BeautifulSoup(resposta.text, "html.parser")
    livros = []
    for artigo in soup.select("article.product_pod")[:5]:
        titulo = artigo.h3.a["title"]
        preco_texto = artigo.select_one("p.price_color").get_text(strip=True)
        preco = validar_preco(preco_texto.replace("£", ""))
        if preco is None:
            continue
        livros.append({"titulo": titulo, "preco_gbp": f"{preco:.2f}"})

    with open(os.path.join(RELATORIO, "livros_capturados.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["titulo", "preco_gbp"])
        w.writeheader()
        w.writerows(livros)

    print("Parte 2 — books.toscrape.com (site real, com Requests)")
    print(f"  Livros capturados: {len(livros)}")
    for livro in livros:
        print(f"  - {livro['titulo']} (£{livro['preco_gbp']})")
    return livros


if __name__ == "__main__":
    print("🔎 Scraper iniciado — captura de dados")
    parte1_pagina_local()
    parte2_site_real()
    print("✅ Scraper concluído. Veja os CSVs em relatorio/.")
