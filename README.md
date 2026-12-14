# Robô de processamento de pedidos — RPA com Python

Um robô de software em Python que faz sozinho um trabalho repetitivo de escritório: abrir uma planilha de pedidos, validar cada linha, gravar no banco de dados e gerar relatórios. É o mesmo raciocínio do RPA (Robotic Process Automation) — só que em código, sem precisar de UiPath ou Power Automate.

## Por que este projeto existe

Em 07/12/2026, as duas vagas remotas novas de Python júnior (Jobgether e Solutis) pediam **Python + SQL + exposição a RPA**. Este projeto foi montado para virar prova disso no portfólio: ele usa os três ao mesmo tempo.

## O que o robô faz

1. Abre `dados/pedidos.csv`
2. Valida cada pedido: e-mail, quantidade, preço e data
3. Calcula o total de cada pedido válido
4. Grava os válidos num banco SQLite (`pedidos.db`) — tabela `pedidos_processados`
5. Gera o resumo por produto com SQL (`GROUP BY` + `SUM`) em `relatorio/resumo.csv`
6. Separa os pedidos com erro em `relatorio/erros.csv`, com o motivo
7. Registra cada passo em `relatorio/log.txt`

## Como rodar

Só Python 3 — não precisa instalar nada, é só biblioteca padrão.

```bash
python robo_pedidos.py
```

Saída esperada (com os dados de exemplo):

```
🤖 Robô iniciado — processamento de pedidos
  Pedido 1: OK — Ana Souza, total R$ 179.80
  ...
Leitura concluída: 9 válidos, 3 com erro
✅ Robô concluído.
   Pedidos processados: 9 | Rejeitados: 3
   Valor total processado: R$ 4.762,80
```

Os 3 pedidos rejeitados são de propósito, para mostrar a validação: e-mail sem domínio válido (pedido 4), quantidade zero (pedido 5) e preço negativo (pedido 7).

## Arquivos

| Arquivo | O que é |
| --- | --- |
| `robo_pedidos.py` | O robô — todo o código, comentado em português |
| `dados/pedidos.csv` | Planilha de exemplo, 12 pedidos |
| `relatorio/resumo.csv` | Total por produto, gerado pelo robô |
| `relatorio/erros.csv` | Pedidos rejeitados e o motivo |
| `relatorio/log.txt` | Passo a passo da execução |
| `pedidos.db` | Banco SQLite gerado pelo robô |
| `test_robo_pedidos.py` | 12 testes automatizados (unittest) |

## O que ele demonstra (para falar na entrevista ou no CV)

- **Python:** CSV, validação de dados, funções, `argparse`, tratamento de erros
- **SQL:** `CREATE TABLE`, `INSERT` e `SELECT ... GROUP BY` no SQLite
- **Automação / RPA:** processo repetitivo completo, com log e relatório, sem intervenção manual — o mesmo fluxo de um robô em UiPath / Power Automate, só que em código
- **Testes:** 12 testes automatizados com `unittest` cobrindo e-mail, quantidade, preço, data e os totais do exemplo
- **Boas práticas:** script que roda com um comando, dados de exemplo, saída verificável

## Como falar dele numa candidatura

> "Criei um robô em Python que processa uma planilha de pedidos: valida os dados, grava em SQLite e gera relatório por produto e lista de erros com log. São 9 pedidos processados e 3 rejeitados com motivo, num total de R$ 4.762,80."

## A API (FastAPI) — o robô virou API REST

O arquivo `api.py` expõe o mesmo banco do robô pela web, como uma API REST de verdade — é a parte de "APIs" do plano de estudos.

```bash
pip install -r requirements.txt
uvicorn api:app --reload
```

Depois abra http://127.0.0.1:8000/docs para testar os endpoints no navegador:

| Endpoint | O que devolve |
| --- | --- |
| `GET /` | Status da API |
| `GET /pedidos` | Os 9 pedidos processados |
| `GET /pedidos/{id}` | Um pedido pelo id (404 se não existir) |
| `GET /resumo` | Total por produto — o mesmo `GROUP BY` do robô |

Testado: `/pedidos` devolve os 9 pedidos, `/resumo` bate com `relatorio/resumo.csv` (Monitor R$ 2.697,00 no topo) e `/pedidos/99` devolve 404.

## Captura de dados (BeautifulSoup + Requests) — o scraper

O arquivo `scraper_produtos.py` é o mini-exercício da candidatura Serasa Experian, já feito e testado: a mesma lógica do robô, só muda a fonte dos dados, que agora é uma página HTML em vez de um CSV.

```bash
pip install -r requirements.txt
python scraper_produtos.py
```

Parte 1 — tabela local (`pagina.html`): 3 produtos válidos, 1 rejeitado (teclado com preço negativo), total R$ 1.228,80. Válidos em `relatorio/produtos_capturados.csv`, rejeitados com o motivo em `relatorio/erros_captura.csv`.

Parte 2 — site real: baixa https://books.toscrape.com/ com Requests e captura os 5 primeiros livros com BeautifulSoup — 5 livros em `relatorio/livros_capturados.csv` (ex.: "A Light in the Attic", £51.77).

## Como falar dele numa candidatura

> "Também pratiquei captura de dados com BeautifulSoup e Requests: fiz um scraper que lê uma tabela HTML, valida os preços e separa os inválidos com motivo, e testei a mesma lógica num site real, capturando título e preço dos livros."

## Testes automatizados

```bash
python -m unittest test_robo_pedidos -v
```

São 12 testes, só com a biblioteca padrão: validação de e-mail, quantidade, preço e data, e a conferência dos números do exemplo (9 válidos, 3 rejeitados, R$ 4.762,80). Todos passando.

## Próximos passos (se quiser evoluir)

- Ler os pedidos de uma planilha Excel (`.xlsx`) em vez de CSV
- Enviar o resumo por e-mail automaticamente no final
- Agendar a execução diária (ex.: com o Agendador de Tarefas / cron)
- Conectar numa API real em vez de ler um arquivo
- Adicionar `POST /pedidos` para cadastrar um pedido novo pela API
