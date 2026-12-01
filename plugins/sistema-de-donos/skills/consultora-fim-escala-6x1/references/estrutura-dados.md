# Estrutura do JSON do Sistema da 6x1

O sistema é montado por `scripts/montar_sistema.py dados.json`. O script valida, mostra a conta e gera a página.
Exemplos completos e testados: `assets/exemplos/ia-de-donos.json` (serviço, 5x2 com 44h, suporte em 6x1,
comissionistas, ferramenta = IA) e `assets/exemplos/ressalva.json` (varejo com 3 lojas em shopping, 6x1,
comissionistas, intermitente e parcial). Copie o mais parecido e troque os dados.

## Campos

```
negocio      nome*, segmento, cidade_uf, regime_tributario* (simples | presumido | real | mei), funcionamento
equipe
  grupos[]*  id, nome*, funcao, n*, salario_medio*, horas_semanais_atuais* (até 44), escala_atual* (6x1 | 5x2 | 5x2-dsr8 | 12x36 | parcial),
             comissionistas, comissao_media_mensal, horas_extras_mes (do grupo inteiro)
  fora_da_regra[]  quem, n, motivo, tem_2_folgas (true para cargo de confiança e hipersuficiente CLT)
financeiro   faturamento_mensal*, margem_liquida_pct*, fator_encargos (vazio = 1,35 Simples / 1,75 Presumido e Real),
             regra_dsr ("portaria", padrão: as 2 folgas valem juntas 1 dia; "dobrado": cenário de risco, cada folga 1 dia)
estrategia
  resumo_em_uma_frase*   a recomendação inteira, com o número que importa
  escala_recomendada     texto executável (quem folga quando, horário por dia) para dez/26 e dez/27
  escada                 { "42": {...}, "40": {...} } ou um bloco só para as 2 fases
    hora_morta  { pct, como }
    escala      { pct, como }
    ferramenta  { pct, tipo (parcial | intermitente | hora_extra | ia), custo_mensal (só para ia), como }
    contratar   { pct, como }
escala
  grades[]     { fase (42 | 40), titulo, observacoes, cobertura_minima [7 números, seg a dom, opcional],
                 linhas[] { grupo, pessoas, nota, intervalo_min (opcional), cobertura (false = não conta), dias [7: "09:00-18:00" ou "folga"] } }
textos
  diagnostico[]        2 a 4 parágrafos; <b> permitido
  o_que_nao_pode[]     3 a 5 itens
  riscos[]             { nivel (critico | alto | moderado | oportunidade), titulo, texto }
  plano                { agora[], ate_dez_2026[], ate_dez_2027[], monitorar[] }  itens: texto ou { acao, quem, quando }
  pontos_a_confirmar[]
  premissas[]
```
`*` = obrigatório.

## O que o script confere sozinho (ERRO impede a geração)

- Grupo sem nome, pessoas, salário, horas ou escala; horas acima de 44; comissionistas maior que o grupo.
- Cada linha da escala: 7 dias, formato `HH:MM-HH:MM`, total da semana dentro do teto da fase, pelo menos 2 folgas, nenhum dia acima de 10h. O intervalo é descontado sozinho (1h acima de 6h de turno, 15 min de 4h a 6h) ou pelo `intervalo_min` da linha.
- Nível de risco inválido, ferramenta inválida, travessão (—) em qualquer texto.

AVISOS (não impedem): escada que não soma 100, degrau com horas e sem "como", ferramenta IA sem custo, salário abaixo do mínimo, palavra comum sem acento, texto vazio.

## Regras de escrita dos textos

- Português do Brasil com acento, sem travessão, números em algarismo, valores em R$ por mês.
- Toda afirmação com número usa o número que o script calculou (rode `--so-validar` antes de escrever o resumo e o diagnóstico, e ajuste os textos ao resultado).
- `resumo_em_uma_frase`: ação + custo + efeito na margem. Ex.: "Abrir com 1 vendedor nas manhãs fracas, girar a escala em 5 turnos por loja e chamar intermitente só nos sábados de pico. Sem contratar, a folha sobe R$ 8,6 mil por mês e a margem cai de 10% para 9%."
- O "como" de cada degrau é uma ação concreta com a conta das horas, nunca "ajustar a escala".
- A escala desenhada tem que bater com a escada: o turno do parcial ou do intermitente aparece na grade.
