# Mapa por segmento: o que a Reforma faz com cada tipo de PME

**Conferido em 14/12/2026** contra o texto atualizado da LC 214/2025 (com a LC 227/2026). Fontes e datas em `legislacao-e-cronograma.md`. Use este mapa pra:

1. escolher a **chave** de `tributos.segmento` no JSON (é ela que define a redução e o tipo de cálculo);
2. dizer ao dono, em 1 linha, o que vale pro segmento dele;
3. saber quando o sistema **não calcula** e manda pro contador.

Regras que valem pra todos:

- A redução de alíquota vale sobre a alíquota padrão da CBS **e** sobre o IBS de teste (LC 214, arts. 126, § 4º, 344 e 347). Em 2027, sem redução: 10,5% (10,4% de CBS + 0,1% de IBS).
- **Quem vende com redução continua tomando crédito cheio** das compras de fornecedor na alíquota cheia (art. 47, § 10). Alíquota zero mantém o crédito (art. 52); **isenção anula** (art. 51).
- A redução depende da **classificação** (NCM pra produto, NBS pra serviço) e dos requisitos de cada artigo. **O nome comercial não basta**: o contador confirma o código.
- ICMS e ISS ficam fora da base da CBS até 2032 (art. 12, § 2º, V) em todos os segmentos.
- Quando a empresa tem atividades em segmentos diferentes, use a que mais pesa no faturamento e diga isso nas premissas. Se as 2 pesam, rode o sistema 2 vezes.

Legenda do **cálculo**: `normal` (o sistema calcula) · `aproximado` (regime específico que dá pra estimar com ressalva; a página mostra o selo "estimativa aproximada") · `contador` (o sistema **não calcula**: a página mostra o aviso no lugar dos números e a IA não escreve número de impacto).

## Tabela rápida

| Segmento | Chave | Redução 2027 | Regime | Cálculo |
|---|---|---|---|---|
| Comércio varejista | `varejo` | 0 | geral | normal |
| Atacado e distribuição | `atacado` | 0 | geral | normal |
| Indústria | `industria` | 0 (alimentos, medicamentos e outros: ver abaixo) | geral | normal |
| Serviço B2B (consultoria, treinamento, terceirização) | `servico_b2b` | 0 | geral | normal |
| Tecnologia e SaaS | `tecnologia` | 0 (segurança cibernética: 60%) | geral | normal |
| Agência e marketing | `agencia_marketing` | 0 | geral | normal |
| Profissões regulamentadas (as 18) | `profissao_regulamentada` | 30% | diferenciado | normal |
| Clínicas e saúde | `saude` | 60% | diferenciado | normal |
| Escolas (ensino regular, técnico, superior) | `educacao` | 60% | diferenciado | normal |
| Cursos livres, idiomas, treinamentos | `cursos_livres` | 0 | geral | normal |
| Academias | `academia` | 30% (conservador) | diferenciado | normal |
| Bares e restaurantes | `bares_restaurantes` | 40% | específico | aproximado |
| Hotelaria, pousadas, parques | `hotelaria` | 40% | específico | aproximado |
| Agência de turismo | `agencia_turismo` | 40% sobre a margem | específico | aproximado |
| Construção civil (obra) | `construcao` | 50% | específico (imóveis) | aproximado |
| Incorporação e loteamento | `incorporacao` | 50% + redutores | específico (imóveis) | **contador** |
| Imobiliária e corretagem | `imobiliaria` | 50% | específico (imóveis) | aproximado |
| Locação de imóveis | `locacao_imoveis` | 70% | específico (imóveis) | aproximado |
| Transporte de carga | `transporte_carga` | 0 | geral | normal |
| Transporte coletivo intermunicipal e interestadual | `transporte_passageiros_coletivo` | 40% | específico | aproximado |
| Transporte público urbano e metropolitano (ônibus, metrô) | `transporte_passageiros_urbano` | isento | específico | aproximado |
| Fretamento, turismo, app | `transporte_passageiros_outros` | 0 | geral | normal |
| Produtor rural | `agro` | 60% / zero / não contribuinte | diferenciado e específico | **contador** |
| Indústria e comércio de alimentos | `alimentos` | 60% (ou zero na cesta básica) | diferenciado | aproximado |
| Farmácia e drogaria | `farmacia` | 60% (ou zero) no medicamento | diferenciado | aproximado |
| Beleza e estética | `beleza_estetica` | 0 | geral | normal |
| E-commerce | `ecommerce` | 0 | geral | normal |
| Franqueadora | `franquia` | 0 | geral | normal |
| Logística e armazenagem | `logistica` | 0 | geral | normal |
| Exportação | `exportacao` | imune (100%), mantém crédito | diferenciado | aproximado |
| Serviços financeiros | `servicos_financeiros` | regime próprio | específico | **contador** |
| Planos de saúde | `planos_saude` | regime próprio | específico | **contador** |
| Combustíveis | `combustiveis` | monofásico por litro | específico | **contador** |
| Cooperativa | `cooperativa` | zero no ato cooperativo (opcional) | específico | **contador** |
| Sociedade Anônima do Futebol | `saf` | 5% sobre a receita (4% federais + 1% CBS) e IBS | específico | **contador** |
| MEI | `mei` | valor fixo no DAS-MEI | Simples | **contador** (não precisa do sistema) |

Simples Nacional vale pra qualquer segmento: a redução do segmento muda pouco quem fica no DAS (a CBS vai dentro da guia, pela tabela do anexo). O que muda é a escolha DAS × regime regular (seção 5 de `legislacao-e-cronograma.md`).

## Segmento a segmento

### Comércio varejista (`varejo`)
- **Regime**: geral, alíquota cheia (10,5% em 2027). Produto com redução (alimento, medicamento, higiene de baixa renda) vende com a redução do produto, item a item.
- **Crédito**: mercadoria, aluguel (com 70% de redução na locação, o crédito vem menor), energia, marketing, software, frete. Confecção e fornecedor pequeno no Simples passam só o que pagaram no DAS.
- **Atenção**: cadastro de NCM no PDV e no e-commerce; ICMS sobre a CBS em disputa (SP diz que entra); quem vende só pra pessoa física sente o reajuste no preço inteiro; em 2027 a CBS é igual no Presumido e no Real (a escolha do regime de IR não muda o imposto do consumo).

### Atacado e distribuição (`atacado`)
- **Regime**: geral. Margem curta e compra alta: o crédito decide.
- **Crédito**: quase toda a compra gera crédito. Cliente varejista no regime regular toma crédito cheio do que compra de você.
- **Atenção**: cliente do Simples só aproveita o que pagou no DAS; venda pra outro estado segue o destino no IBS; substituição tributária do ICMS continua até 2032.

### Indústria (`industria`)
- **Regime**: geral. **IPI zerado em 2027**, menos produto com industrialização incentivada na Zona Franca.
- **Imposto Seletivo** a partir de 02/02/2027 pra veículo, embarcação, aeronave, cigarro, bebida alcoólica e açucarada, bem mineral (MP 1.399/2026). Quem fabrica esses itens: [VERIFICAR] com o contador, o sistema não calcula o IS.
- **Crédito**: insumo, embalagem, energia, frete, serviço, máquina (ativo imobilizado dá crédito).
- **Atenção**: alimento, medicamento, dispositivo médico e insumo agropecuário têm redução: use `alimentos` ou peça ao contador o mix.

### Serviço B2B geral (`servico_b2b`)
- **Regime**: geral, alíquota cheia. **Treinamento corporativo e curso livre não estão no Anexo II** (educação): sem redução.
- **Crédito**: pouco insumo (software, aluguel, marketing, terceiros). Serviço com folha alta é o perfil que mais paga a mais: folha não gera crédito.
- **Atenção**: no Presumido o salto é de 3,65% cumulativo pra CBS não cumulativa; a saída é o crédito do cliente (cliente no regime regular recupera a CBS que você cobra). Hoje o cliente no Real raramente toma crédito de PIS e Cofins de consultoria e treinamento; em 2027 toma.

### Tecnologia e SaaS (`tecnologia`)
- **Regime**: geral. **60% de redução** pra serviço de **segurança da informação e cibernética** do Anexo XI de empresa com sócio brasileiro com 20% do capital ou mais (art. 142, II, com LC 227/2026).
- **Crédito**: nuvem, licenças, marketing, terceiros. Licença e serviço do exterior: importação de serviço paga CBS e dá crédito ([VERIFICAR] como cada fornecedor estrangeiro vai cobrar).
- **Atenção**: **exportação de software e serviço é imune** e mantém o crédito (use `exportacao` se for o grosso da receita); plataforma digital pode responder pelo imposto do vendedor (arts. 22 e 23).

### Agência e marketing (`agencia_marketing`)
- **Regime**: geral. A redução de 60% de "comunicação institucional" (art. 140) vale **só** pra serviço prestado à administração pública direta, autarquias e fundações. Pro resto, alíquota cheia.
- **Crédito**: mídia comprada, produção, freelancer PJ (Simples passa pouco), software.
- **Atenção**: repasse de mídia em nome do cliente com nota em nome dele não entra na base (art. 12, § 2º, IV); cliente empresa no regime regular toma crédito.

### Profissões regulamentadas (`profissao_regulamentada`)
- **Redução de 30%** (art. 127) pras 18 profissões: **administradores; advogados; arquitetos e urbanistas; assistentes sociais; bibliotecários; biólogos; contabilistas; economistas; economistas domésticos; profissionais de educação física; engenheiros e agrônomos; estatísticos; médicos veterinários e zootecnistas; museólogos; químicos; profissionais de relações públicas; técnicos industriais; técnicos agrícolas.**
- **Requisitos**: pessoa física habilitada; ou sociedade em que todos os sócios são habilitados e fiscalizados pelo conselho, sem sócio pessoa jurídica, sem participar de outra empresa, sem atividade fora das habilitações, com o serviço-fim prestado pelos sócios (pode ter auxiliar). Natureza jurídica e forma de dividir o lucro não importam; pode juntar profissões diferentes.
- **Fora da lista**: médico, dentista, psicólogo, fisioterapeuta, nutricionista e outras da saúde ficam nos 60% da saúde (`saude`). Corretor, publicitário, programador, designer: alíquota cheia.
- **Atenção**: muitos escritórios estão no Simples: a redução importa pra quem está no regime regular ou no híbrido. Advocacia e contabilidade no regime regular com cliente empresa: o crédito do cliente compensa parte do aumento.

### Clínicas e serviços de saúde (`saude`)
- **Redução de 60%** (art. 130) pros serviços do **Anexo III**: cirúrgicos, ginecológicos e obstétricos, psiquiátricos, UTI, urgência, hospitalares, clínica médica, médicos especializados, **odontológicos, enfermagem, fisioterapia, laboratório, diagnóstico por imagem**, banco de material biológico, ambulância, parto e pós-parto, **psicologia**, vigilância sanitária, epidemiologia, vacinação, **fonoaudiologia, nutrição, optometria**, instrumentação cirúrgica, biomedicina, serviços farmacêuticos, cuidado a idosos e pessoas com deficiência, apoio domiciliar, esterilização e **serviços funerários**.
- **Crédito**: crédito cheio das compras (material, equipamento, aluguel, laboratório terceirizado). Glosa do plano de saúde não paga fica fora da base.
- **Atenção**: **estética e procedimento estético não entram** (alíquota cheia, e é uso pessoal pro comprador empresa); venda de produto (dermocosmético) é cheia; dispositivo médico do Anexo IV tem 60% e alguns têm zero.

### Escolas e educação (`educacao`)
- **Redução de 60%** (art. 129) só pra mensalidade dos cursos do **Anexo II**: educação infantil (creche, pré-escola), fundamental, médio, técnico de nível médio, EJA, **superior (graduação, pós-graduação, extensão, sequenciais)**, Libras e escrita tátil, línguas nativas de povos originários, educação especial.
- **Fora**: material, uniforme, cantina, transporte, evento (alíquota cheia, art. 129, § único, II). **Curso livre, idioma, preparatório, treinamento corporativo e curso online sem reconhecimento: alíquota cheia** (`cursos_livres`).
- **Crédito**: crédito cheio das compras.
- **Atenção**: ProUni tem alíquota zero (Capítulo IV); escola no Simples continua no DAS.

### Cursos livres, idiomas e treinamentos (`cursos_livres`)
- **Regime**: geral, alíquota cheia. É o caso de escola de idioma, curso profissionalizante livre, infoproduto, treinamento in company.
- **Atenção**: muito B2C (aluno pessoa física sente o preço inteiro); quem vende pra empresa usa o crédito do cliente como argumento.

### Academias e atividade física (`academia`)
- **30% de redução** pela profissão de educação física (art. 127, X): **pra pessoa jurídica basta estar submetida à fiscalização do conselho (CREF)**, sem os outros requisitos societários (art. 127, § 3º). É a hipótese que o sistema usa (conservadora).
- **Possível 60%**: "educação desportiva" (NBS 1.2205.12.00, art. 141, I). [VERIFICAR] se o serviço da academia se classifica aí.
- **Atenção**: serviço esportivo é **uso pessoal** pro comprador empresa (art. 57, I, f): plano corporativo pago pela empresa pro funcionário não dá crédito.

### Bares, restaurantes e lanchonetes (`bares_restaurantes`)
- **Regime específico com 40% de redução** (arts. 273 a 276) sobre alimentação e bebida não alcoólica preparada no local. **Calculo aproximado.**
- **Fora do regime (alíquota cheia)**: bebida alcoólica (mesmo preparada), produto comprado pronto e revendido sem preparo, refeição pra empresa sob contrato (CNAE 5620-1/01).
- **Base**: gorjeta até 15% repassada ao empregado fica fora; o que o app de entrega retém fica fora.
- **Crédito**: o restaurante toma crédito das compras; **o cliente empresa não toma crédito** (art. 276).
- **Atenção**: se bebida alcoólica pesa muito no faturamento, a redução média fica menor que 40%: diga isso e ajuste a redução no sistema ou rode 2 vezes.

### Hotelaria, pousadas e parques (`hotelaria`)
- **Regime específico com 40% de redução** (arts. 277 a 283): hospedagem (inclusive imóvel residencial mobiliado) e parques de diversão e temáticos. Alimentação servida segue a regra de bares e restaurantes (LC 227/2026).
- **Crédito**: o hotel toma crédito das compras; **o hóspede empresa não toma crédito** (art. 283).

### Agência de turismo (`agencia_turismo`)
- **Regime específico** (arts. 288 a 291): a base é o valor cobrado **menos o repasse aos fornecedores** intermediados; alíquota igual à de hotelaria (40% de redução). Comissão e incentivo pagos por terceiros entram na base.
- **No sistema**: informe como faturamento **só a receita da agência** (margem e comissões), não o valor do pacote.
- **Crédito**: o cliente empresa toma crédito da intermediação (art. 290).

### Construção civil (`construcao`)
- **Regime específico de imóveis** (art. 252, V) com **50% de redução** (art. 261) no serviço de construção civil.
- **Crédito**: material, subempreitada, equipamento.
- **Atenção**: material aplicado, medição e contrato longo mudam a conta; obra pública tem o redutor de compras públicas. Valide a base com o contador.

### Incorporação e loteamento (`incorporacao`) · o sistema não calcula
- **Regime específico de imóveis** (arts. 251 a 270): 50% de redução, **redutor de ajuste** (valor do terreno e custos históricos), **redutor social** de R$ 100 mil por imóvel residencial novo e R$ 30 mil por lote residencial (art. 259), regras de transição pra quem está no RET e contratos firmados antes da Reforma.
- **Por que não calcula**: a base depende de cada empreendimento. Leve ao contador.

### Imobiliária e corretagem (`imobiliaria`)
- **Regime específico de imóveis**: intermediação e administração (art. 252, IV) com **50% de redução** (art. 261).
- **Atenção**: corretor pessoa física autônomo segue a regra dele (MEI, Simples ou não contribuinte); a imobiliária no regime regular dá crédito pro cliente empresa.

### Locação de imóveis (`locacao_imoveis`)
- **70% de redução** em locação, cessão onerosa e arrendamento (art. 261, § único). Locação residencial: **redutor social de R$ 600 por imóvel por mês** (art. 260, com LC 227/2026).
- **Pessoa física** só vira contribuinte se, no ano anterior, a receita de aluguel passar de R$ 240 mil **e** tiver mais de 3 imóveis (art. 251, § 1º).
- **Atenção**: inquilino empresa no regime regular toma crédito; condomínio edilício não é contribuinte (pode optar).

### Transporte de carga (`transporte_carga`)
- **Regime**: geral, alíquota cheia. Carga aérea regional: 40% (art. 287).
- **Crédito**: diesel (combustível monofásico dá crédito pelo valor da nota), pneu, manutenção, veículo. **Contratar caminhoneiro autônomo pessoa física ou MEI dá crédito presumido** (art. 169).
- **Atenção**: cliente empresa no regime regular toma crédito do frete; CT-e com CBS destacada.

### Transporte de passageiros
- **Coletivo intermunicipal e interestadual** (`transporte_passageiros_coletivo`): regime específico com **40% de redução** (art. 286), só o transporte público (autorização, permissão ou concessão). Crédito das compras mantido.
- **Urbano, semiurbano e metropolitano por ônibus e metrô** (`transporte_passageiros_urbano`): **isento** (art. 157); ferroviário e hidroviário urbano: redução de 100% sem crédito (art. 285). Sem crédito das compras.
- **Fretamento, turismo, escolar e app** (`transporte_passageiros_outros`): regra geral [VERIFICAR] caso a caso.

### Produtor rural (`agro`) · o sistema não calcula
- Produtor rural pessoa física ou jurídica com **receita abaixo de R$ 3,6 milhões por ano** (e o integrado) **não é contribuinte** (art. 164), mas pode optar pelo regime regular; quem compra dele toma crédito presumido.
- Produto agropecuário in natura e insumo agropecuário: **60%**; hortícolas, frutas e ovos e cesta básica: **zero** (Anexos I e XV).
- **Por que não calcula**: depende de produto, receita e opção. Leve ao contador. Agroindústria usa `alimentos` ou `industria`.

### Alimentação: indústria e comércio de alimentos (`alimentos`)
- **Cesta básica nacional** (Anexo I: arroz, feijão, leite, carnes, farinhas, café, óleo, manteiga, pão francês e outros): **alíquota zero**, com crédito mantido.
- **Alimentos do Anexo VII**: **60%**. O resto (doce, salgadinho, refrigerante): alíquota cheia, e bebida açucarada paga Imposto Seletivo.
- **No sistema**: escolha a redução do produto que mais pesa (o padrão é 60%) e diga isso. Mix muito misturado: rode o sistema por linha de produto.
- **Crédito**: crédito cheio das compras. Padaria e lanchonete que preparam no local podem estar em `bares_restaurantes`.

### Farmácia e drogaria (`farmacia`)
- Medicamento registrado na Anvisa: **60%** (art. 133); os do Anexo XIV: **zero**; produtos de saúde menstrual: zero. Perfumaria, higiene comum e conveniência: cheia (higiene de baixa renda do Anexo VIII: 60%).
- **No sistema**: use a redução do mix principal e diga isso.

### Beleza e estética (`beleza_estetica`)
- **Regime**: geral, alíquota cheia (salão, barbearia, clínica de estética não médica).
- **Atenção**: serviço estético é **uso pessoal** (art. 57): empresa que compra não toma crédito. Muitos salões são Simples ou MEI; o profissional parceiro (Lei do Salão Parceiro) [VERIFICAR] com o contador.

### E-commerce (`ecommerce`)
- **Regime**: geral. **Marketplace e plataforma digital** se inscrevem e podem responder pelo imposto do vendedor que não emite nota (arts. 22 e 23).
- **Crédito**: mercadoria, frete, comissão do marketplace, mídia.
- **Atenção**: IBS pelo destino (estado e município do comprador); split payment começa só entre empresas e sem cartão.

### Franquias (`franquia`)
- **Franqueadora**: royalties, taxa de franquia e de publicidade, alíquota cheia; franqueado no regime regular toma crédito.
- **Franqueado**: use o segmento da loja dele (restaurante, varejo, serviço).

### Logística e armazenagem (`logistica`)
- **Regime**: geral. Armazenagem, operação logística e frete: cheia.
- **Crédito**: aluguel de galpão (com 70% de redução na locação), energia, equipamento, frete subcontratado, autônomo com crédito presumido.

### Exportação (`exportacao`)
- **Imune** e **mantém o crédito** das compras (arts. 79 e 51, § 2º): o crédito vira saldo pra compensar ou pedir ressarcimento. O sistema mostra imposto negativo.
- **Atenção**: prova da exportação de serviço (resultado no exterior, art. 80); prazo de ressarcimento.

### Regimes em que o sistema não calcula
- **Serviços financeiros** (arts. 181 a 233), **planos de saúde** (arts. 234 a 243), **combustíveis** (arts. 172 a 180), **cooperativas** (arts. 271 e 272; opção pro regime de 2027 até 15/12/2026, [VERIFICAR]), **SAF** (arts. 292 a 296), **incorporação** e **produtor rural**: base, alíquota ou opção próprias. A página mostra o aviso; a IA monta o plano, as perguntas pro contador e a cláusula, sem número de impacto.
- **MEI**: CBS de R$ 0,994 e IBS de R$ 0,006 por mês em 2027 e 2028, dentro do DAS-MEI. Diga isso em 2 linhas e não monte o sistema.
