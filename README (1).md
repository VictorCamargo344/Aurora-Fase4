# SIGIC — Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia

**Missão Aurora Siger | Marte — Hellas Planitia | Fase 4 — FIAP**

Projeto acadêmico desenvolvido em **Python puro (somente biblioteca padrão)** que modela a infraestrutura de uma colônia marciana como um **grafo ponderado** e otimiza a distribuição de energia minimizando a perda de transmissão.

Continuidade das fases anteriores da Missão Aurora Siger:

| Fase | Sistema | Função |
|------|---------|--------|
| Fase 2 | MGPEB | Pouso e cadastro dos módulos |
| Fase 3 | [SIGER-3](https://github.com/VictorCamargo344/Aurora-Fase3) | Gerenciamento energético, decisão e previsão |
| **Fase 4** | **SIGIC** | **Conexão dos módulos em rede (grafo) e otimização de rotas de energia** |

---

## A rede da colônia

![Topologia da rede da colônia Aurora Siger](rede_colonia.png)

---

## O problema

Os 6 módulos da colônia (Habitat Alpha, MedBase, Reator Solar, BioLab, LogiStore e TerraBot) precisam ser conectados fisicamente por cabos de transmissão. Toda transmissão tem perda por efeito Joule, proporcional à distância e à carga. O sistema responde três perguntas:

1. Todos os módulos estão alcançáveis a partir de qualquer ponto da rede?
2. Qual é a rota de **menor perda energética** entre dois módulos?
3. Quais módulos são **pontos críticos** — aqueles cuja falha fragmentaria a rede?

---

## Modelagem matemática

A perda em cada trecho é modelada como:

```
perda(d, c) = COEF_PERDA × d × c
```

onde `d` é a distância do trecho (m), `c` a carga transportada (kWh, referência 1.0) e `COEF_PERDA = 0.001`. Por ser um modelo aditivo (a perda de um caminho é a soma das perdas dos trechos), a função é diretamente utilizável como peso de aresta para otimização via Dijkstra.

---

## Algoritmos implementados

Todos implementados do zero, sem bibliotecas externas (sem `networkx`, `numpy` ou `pandas`):

- **BFS (Busca em Largura)** — validação de conectividade global da rede, com fila FIFO;
- **DFS (Busca em Profundidade)** — exploração estrutural dos ramos da rede, via recursão;
- **Dijkstra** — rota de menor perda energética entre origem e destino, com relaxamento de arestas. Decisão de projeto: a seleção do nó de menor custo usa busca linear O(N) em vez de `heapq`, escolha consciente para manter a legibilidade em uma rede pequena (6 nós);
- **Detecção de pontos de articulação** — simulação de remoção de cada módulo seguida de teste de conectividade (BFS), cruzando o resultado com a prioridade do módulo (1 = suporte à vida) para emitir alertas de governança (ESG).

## Estruturas de dados

- **Dicionários** — atributos dos módulos e listas de adjacência (acesso O(1) por nome);
- **Listas** — coleções de módulos, caminhos gerados e linhas da matriz;
- **Tuplas** — conexões imutáveis `(origem, destino, distância)`;
- **Matriz de adjacência** (lista de listas N×N) — visão global das conexões.

---

## Funcionalidades (menu interativo no terminal)

1. **Visualizar a rede** — lista de adjacência com pesos (perdas) e matriz de adjacência formatada;
2. **Consultar um módulo** — telemetria, prioridade e vizinhos diretos;
3. **Explorar a rede** — BFS e DFS lado a lado a partir de uma origem;
4. **Rota de menor perda** — caminho ótimo via Dijkstra com a perda estimada em kWh;
5. **Detectar conexões críticas** — rotina ESG de pontos de articulação;
6. **Simular cenário operacional** — desligamento virtual de um módulo e previsão de quais módulos ficariam isolados;
7. **Sair.**

## Como executar

Requer apenas Python 3 (sem dependências externas):

```bash
python codigo_fonte.py
```

---

## Estrutura do repositório

```
Aurora-Fase4/
├── README.md                        # Este arquivo
├── codigo_fonte.py                  # Sistema SIGIC completo
├── rede_colonia.png                 # Infográfico da topologia da rede
├── Documentacao_complementar.pdf    # Documentação técnica detalhada
└── link_video.txt                   # Vídeo de demonstração
```

## Vídeo de demonstração

https://youtu.be/0u063NfeoAo

## Integrantes

- Victor de Camargo Gomes
- Pietra Fanticelli
- Rafael Gonçalves de Souza Pereira
- Ellen Kauane Rodrigues Alves
