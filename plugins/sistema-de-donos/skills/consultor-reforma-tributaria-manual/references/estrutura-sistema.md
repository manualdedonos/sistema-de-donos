# O Sistema da Reforma: o que o dono recebe

Uma página única, na identidade visual do Manual de Donos (ID V2, os mesmos tokens do Sistema da 6x1: bege, bordô, salmão, Instrument Serif nos títulos, Archivo no texto, Big Shoulders nos números, logo pequena no canto superior esquerdo). O template é `assets/template-sistema-reforma.html` e **não se edita**: só o bloco de dados muda, pelo script. A página recalcula tudo no navegador quando o dono troca o cenário, mexe no reajuste ou corrige um número, e salva edições, cenário, reajuste e o progresso do plano (banco da página publicada → navegador → memória, nessa ordem; o topo diz onde está salvando).

No topo, sempre: logo, estado de salvamento, "Copiar para o Claude", nome do negócio (o regime vem com "?") e a **faixa curta**: "Recomendação base feita por IA, com a lei conferida em <data>. Toda decisão passa pelo seu contador." Logo abaixo, as 6 abas e o seletor de cenário (Conservador · Base · Favorável, com "?"), que muda todos os números.

**Resultado em 5 segundos (aba 1, primeiro bloco):** painel bordô "Seu resultado em 2027" com 2 respostas: "Se você não mexer no preço" (margem hoje → 2027 em número grande, lucro, imposto e diferença por mês) e "Quanto o preço precisa mudar em 01/01/2027" (pra manter o lucro em R$ e pra manter a margem, lado a lado, sem escolher por ele). **Logo abaixo, sempre, o bloco "Recomendação base, não decisão."** com a frase fixa "Toda decisão passa pelo seu contador: ele olha o seu caso e o seu perfil de risco." e, ao abrir "O que o contador vai olhar", o texto de `textos.recomendacao_base` (ou o padrão da página) e a data da lei. O mesmo bloco abre a aba 5; as abas 3 e 4 terminam com uma linha curta "Recomendação base" mandando validar com o contador. Depois vêm a frase da recomendação e o cartão "Seu segmento na Reforma".

**"?" do dono leigo:** um botão "?" redondo ao lado de Carga, Crédito, Contrato e Caixa (em todo título de C) e dos termos técnicos (CBS, IBS, split payment, Lucro Presumido, Lucro Real, Simples, Simples híbrido, alíquota, margem, cláusula de reequilíbrio, cenários, ICMS e ISS). Ao tocar ou clicar (teclado também), abre um balão com "O que é", "No dia a dia" (exemplo com número) e "Por que importa pro preço"; fecha no X, tocando fora ou com Esc. No celular vira painel no pé da tela. No máximo 1 "?" por termo por aba. Os "?" dos números da aba 1 abrem "De onde vem esse número". Os textos ficam no objeto `GLOSS` do template.

## As 6 abas

| Aba | O que mostra |
| --- | --- |
| 1. Seu impacto | Resultado em 5 segundos (margem sem reajuste e preço pra manter o lucro e a margem); bloco "Recomendação base, não decisão"; frase da recomendação e preço de 2027; "Seu segmento na Reforma"; "O relógio da Reforma" (dias até 01/01/2027 e, no Simples, até 20/12/2026); "A conta por trás do resultado": 6 números com "?" que explica a conta (imposto hoje, imposto 2027, crédito das compras, custo do cliente empresa, caixa no split payment, contratos sem cláusula); diagnóstico; os 4 Cs em cartões, sempre na ordem Carga, Crédito, Contrato, Caixa, com o cartão "comece por aqui" destacado (Crédito pra quem vende pra empresa, Carga pra quem vende só pra pessoa física), com "?", o peso de cada um e o que fazer. |
| 2. Os 4 Cs | Cada C com a conta ao lado: Carga (débito, crédito, imposto, diferença), Crédito (custo líquido de R$ 100 pro cliente no Real, no Presumido e no Simples, hoje e em 2027), Contrato (faturamento em preço fechado e margem em risco, com atalho pra cláusula), Caixa (imposto por mês, débito no B2B, capital de giro no split). No Simples, tabela "ficar no DAS × regime regular" lado a lado. |
| 3. Preço e cenários | Os 3 cenários (tabela no computador, cartões no celular) com imposto, impacto no preço, margem no mesmo preço, preço pra manter a margem, pra manter o lucro e custo do cliente empresa; simulador "Teste o seu preço de 2027" (régua de reajuste com atalhos manter preço, manter lucro, manter margem) que mostra margem, lucro e o custo do cliente. |
| 4. Prazos e plano | Linha do tempo 2026 a 2033 com os marcos que pedem ação em destaque e contagem; plano em 3 blocos (fazer agora, próximos 90 dias, antes de cada fase) com caixas de marcar e progresso salvo; monitorar; riscos e oportunidades. |
| 5. Contador e contrato | Perguntas pro contador com botão "Copiar as perguntas"; rascunho da cláusula de reequilíbrio tributário com botão "Copiar a cláusula" e o aviso de que não substitui advogado nem contador; pontos a confirmar (os [VERIFICAR]); botões "Peça ao Claude" (aviso de reajuste, aditivo, roteiro do contador, mensagem pros fornecedores). |
| 6. Seus dados | Campos editáveis (faturamento, margem, ICMS e ISS, IRPJ e CSLL, % PF, carteira por regime, preço fechado, recebido por Pix e boleto, crédito que o cliente no Real toma hoje, compras com crédito, fornecedor do Simples, ICMS ou ISS dentro das compras, PIS e Cofins no DAS, prazo do imposto), regime, redução de setor (0, 30, 40, 50, 60, 70 ou 100%, com o padrão do segmento marcado) e escolha do Simples; selo "estimado" nos números que o Claude estimou; premissas; fontes com data; como o sistema calcula. |

Cada aba termina com o botão pra próxima: impacto → 4 Cs → preço → plano → contador → dados.

**Regime específico que o sistema não calcula** (segmento com cálculo `contador`): as abas 1, 2 e 3 mostram o aviso "Seu segmento tem regime específico: aqui o sistema não calcula", com a base legal e o motivo, no lugar dos números, e mandam pro plano. Plano, contador e dados funcionam normalmente. Segmento `aproximado` mostra os números com o selo "estimativa aproximada".

**Em disputa**: na aba dos 4 Cs, o C Carga mostra num quadro tracejado, à parte da tabela, quanto o dono deixaria de pagar se a CBS sair da base do ICMS ou ISS e da receita do Presumido. Não entra na conta.

## Entrega

O script gera **um** arquivo, `sistema-reforma-<negocio>.html`, e confere sozinho que o layout é o oficial (linha "PAINEL OK"). É esse arquivo, byte a byte, que se entrega (caminhos na seção 5 do SKILL.md). O rodapé do painel mostra "layout <versão> · <digital>": é assim que dá pra saber, olhando qualquer painel de membro, se ele saiu do template oficial.

## Formato fixo (igual pra todo dono)

- Mesmo template, mesmas 6 abas, mesmas seções, na mesma ordem, em todo negócio. Só os números e os textos mudam.
- Os 4 Cs sempre na ordem do framework (Carga, Crédito, Contrato, Caixa); muda só qual cartão leva o "comece por aqui".
- Toda seção aparece: o script recusa JSON com seção vazia ou com texto que estoura o cartão (limites em `estrutura-dados.md`).
- Só 2 variações são previstas, e as 2 vêm do template: no Simples, a aba 2 ganha a tabela "ficar no DAS × regime regular"; em regime específico que o sistema não calcula, as abas 1 a 3 mostram o aviso pro contador no lugar dos números.
- Testado em 7 casos (serviço B2B e varejo no Presumido, Simples, Lucro Real, incorporação, mínimo e máximo de texto) em 320, 375, 768 e 1280 px: mesma estrutura nos 28, sem rolagem lateral e sem erro no console.

## Testado em

320, 375 e 768 px (celular e tablet) e 1280 px (computador), sem erro no console, sem rolagem lateral, alvos de toque de 44 px e contraste AA: abas roláveis no celular, cenários em cartões, tabelas de apoio dentro do cartão. Recalcula ao trocar cenário, ao editar número, ao trocar regime, redução e escolha do Simples, e guarda depois de recarregar a página (testado no navegador local; o banco da página publicada não foi testado fora da ferramenta Artifact).
