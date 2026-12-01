# Cálculos — as fórmulas por trás da simulação

O script `scripts/montar_sistema.py` e a própria página do Sistema da 6x1 fazem tudo isso com as mesmas
fórmulas (o número do chat e o da página são sempre iguais). Este arquivo serve para você explicar a conta ao
dono, conferir um número à mão ou simular um caso fora do padrão.

## 1. Valor-hora e divisor

| Jornada semanal | Divisor mensal | Valor-hora com salário de R$ 2.200 |
| --- | --- | --- |
| 44h | 220 | R$ 10,00 |
| 42h | 210 | R$ 10,48 |
| 40h | 200 | R$ 11,00 (+10%) |

O salário não muda; o que muda é quanto cada hora vale. Esse valor-hora é a base de toda hora extra,
adicional noturno, insalubridade sobre hora etc. (CLT art. 64; TST, Tema 2 — divisor conforme a jornada).

## 2. Horas que "somem"

Quando a equipe tem grupos com salário, escala ou jornada diferentes (vendedoras comissionadas, estoquista,
recepção 12x36, gerente sem ponto), use `equipe.grupos` no JSON — o script calcula grupo a grupo e soma.
Quem está fora do controle de jornada (gerente art. 62, hipersuficiente) **não entra** nos grupos de horas
(não gera gap), mas entra em `fora_da_regra` para o artefato registrar que tem direito às 2 folgas.

- `gap_semana = pessoas_em_jornada_integral × (horas_atuais − horas_novas)`
- Exemplo: 12 pessoas em 44h → 42h: 24h/semana somem; → 40h: 48h/semana.
- Em pessoas equivalentes: `gap_semana ÷ horas_novas` (48 ÷ 40 = 1,2 pessoa).
- Regra de bolso: a hora some 9% (4/44); para repor **com gente em jornada integral**, precisa de 10% mais cabeças (44/40 − 1).

Quem já está em 40h ou menos: gap = 0 (não reduz mais). Quem está em 12x36 (média 42h): gap só na fase 40h.

## 3. Custo da folha com encargos

`custo = salário × fator_encargos`

| Regime | Fator padrão | O que entra |
| --- | --- | --- |
| Simples Nacional / MEI | **1,35** | FGTS 8%, férias + 1/3, 13º, FGTS sobre provisões; sem INSS patronal (anexos I a III e V; anexo IV tem CPP — usar 1,55) |
| Lucro Presumido / Real | **1,75** | Acima + INSS patronal 20% + RAT (1–3%) + terceiros (~5,8%) sobre salário e provisões |

Sem vale-transporte, refeição e plano de saúde — some por fora se o dono informar. Se o contador tiver o
fator real, use o dele (`financeiro.fator_encargos` no JSON).

## 4. Cenários de cobertura do gap

Para cada fase (42h e 40h):

| Cenário | Fórmula | Leitura |
| --- | --- | --- |
| **Absorver** | custo = folha atual (recalculadas apenas as extras já existentes com o novo divisor e o DSR de comissionistas) | Piso: reorganizar sem repor hora nenhuma. Nem sempre é possível. |
| **Hora extra** | `gap_mês × valor_hora_novo × 1,5 × (1 + reflexo_DSR) × fator` | Teto: repor tudo com extra. `gap_mês = gap_semana × 4,345`. |
| **Contratar (integral)** | `arredonda_para_cima(gap_semana ÷ horas_novas) × salário × fator` | Cabeça inteira; sobra hora ociosa. |
| **Parcial / intermitente** | `(gap_semana ÷ horas_novas) × salário × fator` | Paga só a fração; na prática custo ≈ proporcional. |
| **Caminho recomendado (escada)** | `custo_ferramenta + custo_contratar` sobre a base (ver seção 4a) | O que a consultora recomenda: a Escada da 6x1 com os 4 degraus na proporção certa para o negócio. |

### 4a. A Escada da 6x1 (caminho recomendado)

O buraco de horas da fase (`gap_semana`) é dividido nos 4 degraus, em proporção (`estrategia.escada.<degrau>.pct`,
lidos como parte de 100):

| Degrau | Horas cobertas | Custo/mês |
| --- | --- | --- |
| 1. Cortar a hora morta | `share × gap_semana` | zero |
| 2. Redesenhar a escala | `share × gap_semana` | zero |
| 3. Ferramenta | `share × gap_semana` | hora extra: `share × custo_hora_extra_do_gap` · parcial ou intermitente: `share × custo_parcial_do_gap` · IA: `custo_mensal` informado |
| 4. Contratar | `share × gap_semana` | `arredonda_para_cima(share × pessoas_equivalentes) × salário_médio_de_quem_perde_hora × fator` |

`custo_caminho = base + custo_degrau_3 + custo_degrau_4`, em que `base` é o cenário Absorver (folha com encargos
+ comissão com o novo DSR + horas extras que já existem, recalculadas no novo divisor). A escada pode ter
proporções diferentes em dez/26 e dez/27 (`escada."42"` e `escada."40"`). O salário de quem é contratado é a
média dos grupos ponderada pelas horas que cada um perde.

Regra para escrever a escada: horas do degrau 1 e 2 só com ação concreta e medida (ex.: "segunda a quinta das
10h às 12h a loja vende 5%: abrir com 1 vendedor em vez de 2 = 24h/semana"). O degrau 3 tem que bater com a
escala desenhada (o turno do intermitente ou do parcial aparece na grade). Degrau 4 só com o que sobrou.

Reflexo do DSR sobre horas extras: `dias_pagos_de_descanso ÷ dias_trabalhados` no mês padrão de 30 dias.
Hoje (6x1): 4/26 = 15,4%. Com a EC 141 e a Portaria MTE 2.041/2026 (as 2 folgas juntas valem 1 dia):
4/22 = 18,2%. Cenário de risco, se a portaria cair: 8/22 = 36,4% (`financeiro.regra_dsr: "dobrado"`).

## 5. Comissionistas (DSR)

`DSR = comissão_do_mês ÷ dias_trabalhados × dias_de_descanso`

| Situação | Dias trabalhados | Dias de descanso | DSR sobre R$ 3.000 |
| --- | --- | --- | --- |
| Hoje (só o domingo é repouso remunerado por lei) | 26 | 4 | R$ 461,54 |
| Com a EC 141 e a Portaria 2.041 (as 2 folgas valem juntas 1 dia) | 22 | 4 pagos | R$ 545,45 (+18%) |
| Risco, se a portaria cair (cada folga valendo 1 dia) | 22 | 8 | R$ 1.090,91 (+136%) |

Hoje isso vale até para quem faz 5x2 com sábado compensado: o sábado não é repouso remunerado, é dia
compensado — por isso o script usa 26/4 como ponto de partida para todo mundo. Se a empresa já paga DSR
por 8 dias (raro), informe `escala_atual: "5x2-dsr8"`. Com feriados o número muda mês a mês; para planejar,
26/4 e 22/4 bastam. **[INTERPRETAÇÃO]** A Portaria 2.041 é contestada: o script imprime sempre quanto
o caminho recomendado sobe se a folga paga dobrar (22/8), e esse número vai nos riscos.

Comissão é salário: o script aplica o fator de encargos sobre comissão e DSR (FGTS, INSS patronal quando
houver, provisões).

## 6. Margem e repasse

- `lucro_hoje = faturamento × margem_líquida`
- `lucro_cenário = lucro_hoje − Δcusto_folha`
- `margem_cenário = lucro_cenário ÷ faturamento`
- `repasse_de_preço_para_manter_o_lucro ≈ Δcusto_folha ÷ faturamento` (ignora imposto sobre o repasse; para Simples some ~1 ponto)

Mostre sempre os três números juntos: **quanto custa a mais por mês, quanto a margem cai, quanto o
preço precisaria subir**. É assim que o dono decide.

## 7. Custo de uma contratação (para o dono comparar)

Além de `salário × fator`, lembre: uniforme/EPI, treinamento (2–4 semanas de produtividade menor),
exame admissional, benefícios. Parcial de 20h custa ~metade de um integral e cobre exatamente o sábado + 2
picos; intermitente custa só as horas chamadas (+ ~30% de proporcionais de férias, 13º e DSR).

## 8. Checagem rápida de 42h em 5 dias

| Distribuição | Soma | Válida? |
| --- | --- | --- |
| 5 × 8h24 | 42h | **Sim**, sem convenção, até 15/12/2027 (liminar do STF de 12/11/2026). É a escala padrão da fase de 42h |
| 4 × 8h24 + 1 × 8h | 41h36 | Sim, mesma regra |
| 4 × 8h30 + 1 × 8h | 42h | Sim, compensação semanal com **acordo individual escrito** (vale com ou sem a liminar) |
| 4 × 9h + 1 × 6h ou 3 × 10h + 2 × 6h | 42h | Sim, com acordo individual escrito. 10h é o teto diário; intervalo de 1h acima de 6h |
| 5 × 8h30 | 42h30 | **Não**: passa de 42h e de 8h24 sem dia menor; o excesso é extra |
| 6 dias × 7h | 42h | **Não** — só 1 folga |
