#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema da 6x1 · Manual de Donos
Valida o JSON do negócio, faz a conta (as mesmas fórmulas da página) e monta o sistema.

Uso:
  python3 montar_sistema.py dados.json                  -> gera sistema-6x1-<negocio>.html e .pagina.html na pasta atual
  python3 montar_sistema.py dados.json --saida pasta/   -> gera na pasta indicada
  python3 montar_sistema.py dados.json --so-validar     -> só confere e mostra a conta, não gera arquivo
  python3 montar_sistema.py dados.json --json           -> imprime também os números calculados em JSON
  python3 montar_sistema.py --exemplo > dados.json      -> JSON de exemplo para preencher

Gera dois arquivos com o mesmo sistema:
  <nome>.html          documento completo (abrir no navegador ou entregar como arquivo)
  <nome>.pagina.html   só o conteúdo, sem doctype/html/head/body (para a ferramenta Artifact)
Sai com código 1 se houver ERRO. AVISOS não impedem a geração: leia e decida.
Fórmulas: references/calculos.md. Estrutura do JSON: references/estrutura-dados.md.
"""
import argparse, datetime, json, math, pathlib, re, sys, unicodedata

AQUI = pathlib.Path(__file__).resolve().parent
TEMPLATE = AQUI.parent / 'assets' / 'template-sistema-6x1.html'

DIVISOR = {44: 220, 42: 210, 40: 200}
FATOR = {'simples': 1.35, 'mei': 1.35, 'presumido': 1.75, 'real': 1.75}
ADICIONAL_HE = 0.5
SEMANAS_MES = 4.345
DEGRAUS = ('hora_morta', 'escala', 'ferramenta', 'contratar')
FERRAMENTAS = ('parcial', 'intermitente', 'hora_extra', 'ia')
ESCALAS = ('6x1', '5x2', '5x2-dsr8', '12x36', 'parcial')
NIVEIS = ('critico', 'alto', 'moderado', 'oportunidade')
CEN_NOMES = {'absorver': 'Absorver tudo', 'hora_extra': 'Cobrir tudo com hora extra', 'parcial': 'Cobrir tudo com tempo parcial',
             'contratar': 'Contratar jornada inteira', 'escada': 'Caminho recomendado (escada)'}


def f(v, d=0.0):
    try:
        return float(v) if v is not None and v != '' and not isinstance(v, bool) else d
    except (TypeError, ValueError):
        return d


# ------------------------------------------------------------------ cálculo (espelho do JS da página)
def grupos(eq):
    out = []
    for i, g in enumerate(eq.get('grupos') or []):
        out.append({'id': g.get('id') or f'g{i}', 'nome': str(g.get('nome') or f'Grupo {i+1}'), 'n': f(g.get('n')),
                    'sal': f(g.get('salario_medio')), 'h': f(g.get('horas_semanais_atuais'), 44) or 44,
                    'escala': str(g.get('escala_atual') or '6x1').lower(), 'ncom': f(g.get('comissionistas')),
                    'com': f(g.get('comissao_media_mensal')), 'he': f(g.get('horas_extras_mes'))})
    return out


REGRAS_DSR = ('portaria', 'dobrado')


def dsr_dias(escala, hoje, regra='portaria'):
    # Hoje: so o domingo e repouso remunerado (26 dias trabalhados, 4 de repouso), salvo quem ja paga 8 dias.
    # Com a EC 141: Portaria MTE 2.041/2026 (23/11/2026) manda pagar as 2 folgas da semana, juntas, pelo valor
    # de 1 dia de trabalho -> 22 dias trabalhados e 4 "dias pagos" de repouso. 'dobrado' e o cenario de risco
    # (cada folga valendo 1 dia, 22/8), caso a portaria caia.
    if hoje:
        return (22, 8) if escala.endswith('dsr8') else (26, 4)
    return (22, 8) if regra == 'dobrado' else (22, 4)


def escada_da_fase(est, fase):
    e = est.get('escada') or {}
    if '42' in e or '40' in e:
        e = e.get(str(fase)) or e.get('42') or e.get('40') or {}
    out, soma = {}, 0.0
    for k in DEGRAUS:
        it = dict(e.get(k) or {})
        it['pct'] = max(0.0, f(it.get('pct')))
        out[k] = it
        soma += it['pct']
    if soma <= 0:
        for k in DEGRAUS:
            out[k]['pct'] = 0.0
        out['contratar']['pct'] = 100.0
        soma = 100.0
    for k in DEGRAUS:
        out[k]['share'] = out[k]['pct'] / soma
    if out['ferramenta'].get('tipo') not in FERRAMENTAS:
        out['ferramenta']['tipo'] = 'parcial'
    return out


def calcular(d):
    neg, fin, est = d.get('negocio') or {}, d.get('financeiro') or {}, d.get('estrategia') or {}
    regime = str(neg.get('regime_tributario') or 'simples').lower()
    fator = f(fin.get('fator_encargos')) or FATOR.get(regime, 1.5)
    fat = f(fin.get('faturamento_mensal'))
    margem = f(fin.get('margem_liquida_pct')) / 100
    lucro_hoje = fat * margem
    regra_dsr = 'dobrado' if str(fin.get('regra_dsr') or '').lower() == 'dobrado' else 'portaria'
    G = grupos(d.get('equipe') or {})
    n_tot = sum(g['n'] for g in G)
    sal_med = sum(g['n'] * g['sal'] for g in G) / n_tot if n_tot else 0
    fases = {}
    for chave, alvo in (('hoje', None), ('42', 42), ('40', 40)):
        hoje = alvo is None
        T = dict(gap=0, folha=0, com=0, dsr=0, he_hoje=0, he_gap=0, parcial=0, pessoas=0, vh=0, sal_gap=0)
        por = []
        for g in G:
            hN = g['h'] if hoje else min(g['h'], alvo)
            div = DIVISOR.get(int(hN), round(hN * 5)) if hN == int(hN) else round(hN * 5)
            vh = g['sal'] / div if div else 0
            trab, desc = dsr_dias(g['escala'], hoje, regra_dsr)
            reflexo = desc / trab
            gap = g['n'] * (g['h'] - hN)
            gap_mes = gap * SEMANAS_MES
            dsr = g['ncom'] * g['com'] / trab * desc
            com = (g['ncom'] * g['com'] + dsr) * fator
            he_hoje = g['he'] * vh * (1 + ADICIONAL_HE) * (1 + reflexo) * fator
            he_gap = gap_mes * vh * (1 + ADICIONAL_HE) * (1 + reflexo) * fator
            pessoas = gap / hN if hN else 0
            parcial = pessoas * g['sal'] * fator
            T['gap'] += gap; T['folha'] += g['n'] * g['sal'] * fator; T['com'] += com; T['dsr'] += dsr
            T['he_hoje'] += he_hoje; T['he_gap'] += he_gap; T['parcial'] += parcial; T['pessoas'] += pessoas
            T['vh'] += vh * g['n']; T['sal_gap'] += g['sal'] * gap
            por.append({'nome': g['nome'], 'n': g['n'], 'h': g['h'], 'hN': hN, 'vh': vh, 'gap': gap, 'pessoas': pessoas, 'dsr': dsr})
        base = T['folha'] + T['com'] + T['he_hoje']
        sal_contr = T['sal_gap'] / T['gap'] if T['gap'] > 0 else sal_med
        cab = math.ceil(T['pessoas'] - 1e-9) if T['pessoas'] > 1e-9 else 0
        F = {'base': base, 'gap': T['gap'], 'pessoas': T['pessoas'], 'vh': T['vh'] / n_tot if n_tot else 0, 'dsr': T['dsr'],
             'he_gap': T['he_gap'], 'parcial': T['parcial'], 'sal_contr': sal_contr, 'cabecas': cab, 'grupos': por,
             'cen': {'absorver': base, 'hora_extra': base + T['he_gap'], 'parcial': base + T['parcial'], 'contratar': base + cab * sal_contr * fator}}
        if not hoje:
            E = escada_da_fase(est, alvo)
            ft = E['ferramenta']['tipo']
            cF = 0.0
            if E['ferramenta']['share'] > 0:
                cF = E['ferramenta']['share'] * T['he_gap'] if ft == 'hora_extra' else f(E['ferramenta'].get('custo_mensal')) if ft == 'ia' else E['ferramenta']['share'] * T['parcial']
            pc = math.ceil(E['contratar']['share'] * T['pessoas'] - 1e-9) if E['contratar']['share'] > 0 else 0
            cC = pc * sal_contr * fator
            F['escada'] = {'E': E, 'horas': {k: E[k]['share'] * T['gap'] for k in DEGRAUS},
                           'custo': {'hora_morta': 0, 'escala': 0, 'ferramenta': cF, 'contratar': cC}, 'pessoas_contratar': pc}
            F['cen']['escada'] = base + cF + cC
        fases[chave] = F
    ref = fases['hoje']['base']
    for k in ('42', '40'):
        F = fases[k]
        F['res'] = {}
        for c, custo in F['cen'].items():
            delta = custo - ref
            lucro = lucro_hoje - delta
            F['res'][c] = {'custo': custo, 'delta': delta, 'delta_pct': delta / ref * 100 if ref else 0, 'lucro': lucro,
                           'margem': lucro / fat * 100 if fat else 0, 'repasse': delta / fat * 100 if fat else 0}
    fora = sum(f(x.get('n')) for x in (d.get('equipe') or {}).get('fora_da_regra') or [] if x.get('tem_2_folgas'))
    return {'fator': fator, 'regime': regime, 'fat': fat, 'lucro_hoje': lucro_hoje, 'margem_hoje': margem * 100, 'n_clt': n_tot,
            'fora_folgas': fora, 'comissionistas': sum(g['ncom'] for g in G), 'folha_hoje': ref, 'fases': fases}


# ------------------------------------------------------------------ escala
def _min(t):
    m = re.match(r'^(\d{1,2})(?:[:h](\d{2}))?$', str(t).strip())
    return int(m.group(1)) * 60 + int(m.group(2) or 0) if m else None


DIAS_SEMANA = ('seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom')


def _extremos(txt):
    """(início, fim) em minutos de um turno, ou None se for folga ou estiver fora do formato."""
    s = str(txt or '').strip().lower()
    if not s or 'folga' in s or s in ('-', 'off'):
        return None
    p = [x for x in re.split(r'\s*(?:-|–|às|as|a)\s*', s) if x]
    if len(p) < 2 or _min(p[0]) is None or _min(p[1]) is None:
        return None
    return (_min(p[0]), _min(p[1]))


def turno(txt, intervalo=None):
    s = str(txt or '').strip().lower()
    if not s or 'folga' in s or s in ('-', 'off'):
        return None
    p = [x for x in re.split(r'\s*(?:-|–|às|as|a)\s*', s) if x]
    if len(p) < 2 or _min(p[0]) is None or _min(p[1]) is None:
        raise ValueError(f'turno "{txt}" não está no formato 09:00-18:00')
    bruto = (_min(p[1]) - _min(p[0])) % 1440
    intv = intervalo if intervalo is not None else (60 if bruto > 360 else 15 if bruto > 240 else 0)
    return max(0, bruto - intv) / 60


# ------------------------------------------------------------------ formatação
def brl(v):
    return ('-' if v < 0 else '') + 'R$ ' + f'{abs(round(v)):,}'.replace(',', '.')


def pc(v, casas=1):
    return f'{v:.{casas}f}%'.replace('.', ',')


def textos(o, caminho=''):
    if isinstance(o, str):
        yield caminho, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from textos(v, f'{caminho}.{k}' if caminho else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from textos(v, f'{caminho}[{i}]')


SEM_ACENTO = re.compile(r'\b(Nao|nao|Voce|voce|Negocio|negocio|Ate|Acao|acao|Acoes|acoes|Servico|servico|Comissao|comissao|Funcao|funcao|Escala recomendada sem|Reducao|reducao|Preco|preco|Horario|horario|Salario|salario|Sabado|sabado|Domingo e|Convencao|convencao)\b')


# ------------------------------------------------------------------ validação
def validar(d):
    erros, avisos = [], []
    neg, eq, fin, est = d.get('negocio'), d.get('equipe'), d.get('financeiro'), d.get('estrategia')
    if not isinstance(neg, dict) or not neg.get('nome'):
        erros.append('negocio.nome é obrigatório.')
    else:
        r = str(neg.get('regime_tributario') or '').lower()
        if r not in FATOR:
            avisos.append(f'negocio.regime_tributario "{r}" não reconhecido: o fator de encargos cai para 1,5. Use simples, presumido, real ou mei.')
    if not isinstance(eq, dict) or not eq.get('grupos'):
        erros.append('equipe.grupos precisa ter pelo menos 1 grupo com jornada controlada.')
    else:
        ids = set()
        for i, g in enumerate(eq['grupos']):
            c = f'equipe.grupos[{i}]'
            for k in ('nome', 'n', 'salario_medio', 'horas_semanais_atuais', 'escala_atual'):
                if g.get(k) in (None, ''):
                    erros.append(f'{c}.{k} é obrigatório.')
            if f(g.get('n')) <= 0:
                erros.append(f'{c}.n precisa ser maior que zero.')
            h = f(g.get('horas_semanais_atuais'))
            if h and (h > 44 or h < 1):
                erros.append(f'{c}.horas_semanais_atuais = {h}: fora de 1 a 44. Hora acima de 44 é hora extra (horas_extras_mes).')
            if str(g.get('escala_atual', '')).lower() not in ESCALAS:
                avisos.append(f'{c}.escala_atual "{g.get("escala_atual")}" fora da lista {ESCALAS}: o DSR de hoje vai ser lido como 6x1.')
            if f(g.get('comissionistas')) > f(g.get('n')):
                erros.append(f'{c}.comissionistas maior que n.')
            if f(g.get('comissionistas')) and not f(g.get('comissao_media_mensal')):
                avisos.append(f'{c}: tem comissionistas e comissão média zero.')
            if f(g.get('salario_medio')) and f(g.get('salario_medio')) < 1621:
                avisos.append(f'{c}.salario_medio abaixo do salário mínimo nacional de 2026 (R$ 1.621). Confira se é jornada parcial.')
            gid = g.get('id') or f'g{i}'
            if gid in ids:
                erros.append(f'{c}.id repetido: {gid}')
            ids.add(gid)
    if not isinstance(fin, dict) or f(fin.get('faturamento_mensal')) <= 0:
        erros.append('financeiro.faturamento_mensal é obrigatório e maior que zero.')
    elif fin.get('margem_liquida_pct') is None:
        avisos.append('financeiro.margem_liquida_pct vazio: margem e lucro vão sair como zero.')
    if not isinstance(est, dict) or not est.get('resumo_em_uma_frase'):
        erros.append('estrategia.resumo_em_uma_frase é obrigatório.')
    if isinstance(est, dict):
        e = est.get('escada') or {}
        fases = [e[k] for k in ('42', '40') if k in e] or [e]
        for j, ef in enumerate(fases):
            soma = sum(f((ef.get(k) or {}).get('pct')) for k in DEGRAUS)
            if abs(soma - 100) > 0.5:
                avisos.append(f'estrategia.escada (fase {j+1}): os 4 degraus somam {soma:.0f}%. O sistema lê como proporção, mas o ideal é somar 100.')
            fe = ef.get('ferramenta') or {}
            if f(fe.get('pct')) > 0 and fe.get('tipo') not in FERRAMENTAS:
                erros.append(f'estrategia.escada.ferramenta.tipo precisa ser um de {FERRAMENTAS}.')
            if fe.get('tipo') == 'ia' and f(fe.get('pct')) > 0 and not f(fe.get('custo_mensal')):
                avisos.append('estrategia.escada.ferramenta é IA e está sem custo_mensal: o degrau 3 vai sair como custo zero.')
            for k in DEGRAUS:
                if f((ef.get(k) or {}).get('pct')) > 0 and not (ef.get(k) or {}).get('como'):
                    avisos.append(f'estrategia.escada.{k} tem horas e está sem "como": escreva a ação concreta do degrau.')
    esc = d.get('escala') or {}
    if not esc.get('grades'):
        avisos.append('escala.grades vazio: a aba Escada vai mostrar só o texto da escala recomendada.')
    for gi, g in enumerate(esc.get('grades') or []):
        teto = f(g.get('fase'))
        if teto not in (42, 40):
            erros.append(f'escala.grades[{gi}].fase precisa ser 42 ou 40.')
        for li, l in enumerate(g.get('linhas') or []):
            c = f'escala.grades[{gi}].linhas[{li}] ({l.get("grupo")})'
            dias = l.get('dias') or []
            if len(dias) != 7:
                erros.append(f'{c}: precisa de 7 dias (seg a dom), tem {len(dias)}.')
                continue
            try:
                hs = [turno(x, l.get('intervalo_min')) for x in dias]
            except ValueError as ex:
                erros.append(f'{c}: {ex}')
                continue
            tot = sum(x for x in hs if x is not None)
            folgas = sum(1 for x in hs if x is None)
            if tot > teto + 0.01:
                erros.append(f'{c}: {tot:.2f}h na semana, acima do teto de {teto:.0f}h.')
            if folgas < 2:
                erros.append(f'{c}: só {folgas} folga. A regra pede 2 por semana.')
            if any(x and x > 10.01 for x in hs):
                erros.append(f'{c}: dia acima de 10h.')
            lim = 8.41 if teto == 42 else 8.01
            if any(x and x > lim for x in hs) and not any(x and x < 7.99 for x in hs):
                avisos.append(f'{c}: dia acima de {"8h24" if teto == 42 else "8h"} sem um dia menor na mesma semana para compensar: o excesso vira hora extra.')
            ext = [_extremos(x) for x in dias]
            for i in range(7):
                a1, b1 = ext[i], ext[(i + 1) % 7]
                if a1 and b1:
                    fim = a1[1] if a1[1] > a1[0] else a1[1] + 1440
                    descanso = 1440 + b1[0] - fim
                    if descanso < 660:
                        avisos.append(f'{c}: só {descanso // 60}h{descanso % 60:02d} entre {DIAS_SEMANA[i]} e {DIAS_SEMANA[(i + 1) % 7]}. A interjornada mínima é de 11h.')
    t = d.get('textos') or {}
    for k in ('diagnostico', 'o_que_nao_pode', 'riscos', 'pontos_a_confirmar'):
        if not t.get(k):
            avisos.append(f'textos.{k} vazio.')
    for r in t.get('riscos') or []:
        if r.get('nivel') not in NIVEIS:
            erros.append(f'textos.riscos: nível "{r.get("nivel")}" inválido. Use {NIVEIS}.')
    p = t.get('plano') or {}
    for k in ('agora', 'ate_dez_2026', 'ate_dez_2027', 'monitorar'):
        if not p.get(k):
            avisos.append(f'textos.plano.{k} vazio.')
    for cam, s in textos(d):
        if '—' in s:
            erros.append(f'{cam}: tem travessão (—). Troque por vírgula, dois-pontos ou ponto.')
        if SEM_ACENTO.search(s):
            avisos.append(f'{cam}: parece ter palavra sem acento ("{SEM_ACENTO.search(s).group(0)}").')
    return erros, avisos


def conferencia(d, c):
    L = []
    f0, f42, f40 = c['fases']['hoje'], c['fases']['42'], c['fases']['40']
    L.append(f"Negócio: {d['negocio']['nome']} · fator de encargos {c['fator']:.2f} · faturamento {brl(c['fat'])}/mês · margem {pc(c['margem_hoje'])}")
    L.append(f"Pessoas CLT com jornada controlada: {c['n_clt']:.0f} · só com as 2 folgas: {c['fora_folgas']:.0f} · comissionistas: {c['comissionistas']:.0f}")
    L.append(f"Folha hoje com encargos: {brl(c['folha_hoje'])}/mês")
    L.append(f"Horas que somem por semana: 42h = {f42['gap']:.0f}h ({f42['pessoas']:.1f} pessoas eq.) · 40h = {f40['gap']:.0f}h ({f40['pessoas']:.1f} pessoas eq.)")
    L.append('')
    L.append('| Caminho | Folha/mês 42h (Δ) | Margem 42h | Folha/mês 40h (Δ) | Margem 40h | Repasse 40h |')
    L.append('|---|---|---|---|---|---|')
    for k in ('absorver', 'hora_extra', 'parcial', 'contratar', 'escada'):
        a, b = f42['res'][k], f40['res'][k]
        nome = CEN_NOMES[k] + (' **← recomendado**' if k == 'escada' else '')
        L.append(f"| {nome} | {brl(a['custo'])} ({'+' if a['delta'] >= 0 else ''}{brl(a['delta'])}) | {pc(a['margem'])} | {brl(b['custo'])} ({'+' if b['delta'] >= 0 else ''}{brl(b['delta'])}) | {pc(b['margem'])} | {pc(b['repasse'])} |")
    L.append('')
    for nome, F in (('42h', f42), ('40h', f40)):
        e = F['escada']
        partes = []
        for k, rot in zip(DEGRAUS, ('1. hora morta', '2. escala', '3. ferramenta', '4. contratar')):
            extra = f" ({e['E']['ferramenta']['tipo']}, {brl(e['custo']['ferramenta'])})" if k == 'ferramenta' and e['horas'][k] else f" ({e['pessoas_contratar']} pessoa(s), {brl(e['custo']['contratar'])})" if k == 'contratar' and e['pessoas_contratar'] else ''
            partes.append(f"{rot}: {e['horas'][k]:.0f}h{extra}")
        L.append(f"Escada {nome}: " + ' · '.join(partes))
    if c['comissionistas'] and str((d.get('financeiro') or {}).get('regra_dsr') or '').lower() != 'dobrado':
        import copy
        d2 = copy.deepcopy(d)
        d2.setdefault('financeiro', {})['regra_dsr'] = 'dobrado'
        c2 = calcular(d2)
        r42 = c2['fases']['42']['res']['escada']['delta'] - f42['res']['escada']['delta']
        r40 = c2['fases']['40']['res']['escada']['delta'] - f40['res']['escada']['delta']
        L.append(f"Risco se a Portaria MTE 2.041/2026 cair e a folga paga da comissão dobrar (22/8): +{brl(r42)}/mês na fase 42h e +{brl(r40)}/mês na fase 40h, além do caminho recomendado. Ponha isso nos riscos.")
    return '\n'.join(L)


def montar(d, template):
    html = template.read_text(encoding='utf-8')
    i = html.find('<script type="application/json" id="dados">')
    if i < 0:
        raise SystemExit('ERRO: o template não tem o bloco de dados.')
    i = html.find('>', i) + 1
    j = html.find('</script>', i)
    dados = json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    html = html[:i] + dados + html[j:]
    nome = str(d['negocio']['nome']).replace('<', '').replace('&', 'e')
    return html.replace('<title>Sistema da 6x1</title>', f'<title>Sistema da 6x1 · {nome}</title>', 1)


def pagina(html):
    """Só o conteúdo, para a ferramenta Artifact: <link> + <style> + corpo + scripts."""
    head = re.search(r'<head>(.*?)</head>', html, re.S).group(1)
    corpo = re.search(r'<body>(.*?)</body>', html, re.S).group(1)
    link = re.search(r'<link [^>]*fonts[^>]*>', head).group(0)
    style = re.search(r'<style>.*?</style>', head, re.S).group(0)
    titulo = re.search(r'<title>(.*?)</title>', head).group(1)
    return f'<title>{titulo}</title>\n{link}\n{style}\n{corpo}'


def slug(s):
    s = unicodedata.normalize('NFD', str(s)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'negocio'


EXEMPLO = json.loads((AQUI.parent / 'assets' / 'exemplos' / 'ia-de-donos.json').read_text(encoding='utf-8')) if (AQUI.parent / 'assets' / 'exemplos' / 'ia-de-donos.json').exists() else {}


def main():
    ap = argparse.ArgumentParser(description='Monta o Sistema da 6x1')
    ap.add_argument('entrada', nargs='?')
    ap.add_argument('--saida', default='.')
    ap.add_argument('--so-validar', action='store_true')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--exemplo', action='store_true')
    a = ap.parse_args()
    if a.exemplo:
        print(json.dumps(EXEMPLO, ensure_ascii=False, indent=2))
        return
    if not a.entrada:
        ap.error('informe o arquivo JSON')
    d = json.loads(pathlib.Path(a.entrada).read_text(encoding='utf-8'))
    d.setdefault('versao', 2)
    d.setdefault('geradoEm', datetime.datetime.now().astimezone().isoformat(timespec='seconds'))
    erros, avisos = validar(d)
    for x in avisos:
        print('AVISO:', x)
    for x in erros:
        print('ERRO:', x)
    if erros:
        sys.exit(1)
    c = calcular(d)
    print(conferencia(d, c))
    if a.json:
        print(json.dumps(c, ensure_ascii=False, indent=1, default=float))
    if a.so_validar:
        return
    out = pathlib.Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)
    html = montar(d, TEMPLATE)
    base = out / f"sistema-6x1-{slug(d['negocio']['nome'])}"
    base.with_suffix('.html').write_text(html, encoding='utf-8')
    pathlib.Path(str(base) + '.pagina.html').write_text(pagina(html), encoding='utf-8')
    print(f'\nOK: {base}.html e {base}.pagina.html')


if __name__ == '__main__':
    main()
