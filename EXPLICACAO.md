# Análise de Custo de Refino em Ragnarok Online com Cadeias de Markov

## As Grandes Perguntas

- Se eu quero refinar um item até o **+10**, o que compensa mais: usar BSB do **+7 → +8** ou do **+8 → +9**?
- Compensa usar BSB em **todos os passos**?
- Compensa deixar o refino **voltar**?
- Compensa **correr o risco de quebrar a arma**?
- Vale a pena **comprar a arma já refinada no +12** ou tentar refinar uma eu mesmo?

Essas são perguntas que este artigo responde modelando o processo de refino como uma **Cadeia de Markov Absorvente**.

> **TLDR**: Pule para a conclusão no final.

---

## Premissas

Para manter a análise clara e concisa, algumas simplificações foram feitas:

### Escopo
- Análise focada em **armas lvl 4 ou armaduras durante eventos de refino**
  - ⚠️ **Importante**: Esta análise se aplica **apenas durante eventos de refino**, onde as taxas de sucesso são aumentadas. Fora de eventos, as probabilidades de sucesso são **muito menores** e os cálculos devem ser refeitos com as taxas apropriadas.
- Refino começando do **+4** (excluindo a parte trivial)
- Refinamento até o **+12** apenas (o nível alvo é tratado como um **estado absorvente**)

### Regras do Servidor
- Esta análise é baseada nas regras do **Ragnarok Online LATAM (ROLATAM)**.
- Outros servidores podem ter taxas de sucesso diferentes, limites de segurança (safe limit) distintos ou comportamentos diferentes para minérios especiais.

### Mecânicas
- Do **+4 ao +6**: minérios enriquecidos (maior chance de sucesso, mas com chance de quebra)
- Do **+7 em diante**: minérios perfeitos (não quebram, mas podem voltar 1 nível)
- **Bênção do Ferreiro (BSB)**: Item consumível que impede a perda de refino ou quebra em caso de falha.

### Custos Considerados
- ❌ Custo da tentativa de refino (negligenciável)
- ✅ Custo de **perder o equipamento** (mais importante)
- ✅ Custo dos **minérios**
- ✅ Custo da **BSB** (quando usada)

### Generalidade
Apesar do foco em casos específicos, não há perda de generalidade. O racional usado aqui pode ser adaptado para outros casos.

---

## O Processo de Refino no ROLATAM

Com as premissas acima, o refino funciona assim:

1. **Até +4**: Itens podem ser refinados com minérios normais **sem chance de quebrar**.
2. **+4 até +7**: Uso de minérios enriquecidos. Existe **chance de quebra** em caso de falha.
3. **+7 em diante**: Uso de minérios perfeitos. O item **não quebra**, mas pode **voltar 1 nível** em caso de falha.
4. **Uso de BSB**: A Bênção do Ferreiro pode ser usada do +7 ao +15 para impedir a volta de nível (ou quebra, se aplicada em níveis baixos). Ela é consumida em 100% das tentativas.

---

## O Custo do Refino

### Componentes do Custo

O maior custo é a **perda do equipamento** se ele quebrar. Os custos secundários são:
- Minérios enriquecidos
- Minérios perfeitos
- Bênção do Ferreiro (BSB)

> **Nota**: O custo de cada tentativa de refino (em zenny) é negligenciável comparado aos materiais, então é desprezado nesta análise.

### Por Que Calcular o Custo Esperado?

Para calcular o **custo esperado** de refino, precisamos conhecer:
1. **Probabilidade do item quebrar** (custo de perda total do equipamento)
2. **Quantidade esperada de visitas** a cada nível de refino

Por exemplo, existe uma chance de ficar alternando entre **+7 e +8** várias vezes. Isso afeta quantos minérios você realmente usa.

---

## Valor Esperado

### Definição

**Valor Esperado** é a média ponderada dos possíveis resultados de uma variável aleatória, usando as probabilidades como pesos. É o resultado **médio que se espera no longo prazo** se o experimento for repetido muitas vezes.

**Fórmula** (variável discreta):

Para uma variável aleatória discreta $X$, o valor esperado é:

$$E[X] = \sum_i (x_i \cdot P(X = x_i))$$

### No Nosso Contexto

Precisamos calcular:
- **Valor esperado de quebra**: qual a chance real do item quebrar?
- **Valor esperado de visitas**: quantas vezes passamos por cada nível de refino em média?

---

## Por Que a Teoria Elementar Não Atende?

### Exemplo Simples: +4 → +6

Com probabilidades simples (95% de +4 → +5, 80% de +5 → +6), usamos a **regra da multiplicação**:

$$P(+4 \to +6) = 0.95 \times 0.80 = 0.76$$

**Interpretação**: "A chance de ir de +4 para +5 **E** depois de +5 para +6"

### Exemplo Complexo: +7 → +9

Seria tão simples assim?

$$P(+7 \to +9) = 0.60 \times 0.50 = 0.30$$

**Não!** Este cálculo considera apenas **um caminho possível**: sucesso direto em ambas as tentativas.

#### Problema: Múltiplos Caminhos

Devido à mecânica de **voltar um nível**, existem infinitos caminhos possíveis:

**Caminho 1**: +7 → +8 → +9 (direto)
$$P = 0.60 \times 0.50 = 0.30$$

**Caminho 2**: +7 → +8 → +7 → +8 → +9 (uma volta intermediária)
$$P = 0.60 \times 0.50 \times 0.60 \times 0.50 = 0.09$$

**Caminho 3**: +7 → +6 → +7 → +8 → +7 → +8 → +7 → +8 → +9 (múltiplas voltas)
$$P = 0.40 \times 0.80 \times 0.60 \times 0.40 \times 0.60 \times 0.40 \times 0.60 \times 0.50 = 0.0055$$

E existem **infinitos outros caminhos**... quanto mais complexo o caminho, menor a probabilidade, mas **todos contribuem** para a probabilidade total.

**O desafio**: Encontrar uma forma de somar essas infinitas probabilidades para obter o resultado correto.

---

## Processos Estocásticos

### Definição

Um **processo estocástico** é uma sequência de variáveis aleatórias que evoluem ao longo do tempo ou espaço, descrevendo fenômenos com **incerteza**.

### Refino como Processo Estocástico

O refino de um item é um processo estocástico perfeito:
- **Começa** em um nível de refino específico (+4)
- **Evolui** no tempo através de tentativas de refino
- **Transições** entre estados com probabilidades conhecidas
- **Termina** em um de dois **estados absorventes**: sucesso (+12) ou quebra

```mermaid
graph LR
    S4((+4)) -- 95% --> S5((+5))
    S4 -- 5% --> B[Quebra]
    S5 -- 80% --> S6((+6))
    S5 -- 20% --> B
    S6 -- 80% --> S7((+7))
    S6 -- 20% --> B
    S7 -- 60% --> S8((+8))
    S7 -- 40% --> S6
    S8 -- 50% --> S9((+9))
    S8 -- 50% --> S7
    S9 -- 35% --> S10((+10))
    S9 -- 65% --> S8
    S10 -- 20% --> S11((+11))
    S10 -- 80% --> S9
    S11 -- 20% --> S12[+12 Sucesso]
    S11 -- 80% --> S10
    
    style S12 fill:#f9f,stroke:#333,stroke-width:4px
    style B fill:#f66,stroke:#333,stroke-width:4px
```

### Tabela de Transições

As probabilidades de transição para cada nível:

| Transição | Sucesso | Falha (volta ou quebra) |
|-----------|---------|------------------------|
| +4 → +5  | 95%     | 5% (quebra)            |
| +5 → +6  | 80%     | 20% (quebra)           |
| +6 → +7  | 80%     | 20% (quebra)           |
| +7 → +8  | 60%     | 40% (volta → +6)       |
| +8 → +9  | 50%     | 50% (volta → +7)       |
| +9 → +10 | 35%     | 65% (volta → +8)       |
| +10 → +11| 20%     | 80% (volta → +9)       |
| +11 → +12| 20%     | 80% (volta → +10)      |

### Uso de Bênção do Ferreiro (BSB)

A BSB **impede volta ou quebra**, mas é consumida **100% das vezes** em:

| Transição | Quantidade |
|-----------|-----------|
| +7 → +8  | 1 unidade |
| +8 → +9  | 2 unidades |
| +9 → +10 | 4 unidades |
| +10 → +11| 7 unidades |
| +11 → +12| 11 unidades |
| +12 → +13| 16 unidades |

---

## Cadeia de Markov Absorvente

### Definição

Uma **Cadeia de Markov** é um processo estocástico onde:
- A probabilidade de transição para o **próximo estado depende apenas do estado atual**
- Não depende de como você chegou lá (sem "memória")

Uma **Cadeia de Markov Absorvente** possui:
- **Pelo menos um estado absorvente**: um estado que, uma vez alcançado, **não pode ser deixado**
- **Todos os outros estados** têm probabilidade positiva de chegar a um estado absorvente em tempo finito

### Por Que Aplicar ao Refino?

1. **Propriedade de Markov**: As chances de refino dependem **apenas do nível atual**
2. **Estados Absorventes**: Sempre terminamos em sucesso (+12) ou quebra (B)
3. **Tempo Finito**: Sempre chegaremos a um estado absorvente (premissa: não falta minério)

Ao modelar como Cadeia de Markov, ganhamos acesso a **ferramentas matemáticas poderosas** para calcular:
- Probabilidade de sucesso/quebra
- **Valor esperado de visitas** a cada nível
- **Custo esperado** total

---

## Estados e Transições (Definição Formal)

Para trabalhar com Cadeias de Markov, vamos definir formalmente o **espaço de estados**.

### Estados

Vamos chamar os estados de:

- **S4, S5, ..., S11**: Estados **transientes** (o item ainda está em processo).
- **S12**: Estado **absorvente** de sucesso (o objetivo foi alcançado).
- **B**: Estado **absorvente** de quebra (o item foi perdido).

Para a implementação computacional (como nos scripts Python deste repo), mapeamos esses estados para índices de uma matriz:

| Estado | Índice | Tipo |
| :--- | :--- | :--- |
| S4 | 0 | Transiente |
| S5 | 1 | Transiente |
| S6 | 2 | Transiente |
| S7 | 3 | Transiente |
| S8 | 4 | Transiente |
| S9 | 5 | Transiente |
| S10 | 6 | Transiente |
| S11 | 7 | Transiente |
| S12 | 8 | Absorvente |
| B | 9 | Absorvente |

Neste artigo, consideramos que o processo começa sempre em **S4** (índice 0).

### O que é uma transição

Uma **transição** é uma tentativa de refino. Em uma tentativa, o item sai de um estado (por exemplo, **S7**) e vai para outro (por exemplo, **S8**, **S6** ou **B**), com probabilidades conhecidas.

Para cada nível, as falhas podem significar coisas diferentes:

- **Quebra**: o item vai para **B** (estado absorvente)
- **Volta**: o item perde 1 nível (por exemplo, **S9 → S8**)
- **Sucesso**: o item ganha 1 nível (por exemplo, **S9 → S10**)

Observação importante: do **+7 em diante**, usando minérios perfeitos, **não existe quebra** — só existe “sucesso” ou “volta”. Já em níveis onde há chance de quebra, a falha manda para **B**.

---

## Construindo a Matriz de Transição $P$ (Sem BSB e Com BSB)

A Cadeia de Markov é representada por uma matriz quadrada $P$ onde cada entrada $P_{i,j}$ significa:

$$P_{i,j} = P(\text{próximo estado} = j\mid \text{estado atual} = i)$$

Ou seja: a **probabilidade de ir do estado $i$ para o estado $j$ em uma tentativa**.

### Sem BSB

Sem usar BSB, as linhas da matriz seguem exatamente as mecânicas do refino:

- Exemplo em **S4**: $P_{S4,S5}=0{,}95$ e $P_{S4,B}=0{,}05$
- Exemplo em **S9**: $P_{S9,S10}=0{,}35$ e $P_{S9,S8}=0{,}65$

#### Exemplo: matriz de transição sem BSB

O processo de refino do +4 ao +12 **sem usar BSB** pode ser representado com a seguinte **matriz de transição**:

![Matriz de transição do refino do +4 ao +12 sem BSB. Linhas/colunas representam estados (S4..S12 e B). Os valores não-zero indicam a probabilidade de ir do estado da linha para o estado da coluna em uma tentativa.](matrix-1.png)

**Descrição (acessibilidade)**: A matriz tem estados transientes **S4 a S11** e dois estados absorventes (**S12** = sucesso, **B** = quebra). As transições principais são: **S4→S5 (0,95)** e **S4→B (0,05)**; **S5→S6 (0,80)** e **S5→B (0,20)**; **S6→S7 (0,80)** e **S6→B (0,20)**; **S7→S8 (0,60)** e **S7→S6 (0,40)**; **S8→S9 (0,50)** e **S8→S7 (0,50)**; **S9→S10 (0,35)** e **S9→S8 (0,65)**; **S10→S11 (0,20)** e **S10→S9 (0,80)**; **S11→S12 (0,20)** e **S11→S10 (0,80)**. Nos absorventes, **S12→S12 (1,00)** e **B→B (1,00)**.

Como interpretar (exemplos rápidos):

- Na linha **S4**: 95% de chance de ir para **S5** (+5) e 5% de chance de ir para **B** (quebra)
- Na linha **S10**: 80% de chance de voltar para **S9** (+9) e 20% de chance de avançar para **S11** (+11)

> **Nota**: Esta matriz não inclui o uso de BSB.

### Com BSB (como a BSB altera linhas específicas)

A BSB altera o comportamento **somente** nos níveis onde existe “volta”. A intuição é:

- Sem BSB: a falha em **S7** te manda para **S6** (volta)
- Com BSB: a falha em **S7** **não te faz voltar** (você permanece em **S7**)

Formalmente, para um nível $k$ onde a falha seria “voltar 1 nível”, a linha muda assim:

- **Sem BSB**: $P_{S_k,S_{k-1}} = p_{volta}$
- **Com BSB**: $P_{S_k,S_k} = p_{volta}$

O termo de sucesso ($P_{S_k,S_{k+1}}$) continua o mesmo.

Exemplo com números em **S9**:

- Sem BSB: $P_{S9,S10}=0{,}35$ e $P_{S9,S8}=0{,}65$
- Com BSB: $P_{S9,S10}=0{,}35$ e $P_{S9,S9}=0{,}65$

Isso explica por que, na prática, “usar BSB em um nível” é equivalente a **trocar o destino da probabilidade de falha** (de “voltar” para “ficar”).

---

## Separando $P$ em Blocos: $Q$ (Transientes) e $R$ (Absorventes)

O grande truque das Cadeias de Markov absorventes é reorganizar $P$ de forma que os estados transientes venham primeiro e os absorventes por último.

No nosso caso:

- **Transientes**: $S4$ até $S11$ (você pode sair deles)
- **Absorventes**: $S12$ (sucesso) e $B$ (quebra)

Com essa ordem, $P$ pode ser escrita em blocos:

$$P = \begin{bmatrix} Q & R \\ 0 & I \end{bmatrix}$$

Onde:

- $Q$ contém probabilidades **entre estados transientes**
- $R$ contém probabilidades de ir de **transiente → absorvente**
- $0$ é uma matriz de zeros (absorventes não voltam para transientes)
- $I$ é a identidade (absorventes permanecem em si mesmos)

Por que isso é útil? Porque quase tudo que a gente quer (probabilidade final de sucesso/quebra e número médio de visitas) pode ser derivado de $Q$ e $R$.

---

## Matriz Fundamental $N=(I-Q)^{-1}$ (o “quantas vezes eu passo por cada refino”)

Definimos a **matriz fundamental** como:

$$N = (I - Q)^{-1}$$

Intuição prática:

- $N$ nos diz **quantas vezes esperamos visitar cada estado transiente**, antes do processo terminar em um absorvente.
- Em particular, se começamos em **S4**, a **linha de S4 em $N$** nos dá o número esperado de visitas em **S4, S5, ..., S11**.

Isso é exatamente o que precisamos para custo:

- Se eu sei “quantas vezes passo por S7 em média”, eu sei “quantos minérios perfeitos eu gasto em S7 em média”.
- Se eu uso BSB em S9 e sei quantas vezes visito S9, consigo calcular quantas unidades de BSB consumo em média naquele nível.

> Em resumo: $N$ transforma um problema com infinitos caminhos possíveis em uma conta fechada e prática.

### Por que $N=(I-Q)^{-1}$? (Derivação)

Essa fórmula é a versão “matricial” da **série geométrica**.

#### 1) Caso escalar: a série geométrica

Considere, para um número real $q$:

$$S_n = 1 + q + q^2 + \dots + q^n$$

Multiplicando por $q$ e subtraindo:

$$qS_n = q + q^2 + \dots + q^{n+1}$$
$$S_n - qS_n = 1 - q^{n+1}$$
$$S_n(1-q) = 1 - q^{n+1}$$
$$S_n = \frac{1-q^{n+1}}{1-q}$$

Se $|q|<1$, então $q^{n+1}\to 0$ quando $n\to\infty$, e obtemos:

$$1 + q + q^2 + \dots = \frac{1}{1-q}$$

#### 2) Caso matricial: a série geométrica com $Q$

Agora faça o mesmo raciocínio com uma matriz $Q$ (dos estados transientes):

$$S_n = I + Q + Q^2 + \dots + Q^n$$

Multiplicando por $Q$ e subtraindo:

$$QS_n = Q + Q^2 + \dots + Q^{n+1}$$
$$S_n - QS_n = I - Q^{n+1}$$
$$ (I-Q)S_n = I - Q^{n+1}$$

Em cadeias absorventes, a probabilidade de ficar para sempre nos estados transientes é zero; isso implica que $Q^{n}\to 0$ quando $n\to\infty$. 

**Por que isso acontece?** Tecnicamente, o **raio espectral** de $Q$ (o maior autovalor em valor absoluto) é menor que 1. Isso significa que, a cada tentativa, a "massa de probabilidade" nos estados transientes diminui geometricamente — em outras palavras, você inevitavelmente será "sugado" para um dos estados absorventes (sucesso ou quebra). Matematicamente, potências sucessivas de $Q$ convergem para a matriz zero.

Tomando o limite:

$$ (I-Q)\,\underbrace{\left(I + Q + Q^2 + \dots\right)}_{N} = I$$

Logo:

$$N = I + Q + Q^2 + \dots = (I-Q)^{-1}$$

Neste contexto, as operações matriciais têm um significado físico muito claro:

- **Multiplicação ($Q^k$)**: Representa a **passagem do tempo** (ou tentativas). Se $Q$ descreve o que acontece em 1 tentativa, $Q^2$ descreve o que acontece após exatamente 2 tentativas, $Q^3$ após 3, e assim por diante. Multiplicar matrizes aqui é como "seguir as setas" do fluxograma de refino por múltiplos passos.
- **Soma ($I + Q + Q^2 + \dots$)**: Representa o **acúmulo total**. Como cada termo $Q^k$ nos dá a probabilidade de estar em um nível no momento $k$, ao somarmos todos os momentos possíveis, obtemos o **número médio de vezes** que visitaremos cada nível de refino antes do processo terminar (sucesso ou quebra).

Interpretação direta: a matriz fundamental $N$ consolida toda a "jornada" de idas e vindas do refino em um único valor médio de visitas por nível.

---

## Probabilidades de Absorção (Sucesso e Quebra)

Agora que temos $Q$ e a matriz fundamental $N$, conseguimos calcular algo que interessa diretamente ao jogador:

- Qual é a **chance final de chegar no +12**?
- Qual é a **chance final de quebrar o item**?

Essas probabilidades são chamadas de **probabilidades de absorção**.

### A matriz $B = N\,R$

Lembre que $R$ é a **matriz de saída**: ela contém as probabilidades de dar o "pulo final" de um estado transiente para um absorvente (Sucesso ou Quebra) em uma única tentativa.

$$B = N\,R$$

**A intuição por trás da multiplicação $N \times R$**:
Imagine que para ter sucesso, você precisa primeiro "visitar" os níveis de refino e depois "acertar o pulo" para o próximo nível.
- $N$ (Matriz Fundamental): "Quantas vezes eu visito cada nível?"
- $R$ (Matriz de Saída): "Qual a chance de eu sair do sistema (sucesso/quebra) a partir de cada nível?"

Ao multiplicar as duas, você está somando as chances de sucesso de todas as vezes que você passou por cada nível. É como dizer: *"Eu passo pelo +11 em média 1,25 vezes, e cada vez que estou lá tenho 20% de chance de sucesso. Logo, minha chance total vinda do +11 é $1,25 \times 0,20 = 0,25$ (ou 25%)"*.

No nosso caso, os absorventes são:

- **S12** (sucesso)
- **B** (quebra)

Então calculamos:

$$B = N\,R$$

Interpretação:

- $B_{i,\,S12}$ é a probabilidade de **eventualmente** terminar em **S12** (sucesso), começando do estado $i$.
- $B_{i,\,B}$ é a probabilidade de **eventualmente** terminar em **B** (quebra), começando do estado $i$.

Como sempre terminamos em algum absorvente (premissas do modelo), vale:

$$B_{i,\,S12} + B_{i,\,B} = 1$$

### Como interpretar na prática

Como o processo começa em **S4**, as duas métricas principais são:

- **Taxa de sucesso**: $\;B_{S4,\,S12}$
- **Taxa de quebra**: $\;B_{S4,\,B}$

Isso permite comparar estratégias (por exemplo, onde usar BSB) sem “chutar”:

- Se uma estratégia aumenta $B_{S4,\,S12}$, ela aumenta sua chance de terminar o refino.
- Se uma estratégia diminui voltas, normalmente ela reduz o número de tentativas (e por consequência reduz consumo de minério/BSB), mas isso a gente vai quantificar na parte de custo.

### (Opcional) Número esperado de tentativas até terminar

Além das probabilidades finais, muitas vezes queremos saber “quantas tentativas, em média, até acabar (sucesso ou quebra)”.

Defina um vetor coluna $\mathbf{1}$ (todos 1) do tamanho dos estados transientes. Então:

$$\mathbf{t} = N\,\mathbf{1}$$

Onde $t_i$ é o número esperado de tentativas até absorção começando do estado $i$. Em especial, $t_{S4}$ é o número esperado de tentativas a partir do +4.

---

## Custo Esperado (Minérios + BSB + Perda do Item)

Agora vamos conectar a matemática com o que importa para comparar estratégias: **zenny esperado**.

A ideia central é:

- $N$ nos diz **quantas vezes passamos por cada estado** em média.
- Cada visita a um estado corresponde, na prática, a **uma tentativa** naquele nível (gastando minério, e talvez BSB).
- A chance de quebrar entra como um custo esperado adicional (probabilidade × preço do item).

### 1) Visitas esperadas por estado

Se o processo começa em **S4**, então a linha correspondente em $N$ dá:

$$v_j = N_{S4,\,j}$$

onde $v_j$ é o número esperado de visitas ao estado transiente $j$ (por exemplo $j=S7$).

Na prática: $v_{S7}$ é “quantas tentativas no +7 eu faço em média até o processo terminar”.

### 2) Custo esperado de minérios

Defina $c_j$ como o custo do minério usado quando estamos no estado $j$.

Então o custo esperado total de minérios é:

$$C_{\text{min}} = \sum_{j\in T} v_j\,c_j$$

onde $T$ é o conjunto de estados transientes (por exemplo, $S4$ a $S11$ no +12).

Exemplo de parametrização:

- Do **+4 ao +6**: custo do minério enriquecido
- Do **+7 em diante**: custo do minério perfeito

### 3) Custo esperado de BSB

Se você usa BSB em alguns níveis, ela é consumida **em toda tentativa naquele nível**, independentemente de sucesso ou falha.

Defina:

- $u_j$ = número de unidades de BSB consumidas por tentativa no estado $j$ (por exemplo, $u_{S9}=4$)
- $c_{\text{BSB}}$ = custo em zenny de 1 unidade de BSB
- $\mathbb{1}_{\text{usa BSB em }j}$ = **função indicadora** que vale 1 se você usa BSB no estado $j$, e 0 caso contrário (é uma forma matemática de "ligar/desligar" o custo de BSB dependendo da estratégia escolhida)

Então o custo esperado de BSB é:

$$C_{\text{BSB}} = \sum_{j\in T} v_j\,\mathbb{1}_{\text{usa BSB em }j}\,u_j\,c_{\text{BSB}}$$

Essa fórmula deixa explícito que a BSB “cobra” proporcionalmente ao número esperado de tentativas nos níveis onde ela é usada.

### 4) Custo esperado de perda do item (quebra)

Seja $C_{\text{item}}$ o preço do item (ou o custo de reposição).

A probabilidade de quebrar começando em S4 é $B_{S4,\,B}$. Logo:

$$C_{\text{quebra}} = B_{S4,\,B}\,C_{\text{item}}$$

Importante: se no seu cenário do +7 em diante não existe quebra (minério perfeito), então a quebra só “pode acontecer” antes — mas ela já está incorporada no valor de $B_{S4,\,B}$.

### 5) Custo total esperado por “ciclo” de refino

Somando tudo, o custo esperado por execução do processo (começando em S4 e indo até absorção) é:

$$C_{\text{total}} = C_{\text{min}} + C_{\text{BSB}} + C_{\text{quebra}}$$

Esse número é útil, mas normalmente o jogador quer saber:

> “Quanto eu pago **por um item +12 pronto**, em média?”

### 6) Custo por sucesso (o que comparamos entre estratégias)

Chame a probabilidade de sucesso de:

$$p_{\text{sucesso}} = B_{S4,\,S12}$$

Se você repetir o processo “do zero” sempre que falhar, o número esperado de tentativas completas até obter um sucesso é $1/p_{\text{sucesso}}$ (interpretação de distribuição geométrica).

Assim, uma métrica muito prática é o **custo esperado por sucesso**:

$$C_{\text{por sucesso}} = \frac{C_{\text{total}}}{p_{\text{sucesso}}}$$

É esse valor que permite responder perguntas do tipo “vale mais usar BSB no +7 ou no +8?” com uma comparação direta.



## Como escolher cenários de BSB

Usar BSB (Bênção do Ferreiro) é, matematicamente, **mexer no destino da falha** em estados onde existe “volta”. Em vez de a falha te jogar para $S_{k-1}$, ela te mantém em $S_k$.

Isso sempre tem dois efeitos simultâneos:

1. **Diminui voltas** (e portanto tende a diminuir o número esperado de visitas a estados mais baixos)
2. **Aumenta o custo por tentativa** naquele nível (porque você consome BSB em todas as visitas)

O melhor cenário é o que minimiza o **custo por sucesso** $C_{\text{por sucesso}}$, não necessariamente o que “parece mais seguro”.

### Intuição prática (o que tende a acontecer)

- **BSB em níveis altos costuma ser mais impactante**: quando você volta do +11 para o +10, por exemplo, você está “repetindo” várias etapas caras para tentar subir de novo. Evitar essa volta reduz bastante as visitas esperadas em uma faixa inteira.
- **Mas BSB em níveis altos também costuma ser mais cara por tentativa** (quantidade de BSB cresce com o nível). Então pode não compensar se o preço da BSB estiver alto.
- **BSB em níveis baixos pode ter retorno menor**: evitar uma volta cedo demais pode economizar poucas tentativas baratas, dependendo do cenário.

### Um jeito objetivo de decidir

Pense em “onde está o gargalo”:

- Se um nível tem **muita volta** (por exemplo, 80% de volta), ele tende a gerar muitas visitas extras e “ciclos” no topo.
- Se além disso as tentativas daquele trecho são caras (minério perfeito + BSB alta), é ali que o custo explode.

No modelo, isso aparece como:

- $v_{S_k}$ grande (muitas visitas no nível)
- e/ou visitas altas nos níveis abaixo por causa das voltas

Colocar BSB em $S_k$ normalmente reduz visitas em cadeia, mas adiciona o termo $v_{S_k}\,u_{S_k}\,c_{\text{BSB}}$.

### Regra de bolso (quando “usar em todos” não é ótimo)

Usar BSB em todos os passos maximiza “não voltar”, mas **não garante o menor custo**:

- Se o item é barato (perder não dói muito) e BSB é cara, pode ser melhor aceitar voltas.
- Se o item é caro (perder dói muito) e/ou os níveis finais geram muitas voltas, BSB nos níveis finais tende a ganhar.

Por isso, a comparação correta é sempre olhar o resultado final do cenário:

- **custo por sucesso** (principal)
- junto com **taxa de sucesso** e **consumo esperado de BSB** (para entender o “porquê”)

> Em resumo: BSB é um investimento para reduzir repetição. O ponto ótimo depende do preço da BSB, do preço do item e de onde as voltas concentram as visitas.

---

## Exemplo caneta e papel (até +8)

Dá para resolver um caso pequeno “na mão” e ver a matemática funcionando.

### Problema

Começando no **+6**, qual a probabilidade de chegar no **+8** antes de **quebrar**?

Vamos usar um recorte mínimo, com apenas 2 estados transientes e 2 absorventes:

- **S6**: item no +6
- **S7**: item no +7
- **S8**: sucesso (absorvente)
- **B**: quebra (absorvente)

Transições (mesmas do modelo do artigo, durante evento):

- **S6 → S7** com $0{,}80$ e **S6 → B** com $0{,}20$
- **S7 → S8** com $0{,}60$ e **S7 → S6** com $0{,}40$

### Solução: via Matrizes (Cadeia de Markov)

Dá para resolver um caso pequeno “na mão” e ver a matemática funcionando. Vamos usar um recorte mínimo, com apenas 2 estados transientes e 2 absorventes:

- **S6**: item no +6
- **S7**: item no +7
- **S8**: sucesso (absorvente)
- **B**: quebra (absorvente)

Transições (mesmas do modelo do artigo, durante evento):

- **S6 → S7** com $0{,}80$ e **S6 → B** com $0{,}20$
- **S7 → S8** com $0{,}60$ e **S7 → S6** com $0{,}40$

#### Passo 1: Definir as matrizes $Q$ e $R$

Neste recorte $T=[S6, S7]$, as transições são:
- De **S6**: 80% para S7, 20% para B (quebra).
- De **S7**: 60% para S8 (sucesso), 40% para S6 (volta).

As matrizes ficam:
$$Q = \begin{bmatrix} 0 & 0{,}80 \\ 0{,}40 & 0 \end{bmatrix}, \quad R = \begin{bmatrix} 0 & 0{,}20 \\ 0{,}60 & 0 \end{bmatrix}$$
*(Nota: Em $R$, a primeira coluna é o sucesso S8 e a segunda é a quebra B)*.

#### Passo 2: Calcular a Matriz Fundamental $N$

Primeiro, fazemos $(I - Q)$:
$$I - Q = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix} - \begin{bmatrix} 0 & 0{,}80 \\ 0{,}40 & 0 \end{bmatrix} = \begin{bmatrix} 1 & -0{,}80 \\ -0{,}40 & 1 \end{bmatrix}$$

Agora, calculamos a inversa $(I - Q)^{-1}$. Para uma matriz $2 \times 2$, a inversa de $\begin{bmatrix} a & b \\ c & d \end{bmatrix}$ é $\frac{1}{ad-bc} \begin{bmatrix} d & -b \\ -c & a \end{bmatrix}$.
O determinante é $1(1) - (-0{,}80)(-0{,}40) = 1 - 0{,}32 = 0{,}68$.

$$N = \frac{1}{0{,}68} \begin{bmatrix} 1 & 0{,}80 \\ 0{,}40 & 1 \end{bmatrix} \approx \begin{bmatrix} 1{,}4706 & 1{,}1765 \\ 0{,}5882 & 1{,}4706 \end{bmatrix}$$

**Interpretação**: Se começamos em **S6** (primeira linha), esperamos tentar o +6 cerca de **1,47 vezes** e o +7 cerca de **1,18 vezes** antes do processo acabar.

#### Passo 3: Calcular as Probabilidades de Absorção $B = N \times R$

$$B = \begin{bmatrix} 1{,}4706 & 1{,}1765 \\ 0{,}5882 & 1{,}4706 \end{bmatrix} \times \begin{bmatrix} 0 & 0{,}20 \\ 0{,}60 & 0 \end{bmatrix}$$

Fazendo a multiplicação de matrizes (linha $\times$ coluna):
- $B_{S6, S8} = (1{,}4706 \times 0) + (1{,}1765 \times 0{,}60) = 0{,}70588$ (Sucesso)
- $B_{S6, B} = (1{,}4706 \times 0{,}20) + (1{,}1765 \times 0) = 0{,}29412$ (Quebra)

Interpretação:
- Começando do **+6**, chance de chegar no **+8**: $\approx 70{,}588\%$
- Chance de **quebrar** começando do +6: $\approx 29{,}412\%$

O detalhe importante: mesmo que **S7 → S8** tenha 60% de sucesso, a chance final $B_{S7, S8}$ (segunda linha de $B$) seria maior que 60% porque você pode falhar, voltar e tentar de novo.

#### Passo 4: Converter em Custo

Defina os custos:

- $c_6$: custo por tentativa quando estamos em **S6** (ex.: minério enriquecido)
- $c_7$: custo por tentativa quando estamos em **S7** (ex.: minério perfeito)
- $C_{\text{item}}$: custo do item (perda/recompra) caso quebre

Se começamos em **S6**, as visitas esperadas aos estados transientes são a primeira linha de $N$:

$$v_{S6}=N_{S6,S6} \approx 1{,}4706$$
$$v_{S7}=N_{S6,S7} \approx 1{,}1765$$

Interpretação: em média, fazemos ~1,47 tentativas no +6 e ~1,18 tentativas no +7 antes de terminar (sucesso no +8 ou quebra).

O custo total esperado até absorção é:

$$C_{\text{total}} = (v_{S6} \cdot c_6 + v_{S7} \cdot c_7) + (B_{S6, B} \cdot C_{\text{item}})$$

E o custo por sucesso (custo esperado para obter um +8 pronto, repetindo do +6 quando falhar) é:

$$C_{\text{por sucesso}} = \frac{C_{\text{total}}}{B_{S6, S8}}$$

> Moral: mesmo num exemplo pequeno, o método matricial organiza todas as possibilidades de idas e vindas de forma sistemática.

---

## Conclusão (TL;DR)

Dá para tomar decisões boas sobre refino sem “simular na cabeça” e sem ficar somando infinitos caminhos. A ideia é transformar o processo em um conjunto pequeno de números que você consegue comparar.

### O que você precisa informar

1. **Probabilidades de transição** em cada passo (sucesso / volta / quebra), de acordo com o seu servidor/evento.
2. **Custos**:
	- $C_{\text{item}}$: custo de reposição do item (se quebrar)
	- $c_j$: custo do minério por tentativa no nível $j$ (pode ser o mesmo em vários níveis)
	- (se usar BSB) $c_{\text{BSB}}$: custo por unidade de BSB
	- (se usar BSB) $u_j$: unidades de BSB consumidas por tentativa no nível $j$
3. **Estratégia de BSB**: em quais níveis você usa BSB (isso muda a transição de “falha volta” para “falha fica”).

### O que você ganha no final

- **Chance de sucesso** (chegar no refino alvo)
- **Chance de quebra**
- **Custo esperado por tentativa** (uma execução completa até terminar)
- **Custo esperado por sucesso** (o melhor número para comparar estratégias)

### Receita simples (em palavras de Ragnarok)

Se você não quiser mergulhar na notação, pense assim: refinar é uma sequência de **tentativas** com três resultados possíveis dependendo do nível: **sobe**, **volta** ou **quebra** (até onde houver quebra). A conta se resume a 2 coisas:

1) **Chances finais** (chegar no alvo vs quebrar)
2) **Quantas tentativas em média** você faz em cada nível

Com isso, o custo esperado vira uma soma bem direta.

#### Passo A — Monte a “matriz de chances de refino”

Para cada nível (por exemplo, +7), anote as chances do jogo:

- chance de **subir** (ex.: +7→+8)
- chance de **voltar** (ex.: +7→+6) ou de **quebrar** (se houver)

Se usar BSB em um nível onde existe “volta”, a falha vira “**fica no mesmo nível**” em vez de “volta”.

#### Passo B — Descubra os 3 números que importam

Você quer obter:

- $p_{\text{sucesso}}$: chance de chegar no refino alvo
- $p_{\text{quebra}}$: chance de quebrar antes de chegar no alvo (quando existir)
- $v_j$: **tentativas médias** no nível $j$ (por exemplo, $v_{+7}$ = quantas vezes em média você tenta o +7)

Esses números são extraídos diretamente das matrizes $N$ e $B$. Para visualizar, veja como seria a **Matriz Fundamental $N$** para um refino do +7 ao +10 (usando as chances reais da tabela):

$$
N = \begin{matrix} 
& \text{S7} & \text{S8} & \text{S9} \\
\text{S7} & 1.80 & 1.60 & 0.80 \\
\text{S8} & 1.33 & 2.66 & 1.33 \\
\text{S9} & 0.86 & 1.73 & 1.86
\end{matrix}
$$

**Como ler essa matriz?**
Se você começa no **+7** (primeira linha), os valores indicam que você passará, em média:
- **1,80 vezes** pelo +7
- **1,60 vezes** pelo +8
- **0,80 vezes** pelo +9

Esses são os seus $v_j$. Note que os valores não são inteiros porque são **médias esperadas**.

Para usar a conclusão, você só precisa desses valores finais — não precisa decorar a álgebra.

#### Passo C — Converta tentativas em custo

Defina:

- $c_j$: custo por tentativa no nível $j$ (minério usado naquele nível)
- $C_{\text{item}}$: custo do item (se quebrar)
- (se usar BSB) $c_{\text{BSB}}$: custo por unidade
- (se usar BSB) $u_j$: unidades de BSB consumidas por tentativa no nível $j$

Então:

$$C_{\text{min}} = \sum_j v_j\,c_j$$

$$C_{\text{BSB}} = \sum_j v_j\,\mathbb{1}_{\text{usa BSB em }j}\,u_j\,c_{\text{BSB}}$$

$$C_{\text{quebra}} = p_{\text{quebra}}\,C_{\text{item}}$$

$$C_{\text{total}} = C_{\text{min}} + C_{\text{BSB}} + C_{\text{quebra}}$$

E o número mais fácil de usar para decidir:

$$C_{\text{por sucesso}} = \frac{C_{\text{total}}}{p_{\text{sucesso}}}$$

### Exemplo rápido: Refino do +7 ao +10

Vamos aplicar o método completo para o trecho do **+7 ao +10** (sem BSB).

#### 1) Matrizes de Transição ($Q$ e $R$)
Baseado nas chances da tabela (Sucesso: 60%, 50%, 35%):

$$
Q = \begin{bmatrix} 0 & 0.60 & 0 \\ 0.50 & 0 & 0.50 \\ 0 & 0.65 & 0 \end{bmatrix}, \quad
R = \begin{bmatrix} 0.40 & 0 \\ 0 & 0 \\ 0 & 0.35 \end{bmatrix}
$$
*(Em $R$, a primeira coluna é "Voltar para +6" e a segunda é "Sucesso +10")*

#### 2) Matriz Fundamental ($N$) e Absorção ($B$)
Calculando $N = (I-Q)^{-1}$ e $B = N \times R$:

$$
N = \begin{bmatrix} 1.80 & 1.60 & 0.80 \\ 1.33 & 2.66 & 1.33 \\ 0.86 & 1.73 & 1.86 \end{bmatrix}, \quad
B = \begin{bmatrix} 0.72 & 0.28 \\ 0.53 & 0.47 \\ 0.34 & 0.66 \end{bmatrix}
$$

#### 3) Interpretando os resultados (Início no +7)
Olhando para a **primeira linha** das matrizes:
- **Visitas ($v_j$)**: Faremos em média **1,80** tentativas no +7, **1,60** no +8 e **0,80** no +9.
- **Chances ($B$)**: Temos **28%** de chance de chegar no +10 e **72%** de chance de voltar para o +6.

#### 4) Cálculo de Custo
Suponha: $c_{+7}=1M$, $c_{+8}=2M$, $c_{+9}=4M$ (custo dos minérios por tentativa em cada nível).

Quando você volta para o +6, precisa refinar novamente do +6 para o +7, o que significa:
- Custo do minério para a tentativa +6→+7
- **Chance de quebrar** (20% no +6, perdendo o item inteiro)

Para simplificar este exemplo, vamos considerar o custo esperado de "voltar e re-refinar" como $C_{volta}=5M$ (que incluiria o custo do minério enriquecido mais o risco de quebra ponderado pelo valor do item).

$$C_{\text{total}} = (1.80 \cdot 1M + 1.60 \cdot 2M + 0.80 \cdot 4M) + (0.72 \cdot 5M) = 8.2M + 3.6M = 11.8M$$

$$C_{\text{por sucesso}} = \frac{11.8M}{0.28} \approx 42.14M$$

Leitura: Para cada item +10 que você conseguir, gastará em média 42,14M de zenny.

### Como usar isso para decidir (bem simples)

- Calcule $C_{\text{por sucesso}}$ para cada cenário (onde usar BSB, quais minérios, etc.).
- O melhor cenário é o que dá **menor $C_{\text{por sucesso}}$**, porque ele já incorpora: voltas, repetições, chance de quebra e custo de materiais.

Se você só quiser “a intuição”: BSB compra menos repetição; ela compensa quando a redução de voltas (visitas esperadas) economiza mais do que o preço pago nela.

