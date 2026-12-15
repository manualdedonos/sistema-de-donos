# Estrutura do JSON do Sistema da Reforma

O sistema é montado por `scripts/montar_sistema.py dados.json`. O script valida, mostra a conta e gera a página.
Exemplos completos e testados (fictícios, da planilha oficial da aula do Manual de IA Nº 35): `assets/exemplos/ia-de-donos.json` (serviço B2B, Lucro Presumido, ISS) e `assets/exemplos/ressalva.json` (varejo de moda B2C, Lucro Presumido, ICMS). Copie o mais parecido e troque os dados.

## Campos

```
negocio      nome*, segmento (texto livre), atividade (servico | comercio | industria), cidade_uf, regime_tributario* (simples | presumido | real)
regras       (opcional) data_referencia, aliquota_referencia_cbs (10,5), aliquota_cbs (10,4), aliquota_ibs (0,1), inicio_cbs (2027-01-01),
             prazo_simples (2026-12-20), pis_cofins_presumido (3,65), pis_cofins_real (9,25), irpj_csll_real_pct (34).
             Vazio = padrão conferido em 14/12/2026. Só preencha se a pesquisa mostrar que algo mudou, e cite a fonte.
financeiro   faturamento_mensal*, margem_liquida_pct*,
             icms_iss_pct (ICMS efetivo ou ISS sobre a venda, em % do faturamento; Presumido e Real),
             irpj_csll_pct (Presumido: % do faturamento · Real: % do lucro, padrão 34 · Simples: ignore),
             pis_cofins_das_pct (* no Simples: parte do DAS que é PIS e Cofins, em % do faturamento),
             prazo_recolhimento_dias (padrão 45: dias entre vender e pagar a CBS em 2027)
vendas       pct_pf* (0 a 100), clientes_pj { real, presumido, simples } (% da venda pra empresa, somando 100),
             contratos_preco_fechado_pct (% do faturamento em preço fechado que passa de 2027 sem cláusula),
             pct_recebido_split (% do que entra de empresa por Pix, boleto, TED; padrão 80),
             credito_cliente_real_hoje_pct (crédito de PIS e Cofins que o cliente no Real toma hoje, % do preço;
             padrão 9,25; use 0 quando o que você vende não é insumo pra ele, como consultoria e treinamento)
compras      creditaveis_2027_pct* (% do faturamento em compras que geram crédito de CBS), creditaveis_hoje_pct (só Lucro Real: o que
             hoje gera crédito de PIS e Cofins), de_fornecedor_simples_pct (% dessas compras vindas de fornecedor do Simples no DAS),
             credito_fornecedor_simples_pct (crédito que esse fornecedor passa, em % da compra; estimativa),
             icms_iss_nas_compras_pct (ICMS ou ISS dentro do preço das compras, em % da compra; sai da base da CBS do fornecedor)
tributos     segmento* (chave de references/segmentos.md: define a redução e o tipo de cálculo),
             reducao_pct (0 | 30 | 40 | 50 | 60 | 70 | 100; vazio = a do segmento),
             calculo (opcional: normal | aproximado | contador; vazio = o do segmento),
             credito_cliente (opcional, true/false; vazio = o do segmento), simples_opcao (das | regular)
             O script grava tributos.segmento_info (nome, base legal, aviso) no HTML; não escreva esse campo.
cenarios     { conservador, base, favoravel }: { mult_credito (padrão 0,7 · 1 · 1,2), nota }
estimados[]  caminhos dos números estimados (ex.: "financeiro.margem_liquida_pct", "vendas.clientes_pj.real")
linha_do_tempo[]  (opcional) { quando, data (AAAA-MM-DD), titulo, texto, chave (true = destaque), so_simples }. Vazio = padrão do template.
estrategia   resumo_em_uma_frase*, preco_2027
textos
  recomendacao_base      texto do aviso "recomendação base, validar com o contador, perfil de risco" (vazio = texto padrão da página)
  diagnostico[]          2 a 4 parágrafos; <b> permitido
  cs                     { carga, credito, contrato, caixa }: o que fazer em cada C (1 a 2 frases)
  riscos[]               { nivel (critico | alto | moderado | oportunidade), titulo, texto }
  plano*                 { agora[], proximos_90_dias[], antes_de_cada_fase[] }  itens: texto ou { acao, quem, quando }
  monitorar[]
  perguntas_contador[]   6 a 8 perguntas, com os números do sistema
  clausula_reequilibrio* rascunho; parágrafos separados por linha em branco; <b> permitido
  pontos_a_confirmar[]   inclui todos os [VERIFICAR]
  premissas[]            diga quando o exemplo é fictício e o que foi estimado
  fontes[]               { titulo, url, data }
```
`*` = obrigatório.

## As fórmulas (as mesmas no script e na página)

```
tc  = (aliquota_cbs + aliquota_ibs)                           → 10,5% em 2027: alíquota cheia, a das compras
t   = tc × (1 − reducao)                                      → alíquota das suas vendas (0 se o segmento é isento)
s   = icms_iss_pct (0 no Simples);  ir = irpj_csll_pct (Presumido: % da receita; Real: % do lucro)
F   = faturamento por mês = o que o cliente paga no total;  m0 = margem;  L0 = F × m0
Imposto hoje (I0):  Presumido 3,65% × F · Real 9,25% × F × (1 − creditaveis_hoje) · Simples pis_cofins_das × F
Custos que não mudam com o preço (Kf), tirados da DRE de hoje:
  Presumido: Kf = F × (1 − s − ir) − I0 − L0
  Real:      Kf = F × (1 − s) − I0 − L0 / (1 − ir)
  Simples:   Kf = F − I0 − L0
Débito de CBS + IBS por R$ de preço:  k = t × (1 − s) / (1 + t)  (CBS por fora; ICMS e ISS fora da base, LC 214, art. 12, § 2º, V)
Compras com crédito: C27 = creditaveis_2027 × mult_credito(cenário) × F
Crédito (b) = C27 × (1 − fs) × tc × (1 − icms_iss_nas_compras) / (1 + tc) + C27 × fs × credito_fornecedor_simples   (0 se isento)
Imposto 2027 (I1) = k × F − b ;  Simples no DAS: I1 = I0, k = das, b = 0
Diferença de imposto = I1 − I0
Lucro com o preço P (o mesmo volume):  L(P) = A × P + B − Kx
  Presumido: A = 1 − s − ir − k,  B = b,  Kx = Kf
  Real:      A = (1 − ir) × (1 − s − k),  B = (1 − ir) × b,  Kx = (1 − ir) × Kf
  Simples regular: A = 1 − k,  B = b,  Kx = Kf      Simples no DAS: A = 1 − das,  B = 0,  Kx = Kf
Lucro 2027 no mesmo preço = L(F) ;  margem 2027 = L(F) / F
Preço pra manter a margem: P = (Kx − B) / (A − m0)   → reajuste = P/F − 1
Preço pra manter o lucro:  P = (L0 + Kx − B) / A
Crédito do cliente sobre o preço: hoje Real = credito_cliente_real_hoje (padrão 9,25%), Presumido 0, Simples 0;
  em 2027 Real e Presumido = k (ou das, se você fica no DAS; 0 se o segmento não dá crédito ao cliente), Simples 0
Custo líquido do cliente = (1 + reajuste) × (1 − crédito 2027) / (1 − crédito hoje) − 1, ponderado pela carteira
Débito no B2B = k × F × %PJ ;  capital no split = débito B2B × pct_recebido_split × prazo_dias / 30
Margem em risco nos contratos = max(0, diferença) × contratos_preco_fechado
Em disputa (mostrado à parte, fora da conta): alívio de ICMS/ISS = s × k × F ;  alívio de IRPJ/CSLL do Presumido = ir × k × F
```

Premissas embutidas (aparecem na aba Seus dados): mesmo volume de venda; fornecedores mantendo o preço final; ICMS, ISS e o IRPJ e a CSLL do Presumido na mesma % do que o cliente paga (hipótese conservadora: a CBS entra na base deles); no Real, IR e CSLL caem junto com o lucro; compras na alíquota cheia (redução de quem vende não estorna crédito); o capital do split é o que deixa de ficar no caixa, não imposto a mais. O que muda de 2029 em diante (IBS no lugar de ICMS e ISS) não é calculado: a alíquota do IBS ainda não foi fixada.

**Quando o segmento é `contador`** (incorporação, produtor rural, serviços financeiros, planos de saúde, combustíveis, cooperativa, SAF, MEI), a página mostra o aviso no lugar dos números das abas 1 a 3 e o script não imprime a tabela. Não escreva número de impacto nos textos: monte plano, perguntas e cláusula.

## O que o script confere sozinho

ERRO (impede a geração): nome, regime, faturamento, margem, pct_pf, compras creditáveis de 2027, segmento (vazio ou fora do mapa) ou resumo faltando; Simples sem `pis_cofins_das_pct`; plano sem os 3 blocos; cláusula vazia; nível de risco inválido; `simples_opcao` fora de das/regular; `calculo` inválido; travessão (—) em qualquer texto.

ERRO de FORMATO (o painel tem o mesmo desenho pra todo dono, então toda seção aparece e cabe no cartão):

| Campo | Itens | Máx. caracteres por item |
| --- | --- | --- |
| `textos.diagnostico` | 3 a 4 | 460 |
| `textos.riscos` (nivel, titulo, texto; pelo menos 1 crítico ou alto e 1 oportunidade) | 4 a 6 | 220 |
| `textos.monitorar` | 3 a 5 | 120 |
| `textos.perguntas_contador` | 6 a 8 | 180 |
| `textos.pontos_a_confirmar` | 3 a 6 | 230 |
| `textos.premissas` | 3 a 6 | 230 |
| `textos.fontes` (titulo, url, data) | 4 a 10 | 260 |
| `textos.plano.agora`, `proximos_90_dias`, `antes_de_cada_fase` (acao, quem, quando) | 3 a 5 cada | 200 |

| Texto | Caracteres |
| --- | --- |
| `negocio.nome` | 2 a 40 |
| `negocio.segmento` | 5 a 90 |
| `estrategia.resumo_em_uma_frase` | 80 a 360 |
| `estrategia.preco_2027` | 120 a 450 |
| `textos.recomendacao_base` | 120 a 500 |
| `textos.cs.carga`, `credito`, `contrato`, `caixa` | 40 a 210 cada |
| `cenarios.<cenário>.nota` | 20 a 160 cada |
| `textos.clausula_reequilibrio` | 500 a 1400 |

Campo de topo fora da lista (`negocio`, `financeiro`, `vendas`, `compras`, `tributos`, `cenarios`, `estimados`, `estrategia`, `textos`, `regras`, `linha_do_tempo`) também é ERRO: não se inventa bloco novo. O script ordena os riscos do mais grave pra oportunidade sozinho.

AVISO (não impede): regime específico aproximado ou não calculável (com o que dizer ao dono); redução fora da lista ou diferente da do segmento; ICMS/ISS vazio no Presumido e no Real; IRPJ/CSLL vazio no Presumido; IRPJ/CSLL abaixo de 15 no Real (o campo é % do lucro); `recomendacao_base` vazia; carteira que não soma 100; margem fora do comum; menos de 5 perguntas pro contador; C sem "o que fazer"; texto vazio; palavra sem acento; "para o/a" em vez de "pro/pra" (a cláusula e as fontes ficam de fora dessa checagem).

## Faixas pra estimar (quando o dono não sabe)

São pontos de partida do Manual de Donos pra não travar a conversa, **não estatística oficial**. Use, diga ao dono e marque em `estimados`.

| Segmento | Compras que geram crédito em 2027 (% do faturamento) | Margem líquida comum | ICMS ou ISS (% do faturamento) | IRPJ e CSLL no Presumido |
|---|---|---|---|---|
| Serviço intelectual (consultoria, agência, tecnologia, escritório) | 8% a 20% | 15% a 40% | ISS 2% a 5% | 7,7% a 11% da receita (presunção de 32%) |
| Serviço com operação (clínica, escola, academia, oficina) | 20% a 35% | 8% a 20% | ISS 2% a 5% | 2,3% a 11% (serviço hospitalar tem presunção de 8% e 12%) |
| Varejo (loja, e-commerce) | 40% a 65% (mercadoria + aluguel + energia + marketing) | 3% a 12% | ICMS efetivo 5% a 12% | 2,3% a 3,1% (presunção de 8% e 12%) |
| Alimentação (restaurante, bar, padaria) | 35% a 55% | 5% a 15% | ICMS 3% a 8% (regimes estaduais) | 2,3% a 3,1% |
| Indústria | 50% a 70% | 5% a 15% | ICMS efetivo 6% a 12% | 2,3% a 3,1% |
| Distribuição e atacado | 70% a 85% | 2% a 6% | ICMS efetivo 4% a 10% | 2,3% a 3,1% |

Outros padrões: prazo do imposto 45 dias; recebido por Pix, boleto e TED 80% no B2B; crédito do fornecedor do Simples 2% da compra (varia com o anexo e a faixa: sempre [VERIFICAR]); ICMS dentro das compras de mercadoria 10% a 18%, ISS dentro de serviço 2% a 5%; IR e CSLL no Real 34% do lucro; carteira B2B sem informação: pergunte em 1 linha antes de usar 1/3 pra cada regime. PIS e Cofins dentro do DAS dependem do anexo e da faixa: peça ao contador; se não tiver, estime e marque.

## Regras de escrita dos textos

- Português do Brasil com acento, sem travessão, números em algarismo, "pra/pro", valores em R$ por mês.
- Toda afirmação com número usa o número que o script calculou no cenário base (rode `--so-validar` antes de escrever).
- `resumo_em_uma_frase`: a diferença de imposto + o preço de 2027 (como recomendação base) + a ação mais urgente.
- O "o que fazer" de cada C é uma ação concreta, nunca "avaliar o impacto".
- `preco_2027` e `recomendacao_base` deixam claro que o reajuste é ponto de partida e que a decisão é com o contador, de acordo com o perfil de risco do dono.
- A cláusula é rascunho: o sistema já mostra o aviso de que não substitui advogado nem contador.
