#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema da Reforma · Manual de Donos
Valida o JSON do negócio, faz a conta (as mesmas fórmulas da página) e monta o sistema.

Uso:
  python3 montar_sistema.py dados.json                  -> gera sistema-reforma-<negocio>.html na pasta atual
  python3 montar_sistema.py dados.json --saida pasta/   -> gera na pasta indicada
  python3 montar_sistema.py dados.json --so-validar     -> só confere e mostra a conta, não gera arquivo
  python3 montar_sistema.py dados.json --json           -> imprime também os números calculados em JSON
  python3 montar_sistema.py --exemplo > dados.json      -> JSON de exemplo para preencher

  python3 montar_sistema.py --conferir painel.html      -> confere se um painel gerado está com o layout oficial intacto

Gera UM arquivo: sistema-reforma-<negocio>.html (documento completo). É esse arquivo, sem nenhuma mudança,
que se publica ou se entrega. O layout é travado: o script confere a impressão digital do template antes de
gerar e confere o painel depois de gerar. Só o JSON muda de um negócio pro outro.
Sai com código 1 se houver ERRO. AVISOS não impedem a geração: leia e decida.
Estrutura do JSON e fórmulas: references/estrutura-dados.md. Mapa por segmento: references/segmentos.md.
"""
import argparse, datetime, hashlib, json, pathlib, re, sys, unicodedata

AQUI = pathlib.Path(__file__).resolve().parent
TEMPLATE = AQUI.parent / 'assets' / 'template-sistema-reforma.html'

# Layout oficial do painel. Se o template mudar, o script se recusa a gerar (o painel tem de sair igual pra todo dono).
# Quem mantém a skill atualiza LAYOUT_VERSAO e LAYOUT_DIGITAL juntos, com: python3 montar_sistema.py --digital
LAYOUT_VERSAO = '2026.12.15'
LAYOUT_DIGITAL = '9347d8f3b5d00e09'
ABRE_DADOS = '<script type="application/json" id="dados">'

# Formato fixo: quantos itens e quantos caracteres cada bloco do painel aceita (os 2 exemplos estão dentro).
# Fora disso o painel desequilibra (cartão vazio, cartão gigante, seção sumindo), então vira ERRO.
LIMITES_LISTA = {  # caminho: (mín, máx itens, máx caracteres por item)
    'textos.diagnostico': (3, 4, 460), 'textos.riscos': (4, 6, 220), 'textos.monitorar': (3, 5, 120),
    'textos.perguntas_contador': (6, 8, 180), 'textos.pontos_a_confirmar': (3, 6, 230), 'textos.premissas': (3, 6, 230),
    'textos.fontes': (4, 10, 260), 'textos.plano.agora': (3, 5, 200), 'textos.plano.proximos_90_dias': (3, 5, 200),
    'textos.plano.antes_de_cada_fase': (3, 5, 200)}
LIMITES_TEXTO = {  # caminho: (mín, máx caracteres)
    'negocio.nome': (2, 40), 'negocio.segmento': (5, 90), 'estrategia.resumo_em_uma_frase': (80, 360),
    'estrategia.preco_2027': (120, 450), 'textos.recomendacao_base': (120, 500), 'textos.clausula_reequilibrio': (500, 1400),
    'textos.cs.carga': (40, 210), 'textos.cs.credito': (40, 210), 'textos.cs.contrato': (40, 210), 'textos.cs.caixa': (40, 210),
    'cenarios.conservador.nota': (20, 160), 'cenarios.base.nota': (20, 160), 'cenarios.favoravel.nota': (20, 160)}

# Fatos conferidos em 14/12/2026 (fontes em references/legislacao-e-cronograma.md). O JSON pode sobrescrever em "regras".
REGRAS_PADRAO = {'data_referencia': '2026-12-14', 'aliquota_referencia_cbs': 10.5, 'aliquota_cbs': 10.4, 'aliquota_ibs': 0.1,
                 'inicio_cbs': '2027-01-01', 'prazo_simples': '2026-12-20', 'pis_cofins_presumido': 3.65, 'pis_cofins_real': 9.25,
                 'irpj_csll_real_pct': 34}
CENARIOS = (('conservador', 'Conservador', 0.7), ('base', 'Base', 1.0), ('favoravel', 'Favorável', 1.2))
REGIMES = ('simples', 'presumido', 'real')
REDUCOES = (0, 30, 40, 50, 60, 70, 100)
NIVEIS = ('critico', 'alto', 'moderado', 'oportunidade')
TIPOS = ('real', 'presumido', 'simples')
CALCULOS = ('normal', 'aproximado', 'contador')

# Mapa por segmento (detalhe e fontes em references/segmentos.md). reducao = redução de alíquota da LC 214/2025.
# calculo: normal (regra geral ou redução simples) · aproximado (regime específico que dá pra estimar, com ressalva)
#          contador (regime específico em que o sistema NÃO calcula: a página mostra o aviso no lugar dos números)
def _s(nome, reducao=0, regime='geral', calculo='normal', credito_cliente=True, isento=False, base_legal='', aviso=''):
    return {'nome': nome, 'reducao': reducao, 'regime': regime, 'calculo': calculo, 'credito_cliente': credito_cliente,
            'isento': isento, 'base_legal': base_legal, 'aviso': aviso}

SEGMENTOS = {
    'varejo': _s('Comércio varejista', base_legal='Regra geral (LC 214/2025)'),
    'atacado': _s('Atacado e distribuição', base_legal='Regra geral (LC 214/2025)'),
    'industria': _s('Indústria', base_legal='Regra geral; IPI zerado em 2027, menos Zona Franca',
                    aviso='Produto do Imposto Seletivo (bebida, cigarro, veículo, mineral) tem regra própria a partir de 02/02/2027.'),
    'servico_b2b': _s('Serviço B2B (consultoria, treinamento, terceirização)', base_legal='Regra geral (LC 214/2025)',
                      aviso='Curso livre e treinamento corporativo não estão no Anexo II: alíquota cheia.'),
    'tecnologia': _s('Tecnologia e SaaS', base_legal='Regra geral; segurança da informação com 60% (art. 142, Anexo XI)',
                     aviso='Serviço de segurança da informação e cibernética de empresa com sócio brasileiro (20% do capital ou mais) tem 60% de redução. Exportação de software é imune.'),
    'agencia_marketing': _s('Agência e marketing', base_legal='Regra geral; 60% só pra comunicação institucional ao poder público (art. 140)'),
    'profissao_regulamentada': _s('Profissão regulamentada (as 18 da lei)', 30, 'diferenciado', base_legal='LC 214/2025, art. 127',
                                  aviso='Vale pra pessoa física habilitada ou sociedade só de sócios habilitados, sem sócio pessoa jurídica, sem participar de outra empresa e sem atividade fora da habilitação.'),
    'saude': _s('Clínicas e serviços de saúde', 60, 'diferenciado', base_legal='LC 214/2025, art. 130 e Anexo III',
                aviso='Só os serviços do Anexo III. Estética e venda de produto ficam na alíquota cheia.'),
    'educacao': _s('Escolas (ensino regular, técnico e superior)', 60, 'diferenciado', base_legal='LC 214/2025, art. 129 e Anexo II',
                   aviso='Só a mensalidade dos cursos do Anexo II. Material, uniforme, cantina, curso livre e idioma ficam na alíquota cheia.'),
    'cursos_livres': _s('Cursos livres, idiomas e treinamentos', base_legal='Regra geral (fora do Anexo II)'),
    'academia': _s('Academias e atividade física', 30, 'diferenciado', base_legal='LC 214/2025, art. 127, X e § 3º',
                   aviso='30% pra empresa de educação física registrada no conselho. Educação desportiva (NBS 1.2205.12.00) pode ter 60% (art. 141): confirmar o código com o contador.'),
    'bares_restaurantes': _s('Bares, restaurantes e lanchonetes', 40, 'especifico', 'aproximado', credito_cliente=False,
                             base_legal='LC 214/2025, arts. 273 a 276',
                             aviso='Bebida alcoólica e produto revendido sem preparo ficam fora do regime (alíquota cheia). Gorjeta até 15% e o que o app de entrega retém ficam fora da base. O cliente empresa não toma crédito.'),
    'hotelaria': _s('Hotelaria, pousadas e parques', 40, 'especifico', 'aproximado', credito_cliente=False,
                    base_legal='LC 214/2025, arts. 277 a 283',
                    aviso='O hóspede empresa não toma crédito. Alimentação servida segue a regra de bares e restaurantes.'),
    'agencia_turismo': _s('Agência de turismo', 40, 'especifico', 'aproximado', base_legal='LC 214/2025, arts. 288 a 291',
                          aviso='A base é o que fica com a agência (deduz o repasse aos fornecedores). Informe como faturamento só a sua receita, não o valor do pacote.'),
    'construcao': _s('Construção civil (serviço de obra)', 50, 'especifico', 'aproximado', base_legal='LC 214/2025, arts. 252, V, e 261',
                     aviso='Material aplicado, medição e contrato de longo prazo mudam a conta. Valide a base com o contador.'),
    'incorporacao': _s('Incorporação e loteamento (venda de imóvel)', 50, 'especifico', 'contador', base_legal='LC 214/2025, arts. 251 a 270',
                       aviso='Venda de imóvel usa redutor de ajuste, redutor social de R$ 100 mil por imóvel residencial novo e regras de transição do RET. O sistema não calcula com segurança.'),
    'imobiliaria': _s('Imobiliária e corretagem (intermediação e administração)', 50, 'especifico', 'aproximado',
                      base_legal='LC 214/2025, arts. 252, IV, e 261'),
    'locacao_imoveis': _s('Locação de imóveis', 70, 'especifico', 'aproximado', base_legal='LC 214/2025, arts. 252, III, 260 e 261',
                          aviso='Locação residencial tem redutor social de R$ 600 por imóvel por mês. Pessoa física só vira contribuinte acima de R$ 240 mil por ano e mais de 3 imóveis.'),
    'transporte_carga': _s('Transporte de carga', base_legal='Regra geral; crédito presumido ao contratar autônomo (art. 169)',
                           aviso='Quem contrata caminhoneiro autônomo pessoa física toma crédito presumido. Carga aérea regional tem 40%.'),
    'transporte_passageiros_coletivo': _s('Transporte coletivo de passageiros intermunicipal e interestadual', 40, 'especifico', 'aproximado',
                                          base_legal='LC 214/2025, arts. 284 e 286',
                                          aviso='Só transporte público coletivo (autorização, permissão ou concessão). Urbano e metropolitano por ônibus é isento (art. 157).'),
    'transporte_passageiros_urbano': _s('Transporte público coletivo urbano e metropolitano', 100, 'especifico', 'aproximado', isento=True,
                                        base_legal='LC 214/2025, art. 157 (isenção)',
                                        aviso='Isento: não paga CBS e também não toma crédito das compras.'),
    'transporte_passageiros_outros': _s('Fretamento, turismo e transporte por app', base_legal='Regra geral (fora do regime específico)'),
    'agro': _s('Produtor rural', 60, 'especifico', 'contador', base_legal='LC 214/2025, arts. 137, 138, 164 a 168',
               aviso='Produtor com receita abaixo de R$ 3,6 milhões por ano não é contribuinte (pode optar). Hortícola, fruta, ovo e cesta básica têm alíquota zero; in natura e insumo, 60%. O sistema não calcula com segurança.'),
    'alimentos': _s('Indústria e comércio de alimentos', 60, 'diferenciado', 'aproximado', base_legal='LC 214/2025, arts. 125, 135 e Anexos I e VII',
                    aviso='Cesta básica (Anexo I) tem alíquota zero; alimentos do Anexo VII, 60%; o resto, cheia. Escolha a redução do produto que mais pesa e confirme com o contador.'),
    'beleza_estetica': _s('Beleza e estética', base_legal='Regra geral (sem redução)',
                          aviso='Serviço estético é de uso pessoal (art. 57): empresa que compra não toma crédito.'),
    'ecommerce': _s('E-commerce', base_legal='Regra geral; marketplace responde pelo imposto em alguns casos (arts. 22 e 23)'),
    'franquia': _s('Franqueadora (royalties e taxas)', base_legal='Regra geral', aviso='O franqueado usa o segmento da loja dele.'),
    'logistica': _s('Logística e armazenagem', base_legal='Regra geral (LC 214/2025)'),
    'farmacia': _s('Farmácia e drogaria', 60, 'diferenciado', 'aproximado', base_legal='LC 214/2025, arts. 133 e 146 e Anexos VI e XIV',
                   aviso='Medicamento tem 60% ou zero; perfumaria e conveniência, alíquota cheia. Use a redução do mix principal.'),
    'exportacao': _s('Exportação (bens ou serviços)', 100, 'diferenciado', 'aproximado', base_legal='LC 214/2025, arts. 79 a 83 (imunidade com crédito)',
                     aviso='Exportação é imune e mantém o crédito das compras (art. 51, § 2º): o crédito vira saldo a compensar ou ressarcir.'),
    'servicos_financeiros': _s('Serviços financeiros', regime='especifico', calculo='contador', base_legal='LC 214/2025, arts. 181 a 233',
                               aviso='Base e alíquota próprias do regime de serviços financeiros. O sistema não calcula com segurança.'),
    'planos_saude': _s('Planos de saúde', regime='especifico', calculo='contador', base_legal='LC 214/2025, arts. 234 a 243',
                       aviso='Base é receita menos indenizações pagas, com regras próprias. O sistema não calcula com segurança.'),
    'combustiveis': _s('Combustíveis', regime='especifico', calculo='contador', base_legal='LC 214/2025, arts. 172 a 180',
                       aviso='Tributação monofásica por litro (ad rem). O sistema não calcula com segurança.'),
    'cooperativa': _s('Cooperativa', regime='especifico', calculo='contador', base_legal='LC 214/2025, arts. 271 e 272',
                      aviso='Regime opcional com alíquota zero no ato cooperativo. O sistema não calcula com segurança.'),
    'saf': _s('Sociedade Anônima do Futebol', regime='especifico', calculo='contador', base_legal='LC 214/2025, arts. 292 a 296',
              aviso='Tributação unificada sobre a receita (TEF). O sistema não calcula com segurança.'),
    'mei': _s('MEI', regime='nao_contribuinte', calculo='contador', base_legal='LC 123/2006, art. 18-A, com redação da LC 214/2025 (Anexo VII)',
              aviso='O MEI paga valor fixo no DAS-MEI: em 2027 e 2028, R$ 0,994 de CBS e R$ 0,006 de IBS por mês. Não precisa deste sistema.'),
}


def f(v, d=None):
    try:
        return float(v) if v is not None and v != '' and not isinstance(v, bool) else d
    except (TypeError, ValueError):
        return d


def c01(v):
    return min(1.0, max(0.0, v))


def info_segmento(d):
    """Resolve tributos.segmento no mapa. Devolve o dicionário do segmento (ou um genérico)."""
    tri = d.get('tributos') or {}
    k = str(tri.get('segmento') or '').strip()
    base = dict(SEGMENTOS.get(k) or _s(str((d.get('negocio') or {}).get('segmento') or 'Seu segmento')))
    base['chave'] = k if k in SEGMENTOS else ''
    # o JSON pode ajustar o cálculo e o crédito do cliente (ex.: restaurante que vende só pra PF)
    if tri.get('calculo') in CALCULOS:
        base['calculo'] = tri['calculo']
    if isinstance(tri.get('credito_cliente'), bool):
        base['credito_cliente'] = tri['credito_cliente']
    return base


# ------------------------------------------------------------------ cálculo (espelho do JS da página)
def calcular(d):
    """Modelo do Sistema da Reforma (fórmulas em references/estrutura-dados.md).
    P = o que o cliente paga no total. ICMS e ISS ficam fora da base da CBS e do IBS até 2032 (LC 214/2025, art. 12, § 2º, V).
    Hipótese conservadora: ICMS, ISS e IRPJ/CSLL do Presumido continuam na mesma % do total cobrado (com a CBS dentro);
    o alívio se eles não incidirem sobre a CBS é mostrado à parte, como ponto em disputa."""
    R = dict(REGRAS_PADRAO, **(d.get('regras') or {}))
    neg, fin, ven, com, tri = (d.get(k) or {} for k in ('negocio', 'financeiro', 'vendas', 'compras', 'tributos'))
    seg = info_segmento(d)
    regime = str(neg.get('regime_tributario') or '').lower()
    regime = regime if regime in REGIMES else 'presumido'
    F = max(0.0, f(fin.get('faturamento_mensal'), 0))
    m0 = f(fin.get('margem_liquida_pct'), 0) / 100
    L0 = F * m0
    red = c01(f(tri.get('reducao_pct'), seg['reducao']) / 100)
    tc = (f(R.get('aliquota_cbs'), 10.4) + f(R.get('aliquota_ibs'), 0.1)) / 100      # alíquota cheia (compras)
    t = tc * (1 - red)                                                                # alíquota das suas vendas
    isento = bool(seg.get('isento'))
    cred_cli_ok = bool(seg.get('credito_cliente', True))
    pf = c01(f(ven.get('pct_pf'), 100) / 100)
    pj = 1 - pf
    cl = ven.get('clientes_pj') or {}
    w = {k: max(0.0, f(cl.get(k), 0)) for k in TIPOS}
    sw = sum(w.values())
    w = {k: v / sw for k, v in w.items()} if sw > 0 else {k: 1 / 3 for k in TIPOS}
    c27 = max(0.0, f(com.get('creditaveis_2027_pct'), 0) / 100)
    c_hoje = c01(f(com.get('creditaveis_hoje_pct'), f(com.get('creditaveis_2027_pct'), 0)) / 100)
    fs = c01(f(com.get('de_fornecedor_simples_pct'), 0) / 100)
    cr_s = max(0.0, f(com.get('credito_fornecedor_simples_pct'), 0) / 100)
    sc = c01(f(com.get('icms_iss_nas_compras_pct'), 0) / 100)
    das = max(0.0, f(fin.get('pis_cofins_das_pct'), 0) / 100)
    opcao = ('regular' if str(tri.get('simples_opcao') or 'das').lower() == 'regular' else 'das') if regime == 'simples' else 'regular'
    s = 0.0 if regime == 'simples' else c01(f(fin.get('icms_iss_pct'), 0) / 100)
    irp = c01(f(fin.get('irpj_csll_pct'), 0) / 100) if regime == 'presumido' else 0.0
    irr = c01(f(fin.get('irpj_csll_pct'), R['irpj_csll_real_pct']) / 100) if regime == 'real' and L0 > 0 else 0.0
    I0 = R['pis_cofins_presumido'] / 100 * F if regime == 'presumido' else R['pis_cofins_real'] / 100 * F * (1 - c_hoje) if regime == 'real' else das * F
    cr_real_hoje = c01(f(ven.get('credito_cliente_real_hoje_pct'), R['pis_cofins_real']) / 100)
    cr0 = {'real': cr_real_hoje, 'presumido': 0.0, 'simples': 0.0}
    # custos que não mudam com o preço (volume igual): sai da DRE de hoje
    if regime == 'real':
        Kf = F * (1 - s) - I0 - (L0 / (1 - irr) if irr < 1 else L0)
    elif regime == 'presumido':
        Kf = F * (1 - s - irp) - I0 - L0
    else:
        Kf = F - I0 - L0
    dias = max(0.0, f(fin.get('prazo_recolhimento_dias'), 45))
    split = c01(f(ven.get('pct_recebido_split'), 80) / 100)
    fechado = c01(f(ven.get('contratos_preco_fechado_pct'), 0) / 100)
    calculavel = seg['calculo'] != 'contador'

    def caminho(op):
        out = {}
        for kc, _, mult_pad in CENARIOS:
            mult = f(((d.get('cenarios') or {}).get(kc) or {}).get('mult_credito'), mult_pad)
            C27 = min(F, c27 * mult * F)
            if op == 'das':
                k, b, I1, cr_cli, A = das, 0.0, das * F, das, 1 - das
                B, Kx = 0.0, Kf
            else:
                k = 0.0 if isento else t * (1 - s) / (1 + t)                    # débito de CBS + IBS por R$ de preço
                b = 0.0 if isento else C27 * (1 - fs) * tc * (1 - sc) / (1 + tc) + C27 * fs * cr_s
                I1 = k * F - b
                cr_cli = k if cred_cli_ok else 0.0
                if regime == 'real':
                    A, B, Kx = (1 - irr) * (1 - s - k), (1 - irr) * b, (1 - irr) * Kf
                elif regime == 'presumido':
                    A, B, Kx = 1 - s - irp - k, b, Kf
                else:
                    A, B, Kx = 1 - k, b, Kf
            delta = I1 - I0
            L1 = A * F + B - Kx
            Fm = (Kx - B) / (A - m0) if A - m0 > 1e-4 else None
            FL = (L0 + Kx - B) / A if A > 1e-4 else None
            cr1 = {'real': cr_cli, 'presumido': cr_cli, 'simples': 0.0}

            def cliente(p):
                h = sum(w[x] * (1 - cr0[x]) for x in TIPOS)
                n = sum(w[x] * (1 + p) * (1 - cr1[x]) for x in TIPOS)
                return (n / h - 1) * 100 if h else 0.0
            pM = Fm / F - 1 if Fm is not None and F else None
            pL = FL / F - 1 if FL is not None and F else None
            deb = das * F * pj if op == 'das' else k * F * pj
            alivio_icms = s * k * F if op != 'das' else 0.0      # se ICMS/ISS não incidirem sobre a CBS e o IBS (em disputa)
            alivio_ir = irp * k * F if op != 'das' else 0.0      # se a receita do Presumido for sem a CBS e o IBS (em disputa)
            out[kc] = {'mult': mult, 'compras_credito': C27, 'credito': b, 'debito': k * F, 'imposto_2027': I1, 'diferenca': delta,
                       'diferenca_pct_preco': delta / F * 100 if F else 0, 'lucro_2027': L1, 'margem_2027': L1 / F * 100 if F else 0,
                       'variacao_lucro': L1 - L0,
                       'preco_manter_margem_pct': pM * 100 if pM is not None else None, 'preco_manter_lucro_pct': pL * 100 if pL is not None else None,
                       'credito_cliente_pct_preco': cr_cli * 100, 'custo_cliente_mesmo_preco_pct': cliente(0),
                       'custo_cliente_preco_novo_pct': cliente(pM) if pM is not None else None,
                       'custo_cliente_preco_lucro_pct': cliente(pL) if pL is not None else None,
                       'por_tipo_preco_novo': {x: ((1 + (pM or 0)) * (1 - cr1[x]) / (1 - cr0[x]) - 1) * 100 for x in TIPOS},
                       'debito_b2b': deb, 'capital_split': deb * split * dias / 30, 'risco_contrato': max(0.0, delta) * fechado,
                       'alivio_icms_iss': alivio_icms, 'alivio_irpj_csll': alivio_ir, 'A': A, 'B': B, 'Kx': Kx}
        return out
    res = caminho(opcao)
    alt = caminho('regular' if opcao == 'das' else 'das') if regime == 'simples' else None
    return {'regras': R, 'segmento': seg, 'calculavel': calculavel, 'regime': regime, 'opcao_simples': opcao if regime == 'simples' else None,
            'aliquota_cheia': tc * 100, 'aliquota_total': (0.0 if isento else t * 100), 'reducao': red * 100, 'isento': isento,
            'icms_iss_pct': s * 100, 'irpj_csll_pct': (irp if regime == 'presumido' else irr) * 100,
            'faturamento': F, 'margem_hoje': m0 * 100, 'lucro_hoje': L0, 'imposto_hoje': I0, 'imposto_hoje_pct': I0 / F * 100 if F else 0,
            'custos_fixos': Kf, 'pct_pf': pf * 100, 'pct_pj': pj * 100, 'clientes_pj': w, 'cenarios': res, 'outra_opcao_simples': alt}


def quatro_cs(c, r):
    so_pf = c['pct_pj'] < 5
    carga = 'alto' if r['diferenca_pct_preco'] > 1 else 'medio' if r['diferenca_pct_preco'] > 0.2 else 'baixo'
    credito = 'baixo' if so_pf else 'alto' if (c['opcao_simples'] == 'das' and c['pct_pj'] >= 30) or c['pct_pj'] >= 50 else 'medio' if c['pct_pj'] >= 20 else 'baixo'
    contrato = 'baixo' if r['risco_contrato'] <= 0.5 else 'alto' if c['lucro_hoje'] > 0 and r['risco_contrato'] / c['lucro_hoje'] > 0.05 else 'medio'
    caixa = 'alto' if c['lucro_hoje'] > 0 and r['capital_split'] / c['lucro_hoje'] > 0.5 else 'medio' if r['capital_split'] > 0.5 else 'baixo'
    ordem = ['carga', 'credito', 'contrato', 'caixa']        # ordem fixa do framework, igual em todo painel
    comeco = 'carga' if so_pf else 'credito'                  # o cartão destacado ("comece por aqui")
    return so_pf, {'carga': carga, 'credito': credito, 'contrato': contrato, 'caixa': caixa}, ordem, comeco


# ------------------------------------------------------------------ formatação
def brl(v):
    return ('-' if v < -0.5 else '') + 'R$ ' + f'{abs(round(v)):,}'.replace(',', '.')


def pc(v, casas=1, mais=False):
    if v is None:
        return 'sem dado'
    s = f'{v:.{casas}f}%'.replace('.', ',')
    return ('+' if mais and v > 0.05 else '') + s


def textos(o, caminho=''):
    if isinstance(o, str):
        yield caminho, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from textos(v, f'{caminho}.{k}' if caminho else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from textos(v, f'{caminho}[{i}]')


SEM_ACENTO = re.compile(r'\b(Nao|nao|Voce|voce|Negocio|negocio|Acao|acao|Acoes|acoes|Servico|servico|Preco|preco|Clausula|clausula|Credito|credito|Contribuicao|contribuicao|Aliquota|aliquota|Tributaria|tributaria|Reducao|reducao|Opcao|opcao|Margem liquida)\b')
PARA = re.compile(r'\b(para o|para a|para os|para as)\b', re.I)


# ------------------------------------------------------------------ validação
def validar(d):
    erros, avisos = [], []
    neg, fin, ven, com, tri, est, t = (d.get(k) for k in ('negocio', 'financeiro', 'vendas', 'compras', 'tributos', 'estrategia', 'textos'))
    if not isinstance(neg, dict) or not neg.get('nome'):
        erros.append('negocio.nome é obrigatório.')
    elif str(neg.get('regime_tributario') or '').lower() not in REGIMES:
        erros.append(f'negocio.regime_tributario precisa ser um de {REGIMES}.')
    if not isinstance(fin, dict) or (f(fin.get('faturamento_mensal'), 0) or 0) <= 0:
        erros.append('financeiro.faturamento_mensal é obrigatório e maior que zero.')
    else:
        m = f(fin.get('margem_liquida_pct'))
        if m is None:
            erros.append('financeiro.margem_liquida_pct é obrigatório (se o dono não souber, estime pela faixa do segmento e ponha em "estimados").')
        elif m < -50 or m > 80:
            avisos.append(f'financeiro.margem_liquida_pct = {m}: fora do comum. Confira.')
        if neg and str(neg.get('regime_tributario') or '').lower() == 'simples' and f(fin.get('pis_cofins_das_pct')) is None:
            erros.append('Simples: financeiro.pis_cofins_das_pct é obrigatório (parte do DAS que é PIS e Cofins, em % do faturamento).')
    if not isinstance(ven, dict) or f(ven.get('pct_pf')) is None:
        erros.append('vendas.pct_pf é obrigatório (0 a 100).')
    else:
        pf = f(ven.get('pct_pf'))
        if pf < 0 or pf > 100:
            erros.append('vendas.pct_pf precisa estar entre 0 e 100.')
        cl = ven.get('clientes_pj') or {}
        if pf < 100:
            soma = sum(f(cl.get(k), 0) for k in TIPOS)
            if soma <= 0:
                avisos.append('vendas.clientes_pj vazio: o sistema divide 1/3 Real, 1/3 Presumido, 1/3 Simples. Pergunte ou estime.')
            elif abs(soma - 100) > 0.5:
                avisos.append(f'vendas.clientes_pj soma {soma:.0f}%. O sistema lê como proporção, mas o ideal é somar 100.')
    if not isinstance(com, dict) or f(com.get('creditaveis_2027_pct')) is None:
        erros.append('compras.creditaveis_2027_pct é obrigatório (% do faturamento em compras que geram crédito de CBS).')
    elif f(com.get('creditaveis_2027_pct')) > 95:
        avisos.append('compras.creditaveis_2027_pct acima de 95% do faturamento. Confira.')
    if not isinstance(tri, dict):
        tri = {}
    seg_k = str(tri.get('segmento') or '')
    if not seg_k:
        erros.append(f'tributos.segmento é obrigatório: é ele que define a redução de alíquota. Use uma chave de references/segmentos.md: {", ".join(SEGMENTOS)}.')
    elif seg_k not in SEGMENTOS:
        erros.append(f'tributos.segmento = "{seg_k}" não existe no mapa. Use uma de: {", ".join(SEGMENTOS)}.')
    else:
        sg = SEGMENTOS[seg_k]
        red = f(tri.get('reducao_pct'), sg['reducao'])
        if red not in REDUCOES:
            avisos.append(f'tributos.reducao_pct = {tri.get("reducao_pct")}: a LC 214/2025 trabalha com {REDUCOES}. Confira o enquadramento.')
        elif red != sg['reducao']:
            avisos.append(f'tributos.reducao_pct = {red:.0f}, mas o padrão do segmento "{sg["nome"]}" é {sg["reducao"]}. Explique o porquê nas premissas.')
        if sg['calculo'] == 'contador' and tri.get('calculo') != 'aproximado':
            avisos.append(f'Segmento "{sg["nome"]}" tem regime específico que o sistema não calcula com segurança: a página mostra o aviso pro contador no lugar dos números. {sg["aviso"]}')
        elif sg['calculo'] == 'aproximado':
            avisos.append(f'Segmento "{sg["nome"]}": regime específico estimado de forma aproximada. Diga isso ao dono. {sg["aviso"]}')
    if tri.get('calculo') and tri.get('calculo') not in CALCULOS:
        erros.append(f'tributos.calculo precisa ser um de {CALCULOS}.')
    if tri.get('simples_opcao') and str(tri.get('simples_opcao')).lower() not in ('das', 'regular'):
        erros.append('tributos.simples_opcao precisa ser "das" ou "regular".')
    reg = str((neg or {}).get('regime_tributario') or '').lower()
    if isinstance(fin, dict) and reg in ('presumido', 'real'):
        if f(fin.get('icms_iss_pct')) is None:
            avisos.append('financeiro.icms_iss_pct vazio: o sistema usa 0. ICMS (comércio, indústria) e ISS (serviço) mudam a base da CBS e o preço de 2027. Pegue da DRE ou estime e marque em "estimados".')
        if reg == 'real' and f(fin.get('irpj_csll_pct')) is not None and f(fin.get('irpj_csll_pct')) < 15:
            avisos.append('financeiro.irpj_csll_pct < 15 no Lucro Real: aqui o campo é % do LUCRO (padrão 34), não do faturamento. Confira.')
        if reg == 'presumido' and f(fin.get('irpj_csll_pct')) is None:
            avisos.append('financeiro.irpj_csll_pct vazio: no Presumido o IRPJ e a CSLL andam com o faturamento. Sem ele, o preço pra manter a margem sai subestimado.')
    if not (isinstance(t, dict) and t.get('recomendacao_base')):
        avisos.append('textos.recomendacao_base vazio: a página usa o texto padrão (recomendação base, validar com o contador, perfil de risco).')
    if not isinstance(est, dict) or not est.get('resumo_em_uma_frase'):
        erros.append('estrategia.resumo_em_uma_frase é obrigatório.')
    if not isinstance(t, dict):
        t = {}
    for k in ('diagnostico', 'riscos', 'perguntas_contador', 'pontos_a_confirmar', 'premissas', 'fontes'):
        if not t.get(k):
            avisos.append(f'textos.{k} vazio.')
    if len(t.get('perguntas_contador') or []) and len(t['perguntas_contador']) < 5:
        avisos.append('textos.perguntas_contador: menos de 5 perguntas.')
    if not t.get('clausula_reequilibrio'):
        erros.append('textos.clausula_reequilibrio é obrigatório (rascunho da cláusula de reequilíbrio tributário).')
    for k in ('carga', 'credito', 'contrato', 'caixa'):
        if not (t.get('cs') or {}).get(k):
            avisos.append(f'textos.cs.{k} vazio: escreva o que fazer nesse C.')
    p = t.get('plano') or {}
    for k in ('agora', 'proximos_90_dias', 'antes_de_cada_fase'):
        if not p.get(k):
            erros.append(f'textos.plano.{k} vazio. O plano tem 3 blocos obrigatórios.')
    for r in t.get('riscos') or []:
        if r.get('nivel') not in NIVEIS:
            erros.append(f'textos.riscos: nível "{r.get("nivel")}" inválido. Use {NIVEIS}.')
    for cam, s in textos(d):
        if cam.endswith(('.url', 'atividade', 'regime_tributario', 'simples_opcao', 'segmento', 'calculo')) or cam.startswith(('estimados', 'regras')):
            continue
        if '—' in s:
            erros.append(f'{cam}: tem travessão (—). Troque por vírgula, dois-pontos ou ponto.')
        if SEM_ACENTO.search(s):
            avisos.append(f'{cam}: parece ter palavra sem acento ("{SEM_ACENTO.search(s).group(0)}").')
        if PARA.search(s) and not cam.startswith(('textos.clausula', 'textos.fontes', 'fontes')):
            avisos.append(f'{cam}: "{PARA.search(s).group(0)}" no texto. O Manual de Donos escreve "pra/pro".')
    for e in d.get('estimados') or []:
        if not isinstance(e, str) or '.' not in e:
            avisos.append(f'estimados: "{e}" não parece um caminho (ex.: financeiro.margem_liquida_pct).')
    erros += formato_fixo(d)
    return erros, avisos


def pegar(d, caminho):
    o = d
    for k in caminho.split('.'):
        o = o.get(k) if isinstance(o, dict) else None
    return o


def tamanho(item):
    if isinstance(item, str):
        return len(item)
    if isinstance(item, dict):
        return sum(len(str(v)) for k, v in item.items() if k not in ('url', 'nivel', 'data'))
    return len(str(item))


def formato_fixo(d):
    """O painel tem o mesmo desenho pra todo dono: toda seção aparece, com quantidade e tamanho de texto dentro da faixa."""
    erros = []
    for cam, (mn, mx, mxc) in LIMITES_LISTA.items():
        v = pegar(d, cam)
        if not isinstance(v, list) or not (mn <= len(v) <= mx):
            erros.append(f'FORMATO: {cam} precisa ter de {mn} a {mx} itens (tem {len(v) if isinstance(v, list) else 0}). Toda seção do painel aparece pra todo dono.')
            continue
        for i, it in enumerate(v):
            if tamanho(it) > mxc:
                erros.append(f'FORMATO: {cam}[{i}] tem {tamanho(it)} caracteres; o máximo é {mxc}. Encurte.')
    for cam, (mn, mx) in LIMITES_TEXTO.items():
        v = pegar(d, cam)
        n = len(v.strip()) if isinstance(v, str) else 0
        if not (mn <= n <= mx):
            erros.append(f'FORMATO: {cam} precisa ter de {mn} a {mx} caracteres (tem {n}).')
    for i, r in enumerate(pegar(d, 'textos.riscos') or []):
        if not (isinstance(r, dict) and r.get('titulo') and r.get('texto')):
            erros.append(f'FORMATO: textos.riscos[{i}] precisa de nivel, titulo e texto.')
    niveis = {r.get('nivel') for r in (pegar(d, 'textos.riscos') or []) if isinstance(r, dict)}
    if niveis and not ({'critico', 'alto'} & niveis and 'oportunidade' in niveis):
        erros.append('FORMATO: textos.riscos precisa de pelo menos 1 crítico ou alto e 1 oportunidade.')
    for b in ('agora', 'proximos_90_dias', 'antes_de_cada_fase'):
        for i, it in enumerate(pegar(d, f'textos.plano.{b}') or []):
            if not (isinstance(it, dict) and it.get('acao') and it.get('quem') and it.get('quando')):
                erros.append(f'FORMATO: textos.plano.{b}[{i}] precisa de acao, quem e quando.')
    for i, ft in enumerate(pegar(d, 'textos.fontes') or []):
        if not (isinstance(ft, dict) and ft.get('titulo') and ft.get('data')):
            erros.append(f'FORMATO: textos.fontes[{i}] precisa de titulo, url e data.')
    extras = set(d) - {'versao', 'geradoEm', 'negocio', 'financeiro', 'vendas', 'compras', 'tributos', 'cenarios', 'estimados',
                       'estrategia', 'textos', 'regras', 'linha_do_tempo'}
    if extras:
        erros.append(f'FORMATO: campos que o painel não conhece: {sorted(extras)}. Não invente bloco novo: use os da references/estrutura-dados.md.')
    return erros


def normalizar(d):
    """Deixa a ordem dos itens igual em todo painel: riscos do mais grave pra oportunidade."""
    t = d.get('textos') or {}
    if isinstance(t.get('riscos'), list):
        t['riscos'] = sorted(t['riscos'], key=lambda r: NIVEIS.index(r.get('nivel')) if r.get('nivel') in NIVEIS else 9)
    return d


def conferencia(d, c):
    L = []
    nomes = {'simples': 'Simples Nacional', 'presumido': 'Lucro Presumido', 'real': 'Lucro Real'}
    sg = c['segmento']
    L.append(f"Negócio: {d['negocio']['nome']} · {nomes[c['regime']]}" + (f" ({'fica no DAS' if c['opcao_simples'] == 'das' else 'IBS e CBS por fora'})" if c['opcao_simples'] else '')
             + f" · faturamento {brl(c['faturamento'])}/mês · margem {pc(c['margem_hoje'])} · lucro {brl(c['lucro_hoje'])}/mês")
    L.append(f"Segmento: {sg['nome']} · {sg['base_legal'] or 'regra geral'} · redução {pc(c['reducao'], 0)} · cálculo: {sg['calculo']}")
    if sg.get('aviso'):
        L.append(f"  Atenção: {sg['aviso']}")
    if not c['calculavel']:
        L.append('')
        L.append('>>> REGIME ESPECÍFICO: O SISTEMA NÃO CALCULA COM SEGURANÇA. A página mostra o aviso pro contador no lugar dos números.')
        L.append('>>> Não escreva números de impacto no texto. Monte o plano, as perguntas pro contador e a cláusula.')
        return '\n'.join(L)
    L.append(f"Vendas: {pc(c['pct_pf'], 0)} pessoa física, {pc(c['pct_pj'], 0)} empresa · alíquota 2027 nas suas vendas (CBS + IBS teste): {pc(c['aliquota_total'], 2)}"
             + (f" (cheia {pc(c['aliquota_cheia'], 2)} com redução de {pc(c['reducao'], 0)})" if c['reducao'] else '') + (' · ISENTO' if c['isento'] else ''))
    L.append(f"Imposto sobre a venda hoje (PIS e Cofins): {brl(c['imposto_hoje'])}/mês = {pc(c['imposto_hoje_pct'], 2)} do faturamento"
             + (f" · ICMS/ISS {pc(c['icms_iss_pct'], 2)} (fica fora da base da CBS)" if c['icms_iss_pct'] else '')
             + (f" · IRPJ/CSLL {pc(c['irpj_csll_pct'], 2)} {'do faturamento' if c['regime'] == 'presumido' else 'do lucro'}" if c['irpj_csll_pct'] else ''))
    L.append('')
    L.append('| Cenário | Imposto 2027/mês (Δ) | Impacto no preço | Margem no mesmo preço | Preço p/ manter margem | Preço p/ manter lucro R$ | Custo do cliente PJ (preço novo) |')
    L.append('|---|---|---|---|---|---|---|')
    for k, nome, _ in CENARIOS:
        r = c['cenarios'][k]
        cli = 'só PF' if c['pct_pj'] < 5 else pc(r['custo_cliente_preco_novo_pct'], 1, True)
        L.append(f"| {nome}{' **(base)**' if k == 'base' else ''} | {brl(r['imposto_2027'])} ({'+' if r['diferenca'] > 0.5 else ''}{brl(r['diferenca'])}) | {pc(r['diferenca_pct_preco'], 1, True)} | {pc(c['margem_hoje'])} → {pc(r['margem_2027'])} | {pc(r['preco_manter_margem_pct'], 1, True)} | {pc(r['preco_manter_lucro_pct'], 1, True)} | {cli} |")
    b = c['cenarios']['base']
    so_pf, peso, ordem, comeco = quatro_cs(c, b)
    L.append('')
    L.append('Os 4 Cs (base), na ordem fixa do painel: ' + ' · '.join(f"{k} = {peso[k]}" for k in ordem) + f'  [comece por: {comeco}]' + ('  [vende só pra PF: Carga e Caixa]' if so_pf else '  [vende pra empresa: Crédito primeiro]'))
    L.append(f"Débito de CBS e IBS (base): {brl(b['debito'])}/mês · crédito das compras: {brl(b['credito'])}/mês · lucro {brl(c['lucro_hoje'])} → {brl(b['lucro_2027'])} ({'+' if b['variacao_lucro'] > 0.5 else ''}{brl(b['variacao_lucro'])})")
    L.append(f"Crédito que o cliente PJ recupera: {pc(b['credito_cliente_pct_preco'], 2)} do preço")
    if not so_pf:
        L.append('Custo líquido do cliente por tipo, com o preço de manter a margem: ' + ' · '.join(f"{x} {pc(v, 1, True)}" for x, v in b['por_tipo_preco_novo'].items())
                 + f" · média com o preço de manter o lucro: {pc(b['custo_cliente_preco_lucro_pct'], 1, True)}")
    L.append(f"Contrato: margem em risco {brl(b['risco_contrato'])}/mês · Caixa: capital de giro no split payment {brl(b['capital_split'])}")
    if b['alivio_icms_iss'] > 0.5 or b['alivio_irpj_csll'] > 0.5:
        L.append(f"Em disputa (não entra na conta): se ICMS/ISS não incidirem sobre a CBS, alívio de {brl(b['alivio_icms_iss'])}/mês; "
                 f"se a receita do Presumido for sem a CBS, alívio de {brl(b['alivio_irpj_csll'])}/mês de IRPJ e CSLL.")
    if c['outra_opcao_simples']:
        a = c['outra_opcao_simples']['base']
        L.append(f"Simples, a outra escolha ({'regime regular' if c['opcao_simples'] == 'das' else 'DAS'}): imposto {brl(a['imposto_2027'])}/mês, margem {pc(a['margem_2027'])}, crédito do cliente {pc(a['credito_cliente_pct_preco'], 2)} do preço.")
    return '\n'.join(L)


def esqueleto(html):
    """O painel sem os dados do negócio: é ele que precisa ser idêntico em todo dono."""
    i = html.find(ABRE_DADOS)
    if i < 0:
        return None
    i += len(ABRE_DADOS)
    j = html.find('</script>', i)
    h = html[:i] + html[j:]
    h = re.sub(r'<title>[^<]*</title>', '<title>Sistema da Reforma</title>', h, count=1)
    h = re.sub(r'(<meta name="sistema-reforma-layout" content=")[^"]*(">)', r'\g<1>__LAYOUT__\g<2>', h, count=1)
    return h


def digital(html):
    e = esqueleto(html)
    return hashlib.sha256(e.encode('utf-8')).hexdigest()[:16] if e is not None else None


def conferir_template():
    dg = digital(TEMPLATE.read_text(encoding='utf-8'))
    if dg != LAYOUT_DIGITAL:
        raise SystemExit('ERRO: o template do painel (assets/template-sistema-reforma.html) foi alterado ou está incompleto '
                         f'(digital {dg}, esperado {LAYOUT_DIGITAL}). O painel tem de sair igual pra todo dono: '
                         'reinstale a skill do Manual de Donos. Não monte o painel à mão nem edite o template.')
    return dg


def conferir_painel(caminho):
    html = pathlib.Path(caminho).read_text(encoding='utf-8')
    dg = digital(html)
    i = html.find(ABRE_DADOS)
    j = html.find('</script>', i)
    ok_dados = False
    if i >= 0:
        try:
            dd = json.loads(html[i + len(ABRE_DADOS):j])
            ok_dados = bool(dd.get('negocio', {}).get('nome')) and not formato_fixo({k: v for k, v in dd.items()})
        except Exception:
            ok_dados = False
    ok = dg == LAYOUT_DIGITAL and ok_dados and html.lstrip().lower().startswith('<!doctype html>')
    return ok, dg, ok_dados


def montar(d, template):
    html = template.read_text(encoding='utf-8')
    i = html.find(ABRE_DADOS)
    if i < 0:
        raise SystemExit('ERRO: o template não tem o bloco de dados.')
    i = html.find('>', i) + 1
    j = html.find('</script>', i)
    d = json.loads(json.dumps(d))
    tri = d.setdefault('tributos', {})
    seg = info_segmento(d)
    tri['segmento_info'] = seg                       # a página lê nome, regime, cálculo, crédito do cliente e aviso daqui
    if tri.get('reducao_pct') is None:
        tri['reducao_pct'] = seg['reducao']
    dados = json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    html = html[:i] + dados + html[j:]
    nome = str(d['negocio']['nome']).replace('<', '').replace('&', 'e')
    html = html.replace('<title>Sistema da Reforma</title>', f'<title>Sistema da Reforma · {nome}</title>', 1)
    return html.replace('content="__LAYOUT__"', f'content="{LAYOUT_VERSAO} · {LAYOUT_DIGITAL[:8]}"', 1)


def slug(s):
    s = unicodedata.normalize('NFD', str(s)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'negocio'


def main():
    ap = argparse.ArgumentParser(description='Monta o Sistema da Reforma')
    ap.add_argument('entrada', nargs='?')
    ap.add_argument('--saida', default='.')
    ap.add_argument('--so-validar', action='store_true')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--exemplo', action='store_true')
    ap.add_argument('--conferir', metavar='PAINEL_HTML')
    ap.add_argument('--digital', action='store_true', help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.digital:
        print(digital(TEMPLATE.read_text(encoding='utf-8')))
        return
    if a.conferir:
        ok, dg, ok_dados = conferir_painel(a.conferir)
        if ok:
            print(f'PAINEL OK: layout oficial {LAYOUT_VERSAO} ({dg[:8]}), dados completos. Entregue este arquivo sem mudar nada.')
            return
        print('PAINEL ALTERADO: ' + ('o layout não é o oficial (HTML, CSS ou script mudaram). ' if dg != LAYOUT_DIGITAL else '')
              + ('' if ok_dados else 'os dados estão incompletos ou fora do formato. ')
              + 'Gere de novo com o script, a partir do JSON. Não conserte o HTML à mão.')
        sys.exit(1)
    if a.exemplo:
        ex = AQUI.parent / 'assets' / 'exemplos' / 'ia-de-donos.json'
        print(ex.read_text(encoding='utf-8'))
        return
    if not a.entrada:
        ap.error('informe o arquivo JSON')
    d = json.loads(pathlib.Path(a.entrada).read_text(encoding='utf-8'))
    d.setdefault('versao', 1)
    d.setdefault('geradoEm', datetime.datetime.now().astimezone().isoformat(timespec='seconds'))
    conferir_template()
    erros, avisos = validar(d)
    for x in avisos:
        print('AVISO:', x)
    for x in erros:
        print('ERRO:', x)
    if erros:
        sys.exit(1)
    d = normalizar(d)
    c = calcular(d)
    print(conferencia(d, c))
    if a.json:
        print(json.dumps(c, ensure_ascii=False, indent=1, default=float))
    if a.so_validar:
        return
    out = pathlib.Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)
    html = montar(d, TEMPLATE)
    base = out / f"sistema-reforma-{slug(d['negocio']['nome'])}"
    arq = base.with_suffix('.html')
    arq.write_text(html, encoding='utf-8')
    ok, dg, _ = conferir_painel(arq)
    if not ok:
        print('ERRO: o painel gerado não passou na conferência do layout. Não entregue.')
        sys.exit(1)
    print(f'\nPAINEL OK: {arq}')
    print(f'Layout oficial {LAYOUT_VERSAO} ({dg[:8]}). Entregue ESTE arquivo, sem abrir pra editar e sem recopiar o HTML.')


if __name__ == '__main__':
    main()
