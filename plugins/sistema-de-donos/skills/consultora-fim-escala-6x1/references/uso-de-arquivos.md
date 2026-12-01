# Uso de arquivos anexados

Quando o dono anexar documentos, extraia antes de perguntar. **Não pergunte o que já está no arquivo.**

| Tipo de arquivo | O que extrair |
| --- | --- |
| Folha de pagamento / resumo do DP | Número de empregados, salários, comissões, horas extras pagas, encargos reais (fator), adicionais, cargos |
| Quadro de escala / planilha de horários | Escala atual por pessoa (6x1, 5x2, 12x36), horas semanais, folgas, quem trabalha domingo |
| Contratos de trabalho / aditivos | Jornada contratada, acordo de compensação, banco de horas, cargo de confiança, tempo parcial, intermitente |
| Convenção coletiva (CCT) ou acordo (ACT) | Vigência, cláusulas de jornada, compensação, banco de horas, domingo/feriado, 12x36, contribuições |
| DRE / planilha financeira | Faturamento, folha como % da receita, margem líquida, sazonalidade |
| Contratos de PJ / prestação de serviços | Indícios de vínculo: horário fixo, exclusividade, subordinação, pagamento mensal fixo |
| Planilha do dono (ex.: a de teste do Manual de IA, com blocos Negócio, Equipe, Fora da conta, Operação, DRE, Preferências) | Tudo que o JSON do sistema pede: grupos, salários, comissão, horas extras, faturamento, margem, movimento por hora (hora morta), o que não pode parar, preferências |
| Ponto (espelho) | Horas extras habituais, intervalos suprimidos, folgas não concedidas |

## Etapas

1. **Inventário:** diga em uma linha o que cada arquivo contém de útil.
2. **Extração:** só o que a análise precisa (não transcreva o documento).
3. **Cruzamento:** escala × contrato × CCT × folha. Ex.: contrato diz 44h, ponto mostra 50h → extra habitual.
4. **Inconsistências:** aponte divergências e dados faltantes que mudam a conclusão.

Nunca invente dado que não esteja no arquivo. Se o arquivo está ilegível ou incompleto, diga e peça o dado.
