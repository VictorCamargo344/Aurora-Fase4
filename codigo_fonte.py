# =============================================================================
#  SIGIC — Sistema Inteligente de Gerenciamento da Infraestrutura da Colonia
#  Missao Aurora Siger | Marte — Hellas Planitia | Fase 4
#
#  Continuidade do projeto:
#    Fase 2 (MGPEB)  -> pousou e cadastrou os modulos
#    Fase 3 (SIGER-3)-> gerenciou energia, decisao e previsao
#    Fase 4 (SIGIC)  -> conecta os modulos em rede (grafo) e otimiza a
#                       distribuicao de energia minimizando a PERDA de transmissao
#
#  Integrantes:
#    - Victor de Camargo Gomes
#    - Pietra Fanticelli
#    - Rafael Goncalves de Souza Pereira
#    - Ellen Kauane Rodrigues Alves
#  Regra tecnica: SOMENTE biblioteca padrao (sem pandas, numpy, networkx...)
# =============================================================================

# -----------------------------------------------------------------------------
#  IMPORTS — apenas standard library
# -----------------------------------------------------------------------------
import math   # usado na modelagem matematica da perda e como "infinito" no grafo
import copy   # usado para simular cenarios sem alterar o grafo original


# =============================================================================
#  ETAPA 1 — ESTRUTURA DE DADOS DA COLONIA (evolui o dados_colonia da Fase 3)
# =============================================================================
# JUSTIFICATIVA DAS ESTRUTURAS (exigida no criterio "Estruturas de dados"):
#   - DICIONARIO  : cada modulo e um dict (chave-valor) -> acesso direto por nome
#   - LISTA       : a colecao de modulos e a lista de conexoes sao listas
#   - TUPLA       : cada conexao e uma tupla (origem, destino, distancia) -> dado FIXO
#   - MATRIZ      : lista de listas (ETAPA 2) -> relacao entre todos os modulos
#
# Os 6 modulos sao os MESMOS das fases 2 e 3 (mantida a continuidade).
# Cada modulo carrega 'prioridade' (1 = suporte a vida) -> usada no ESG (ETAPA 5).

modulos = [
    # nome,            tipo,          consumo_kwh, prioridade, status
    {"nome": "Habitat Alpha", "tipo": "Habitacao",   "consumo_kwh": 30.0, "prioridade": 1, "status": "ativo"},
    {"nome": "MedBase",       "tipo": "Medicina",    "consumo_kwh": 20.0, "prioridade": 2, "status": "ativo"},
    {"nome": "Reator Solar",  "tipo": "Energia",     "consumo_kwh": 15.0, "prioridade": 2, "status": "ativo"},
    {"nome": "BioLab",        "tipo": "Laboratorio", "consumo_kwh": 10.0, "prioridade": 3, "status": "ativo"},
    {"nome": "LogiStore",     "tipo": "Logistica",   "consumo_kwh":  8.0, "prioridade": 4, "status": "ativo"},
    {"nome": "TerraBot",      "tipo": "Mineracao",   "consumo_kwh": 12.0, "prioridade": 5, "status": "ativo"},
]

# Conexoes fisicas entre modulos -> cada uma e uma TUPLA (origem, destino, distancia_m).
# A distancia (em metros) e usada para CALCULAR a perda energetica na ETAPA 3.
# O grafo e NAO direcionado: a energia flui nos dois sentidos.
#
# DESIGN DA REDE (topologia em malha): o Reator Solar (fonte) e o Habitat Alpha
# (centro de controle) sao os modulos mais conectados; LogiStore e TerraBot ficam
# na periferia. A malha cria caminhos alternativos, dando ao Dijkstra rotas para
# otimizar. A rede e CONEXA (todo modulo e alcancavel a partir de qualquer outro).
conexoes = [
    ("Habitat Alpha", "MedBase",      45),
    ("Habitat Alpha", "Reator Solar", 50),
    ("Habitat Alpha", "BioLab",       60),
    ("MedBase",       "Reator Solar", 40),
    ("Reator Solar",  "BioLab",       55),
    ("Reator Solar",  "LogiStore",    70),
    ("BioLab",        "LogiStore",    65),
    ("LogiStore",     "TerraBot",     80),
]


# =============================================================================
#  ETAPA 2 — CONSTRUCAO DO GRAFO (lista de adjacencia E matriz de adjacencia)
# =============================================================================

def calcular_perda(distancia_m, carga_kwh):
    """
    Converte a DISTANCIA fisica de um trecho na PERDA energetica daquele trecho.
    Esse valor sera o PESO da aresta usado pelo Dijkstra.
    A formula em si esta definida na ETAPA 3 (modelagem matematica).
    """
    return modelo_perda_energetica(distancia_m, carga_kwh)


def construir_lista_adjacencia(modulos, conexoes):
    """
    LISTA DE ADJACENCIA -> dict onde a chave e o nome do modulo e o valor e
    outro dict {vizinho: peso}. Boa para redes ESPARSAS e para percorrer vizinhos.
    """
    # PASSO 1: cria uma "gaveta" vazia para cada modulo
    adjacencia = {}
    for m in modulos:
        adjacencia[m["nome"]] = {}

    # PASSO 2: para cada conexao, registra o vizinho NOS DOIS lados
    # (grafo nao direcionado -> a energia flui de origem para destino e vice-versa)
    for origem, destino, distancia in conexoes:
        peso = calcular_perda(distancia, 1.0)   # carga de referencia = 1.0
        adjacencia[origem][destino] = peso
        adjacencia[destino][origem] = peso

    # PASSO 3: devolve o mapa pronto
    return adjacencia


def construir_matriz_adjacencia(modulos, conexoes):
    """
    MATRIZ DE ADJACENCIA -> tabela NxN (lista de listas) onde matriz[i][j] guarda
    a perda entre o modulo i e o modulo j (math.inf quando nao ha conexao).
    Boa para checar "existe conexao i-j?" em tempo constante e para redes DENSAS.
    Retorna (matriz, indice), onde 'indice' mapeia nome -> posicao na matriz.
    """
    # PASSO 1: mapa nome -> posicao (Habitat Alpha = 0, MedBase = 1, ...)
    indice = {}
    for i, m in enumerate(modulos):
        indice[m["nome"]] = i

    # PASSO 2: cria a tabela NxN cheia de "infinito" (ainda sem conexoes).
    # Usa-se compreensao de lista (e NAO [[inf]*n]*n) para que cada linha seja
    # um objeto independente -> evita a armadilha de linhas compartilhadas.
    n = len(modulos)
    matriz = [[math.inf] * n for _ in range(n)]

    # PASSO 3: para cada conexao, preenche a perda nos dois cruzamentos (i,j e j,i)
    for origem, destino, distancia in conexoes:
        i = indice[origem]
        j = indice[destino]
        peso = calcular_perda(distancia, 1.0)
        matriz[i][j] = peso
        matriz[j][i] = peso

    # PASSO 4: devolve a tabela E o mapa de posicoes
    return matriz, indice


def exibir_matriz(matriz, indice):
    """Imprime a matriz de adjacencia em formato de tabela legivel."""
    # Lista de nomes na ordem das posicoes da matriz
    nomes = list(indice.keys())

    print("\n  Matriz de Adjacencia (perda entre modulos; '.' = sem conexao):")
    print("  " + "-" * 60)
    # Cabecalho com as 3 primeiras letras de cada modulo
    cabecalho = "        " + " ".join(f"{nome[:3]:>6s}" for nome in nomes)
    print(cabecalho)
    # Cada linha da tabela
    for i, nome in enumerate(nomes):
        celulas = []
        for j in range(len(nomes)):
            valor = matriz[i][j]
            celulas.append("     ." if valor == math.inf else f"{valor:6.2f}")
        print(f"  {nome[:6]:>6s} " + " ".join(celulas))
    print()


# =============================================================================
#  ETAPA 3 — MODELAGEM MATEMATICA: PERDA ENERGETICA NA TRANSMISSAO
# =============================================================================
# FENOMENO MODELADO: quanto de energia se PERDE ao transmitir por um cabo de
# comprimento d. Fisicamente, a perda por efeito Joule cresce com o comprimento
# do condutor (mais resistencia) e com a carga transportada.
#
# FORMULA (modelo aditivo, compativel com Dijkstra):
#       perda(d, c) = COEF_PERDA * d * c
#   onde:
#       d           = distancia do trecho (m)
#       c           = carga transmitida (kWh) — carga de referencia
#       COEF_PERDA  = constante de perda por metro por kWh
#
# ANALISE QUALITATIVA (escrever no relatorio):
#   - A perda CRESCE linearmente com a distancia -> derivada d(perda)/d(d) = COEF*c
#     (constante e positiva) -> cada metro extra custa sempre a mesma energia.
#   - Por ser ADITIVA, a perda do CAMINHO inteiro e a soma das perdas dos trechos,
#     que e exatamente o que o Dijkstra minimiza -> a rota otima e a de MENOR perda.

# Constante de perda por metro por kWh (valor de referencia para a simulacao)
COEF_PERDA = 0.001


def modelo_perda_energetica(distancia_m, carga_kwh):
    """Retorna a perda (kWh) de um trecho. Implementa a formula perda = COEF * d * c."""
    return COEF_PERDA * distancia_m * carga_kwh


# =============================================================================
#  ETAPA 4 — ALGORITMOS DE REDE (BFS, DFS, Dijkstra)  [NUCLEO — 2,5 pts]
# =============================================================================

def bfs(adjacencia, origem):
    """
    BUSCA EM LARGURA (Breadth-First Search).
    Explora a rede em "ondas": primeiro os vizinhos diretos da origem,
    depois os vizinhos dos vizinhos, e assim por diante.
    Responde: "quais modulos sao alcancaveis a partir da origem?"
    Usa uma FILA (FIFO - o primeiro a entrar e o primeiro a sair).
    """
    # Comeca marcando a origem como visitada e colocando-a na fila
    visitados = [origem]
    fila = [origem]

    # Enquanto houver modulos na fila para explorar
    while fila:
        # Retira o primeiro da fila (FIFO) para examinar seus vizinhos
        atual = fila.pop(0)

        # Olha cada vizinho do modulo atual no grafo
        for vizinho in adjacencia[atual]:
            # Se ainda nao foi visitado, marca e poe no fim da fila
            # (para que os vizinhos DELE sejam explorados depois)
            if vizinho not in visitados:
                visitados.append(vizinho)
                fila.append(vizinho)

    # Devolve a lista de modulos na ordem em que foram descobertos
    return visitados


def dfs(adjacencia, origem, visitados=None):
    """
    BUSCA EM PROFUNDIDADE (Depth-First Search).
    Mergulha o maximo possivel em um caminho antes de voltar e tentar outro.
    Usa RECURSAO: a propria funcao se chama para cada vizinho novo,
    o que funciona como uma PILHA (LIFO) automatica.
    """
    # Na primeira chamada, cria a lista vazia de visitados.
    # (Nao se usa [] direto no parametro por uma armadilha do Python
    #  com valores padrao mutaveis - por isso o truque do None.)
    if visitados is None:
        visitados = []

    # Marca o modulo atual como visitado
    visitados.append(origem)

    # Para cada vizinho ainda nao visitado, MERGULHA nele (chamada recursiva)
    for vizinho in adjacencia[origem]:
        if vizinho not in visitados:
            dfs(adjacencia, vizinho, visitados)

    # Devolve a lista na ordem de visita (mergulho)
    return visitados


def dijkstra(adjacencia, origem, destino):
    """
    CAMINHO DE MENOR PERDA ENERGETICA entre origem e destino.
    Como NAO usamos heapq, a cada passo escolhemos o modulo nao-visitado
    de menor perda por BUSCA LINEAR (mesmo padrao do buscar_menor_combustivel
    da Fase 2). Adequado para uma rede pequena como a da colonia.
    Retorna (caminho, perda_total).
    """
    # PASSO 1: no inicio, a perda ate a origem e 0 e ate todos os outros e infinita
    dist = {modulo: math.inf for modulo in adjacencia}
    dist[origem] = 0
    anterior = {modulo: None for modulo in adjacencia}  # para reconstruir o caminho
    visitados = set()

    # PASSO 2: repete ate visitar todos os modulos alcancaveis
    while len(visitados) < len(adjacencia):
        # (a) BUSCA LINEAR: acha o modulo nao-visitado de MENOR perda atual
        atual = None
        menor = math.inf
        for modulo in adjacencia:
            if modulo not in visitados and dist[modulo] < menor:
                menor = dist[modulo]
                atual = modulo

        # se sobraram apenas modulos inalcancaveis (perda infinita), para
        if atual is None:
            break

        # (b) marca o escolhido como visitado
        visitados.add(atual)

        # (c) RELAXAMENTO: para cada vizinho, ve se passar por 'atual' e mais barato
        for vizinho, peso in adjacencia[atual].items():
            nova_perda = dist[atual] + peso
            if nova_perda < dist[vizinho]:
                dist[vizinho] = nova_perda      # achou caminho melhor
                anterior[vizinho] = atual       # lembra de onde veio

    # PASSO 3: reconstroi o caminho andando do destino para tras
    caminho = []
    no = destino
    while no is not None:
        caminho.append(no)
        no = anterior[no]
    caminho.reverse()  # estava de tras pra frente, inverte

    # PASSO 4: devolve o caminho e a perda total ate o destino
    return caminho, dist[destino]


# =============================================================================
#  ETAPA 5 — CONEXOES CRITICAS / GOVERNANCA  (ESG — detectar pontos fracos)
# =============================================================================

def detectar_modulos_criticos(adjacencia, modulos):
    """
    Identifica modulos cuja REMOCAO desconecta a rede (pontos de articulacao).
    Sao os nos que a governanca deve proteger primeiro — ainda mais se forem de
    prioridade 1 ou 2 (Habitat, MedBase, Reator).

    Estrategia SIMPLES (sem algoritmo de Tarjan): para cada modulo,
      1. remover ele do grafo (copia),
      2. rodar BFS a partir de qualquer no restante,
      3. se o BFS NAO alcancar todos os outros -> o modulo removido era CRITICO.
    """
    criticos = []
    nomes = [m["nome"] for m in modulos]

    # Testa, um por um, o que acontece se cada modulo for removido
    for alvo in nomes:
        # Copia a rede e remove o 'alvo' e todas as suas conexoes
        copia = copy.deepcopy(adjacencia)
        del copia[alvo]
        for vizinhos in copia.values():
            vizinhos.pop(alvo, None)

        # Roda BFS a partir de qualquer modulo que sobrou
        restantes = list(copia.keys())
        if not restantes:
            continue
        alcancados = bfs(copia, restantes[0])

        # Se o BFS nao alcancou TODOS os que sobraram, a rede se partiu
        # => o modulo removido era um ponto critico
        if len(alcancados) < len(restantes):
            criticos.append(alvo)

    return criticos


# =============================================================================
#  ETAPA 6 — MENU DE NAVEGACAO NO TERMINAL  (requisito de entregavel)
# =============================================================================
# Este bloco e "casca" (nao tem logica de algoritmo): ele apenas CHAMA as
# funcoes acima e organiza a entrada/saida para o usuario no terminal.

def exibir_rede(adjacencia):
    """Mostra a lista de adjacencia de forma legivel (vizinhos e perdas)."""
    print("\n  Rede da Colonia Aurora Siger (modulo -> vizinhos | perda):")
    print("  " + "-" * 52)
    for modulo, vizinhos in adjacencia.items():
        ligacoes = ", ".join(f"{v} ({p:.2f})" for v, p in vizinhos.items())
        print(f"   {modulo:15s} -> {ligacoes}")
    print()


def menu():
    """Loop principal de navegacao no terminal."""
    # Constroi as DUAS representacoes do grafo uma unica vez ao iniciar o sistema:
    # a lista de adjacencia (usada pelos algoritmos) e a matriz (exibida na opcao 1).
    adjacencia = construir_lista_adjacencia(modulos, conexoes)
    matriz, indice = construir_matriz_adjacencia(modulos, conexoes)

    while True:
        print("=" * 55)
        print("   🛰  SIGIC — Infraestrutura da Colonia Aurora Siger")
        print("=" * 55)
        print("  1. Visualizar a rede da colonia (lista e matriz)")
        print("  2. Consultar um modulo")
        print("  3. Explorar a rede (BFS / DFS)")
        print("  4. Rota de menor perda energetica (Dijkstra)")
        print("  5. Detectar conexoes criticas (governanca)")
        print("  6. Simular cenario operacional")
        print("  0. Sair")
        print("-" * 55)

        opcao = input("  Escolha uma opcao: ").strip()

        # --- OPCAO 1: mostra a rede nas DUAS representacoes (lista e matriz) ---
        if opcao == "1":
            exibir_rede(adjacencia)
            exibir_matriz(matriz, indice)

        # --- OPCAO 2: consulta os dados de um modulo especifico ---
        elif opcao == "2":
            nome = input("  Nome do modulo: ").strip()
            # Procura o modulo na lista pelo nome
            achado = None
            for m in modulos:
                if m["nome"] == nome:
                    achado = m
                    break
            if achado is None:
                print("\n  ⚠️  Modulo nao encontrado.\n")
            else:
                print(f"\n  {achado['nome']} ({achado['tipo']})")
                print(f"    Consumo: {achado['consumo_kwh']} kWh | "
                      f"Prioridade: {achado['prioridade']} | Status: {achado['status']}")
                print(f"    Vizinhos: {', '.join(adjacencia[nome])}\n")

        # --- OPCAO 3: explora a rede com BFS e DFS lado a lado ---
        elif opcao == "3":
            origem = input("  Modulo de origem: ").strip()
            if origem not in adjacencia:
                print("\n  ⚠️  Modulo nao encontrado.\n")
            else:
                # BFS - explora em largura (ondas, de perto para longe)
                print(f"\n  BFS (largura) a partir de {origem}:")
                print("   ", " -> ".join(bfs(adjacencia, origem)))
                # DFS - explora em profundidade (mergulha ate o fim)
                print(f"\n  DFS (profundidade) a partir de {origem}:")
                print("   ", " -> ".join(dfs(adjacencia, origem)))
                print()

        # --- OPCAO 4: rota de menor perda energetica (Dijkstra) ---
        elif opcao == "4":
            origem = input("  Origem: ").strip()
            destino = input("  Destino: ").strip()
            if origem not in adjacencia or destino not in adjacencia:
                print("\n  ⚠️  Modulo nao encontrado.\n")
            else:
                caminho, perda = dijkstra(adjacencia, origem, destino)
                print(f"\n  Rota de menor perda: {' -> '.join(caminho)}")
                print(f"  Perda total estimada: {perda:.3f} kWh\n")

        # --- OPCAO 5: detecta modulos criticos (governanca / ESG) ---
        elif opcao == "5":
            criticos = detectar_modulos_criticos(adjacencia, modulos)
            print("\n  Conexoes criticas (governanca):")
            if not criticos:
                print("    Nenhum modulo critico - rede resiliente.\n")
            else:
                for nome in criticos:
                    # Destaca os de prioridade 1 e 2 (suporte a vida)
                    prio = next(m["prioridade"] for m in modulos if m["nome"] == nome)
                    alerta = "  <-- CRITICO (suporte a vida!)" if prio <= 2 else ""
                    print(f"    {nome} (P{prio}){alerta}")
                print()

        # --- OPCAO 6: simula o desligamento de um modulo ---
        elif opcao == "6":
            alvo = input("  Modulo a desligar (simulacao): ").strip()
            if alvo not in adjacencia:
                print("\n  ⚠️  Modulo nao encontrado.\n")
            else:
                # Copia a rede e remove o modulo (sem afetar o original)
                copia = copy.deepcopy(adjacencia)
                del copia[alvo]
                for vizinhos in copia.values():
                    vizinhos.pop(alvo, None)
                # Roda BFS no que sobrou para ver se a rede continua inteira
                restantes = list(copia.keys())
                alcancados = bfs(copia, restantes[0])
                print(f"\n  Simulando desligamento de {alvo}...")
                if len(alcancados) < len(restantes):
                    isolados = set(restantes) - set(alcancados)
                    print(f"    REDE PARTIDA! Modulos isolados: {', '.join(isolados)}\n")
                else:
                    print("    Rede continua conexa - sem isolamento.\n")

        # --- OPCAO 0: encerra o sistema ---
        elif opcao == "0":
            print("\n  Encerrando o SIGIC. Ate logo! 🚀\n")
            break

        else:
            print("\n  ⚠️  Opcao invalida. Tente novamente.\n")


# -----------------------------------------------------------------------------
#  PONTO DE ENTRADA
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    menu()
