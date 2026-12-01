# O Sistema da 6x1: o que o dono recebe

Uma página única, na identidade visual do Manual de Donos (ID V2: bege, bordô, salmão, Instrument Serif nos
títulos, Archivo no texto, Big Shoulders nos números, logo pequena no canto superior esquerdo). O template é
`assets/template-sistema-6x1.html` e **não se edita**: só o bloco de dados muda, pelo script. A página
recalcula tudo no navegador quando o dono mexe na escada ou nos dados, e salva as edições e o progresso do
plano (banco da página publicada → navegador → memória, nessa ordem; o topo diz onde está salvando).

No topo, sempre: logo, estado de salvamento, "Copiar para o Claude", nome do negócio e o aviso fixo de que é
um plano sugestivo feito por IA e que o dono deve contratar um advogado para as decisões. Logo abaixo, o
seletor de fase (42h dez/26 · 40h dez/27) que muda todos os números.

## As 5 abas (as 8 seções de sempre, organizadas)

| Aba | Seções | O que mostra |
| --- | --- | --- |
| 1. Seu impacto | Em uma frase · Quando cada coisa passa a valer · Os números do seu negócio · Diagnóstico resumido | Frase em destaque com a escala recomendada; contagem regressiva de dias até 16/12/2026 e linha do tempo com "hoje"; 8 indicadores (pessoas alcançadas, horas que somem, pessoas equivalentes, valor da hora, folga paga dos comissionistas, custo a mais por mês, margem hoje → nova, repasse de preço), cada um com "?" que explica a conta; diagnóstico em parágrafos; tabela grupo a grupo; quem fica fora da conta; o que você não pode fazer. |
| 2. Escada e escala | (nova) A Escada da 6x1 no seu negócio · Escala recomendada | Os 4 degraus em forma de escada, com horas, % do buraco, custo e o "como" de cada um; barra do buraco de horas dividida por degrau; a semana-modelo desenhada (seg a dom) com conferência automática de teto, 2 folgas, dia acima de 10h, até 8h24 (liminar), dia maior sem dia menor para compensar e interjornada de 11h, e a linha de pessoas trabalhando por dia contra o mínimo. |
| 3. Quanto custa | Simulação: quanto custa cada caminho | Barras de custo a mais por mês e de margem para os 5 caminhos (absorver, hora extra, parcial, contratar, escada); tabela 42h × 40h com repasse; painel "Ajuste a sua escada" com 4 controles e o tipo de ferramenta, que recalcula o sistema inteiro. |
| 4. Plano de ação | Plano de ação · Riscos e oportunidades · Pontos a confirmar | 4 colunas (fazer agora, até 16/12/2026, até 16/12/2027, monitorar) com caixas de marcar e barra de progresso salva; cartões de risco do crítico para a oportunidade; pontos a confirmar; botões "Peça ao Claude" (comunicado, roteiro do contador, roteiro do sindicato, lista de documentos). |
| 5. Seus dados | (apoio) | Tabela editável por grupo e dados financeiros; premissas; base legal e limites da simulação. |

Cada aba termina com o botão para a próxima: o dono é levado pela ordem impacto → caminho → custo → ação.

## Entrega

O script gera 2 arquivos: `sistema-6x1-<negocio>.html` (documento completo) e `.pagina.html` (só o conteúdo).
Com a ferramenta Artifact, publique o `.pagina.html` com o título "Sistema da 6x1 · <negócio>". Sem ela,
entregue o `.html` como arquivo e diga para abrir no navegador.
