#!/usr/bin/env python3.11
import pandas as pd
import json
from datetime import datetime

# Carregar dados processados
df_perdas = pd.read_pickle('df_perdas_processed.pkl')
df_geral = pd.read_pickle('df_geral_processed.pkl')

# ============================================================================
# 1. CARDS POR PRODUTO
# ============================================================================
cards_data = []
total_perda_liquida = df_perdas['Perda Líquida'].sum()

for produto in df_perdas['Produto'].unique():
    if pd.isna(produto):
        continue
    
    df_produto = df_perdas[df_perdas['Produto'] == produto]
    
    vl_perda = df_produto['Vl. Perda'].sum()
    vl_recuperacao = df_produto['Vl. Recuperação'].sum()
    perda_liquida = df_produto['Perda Líquida'].sum()
    quantidade_processos = len(df_produto)
    percentual = (perda_liquida / total_perda_liquida * 100) if total_perda_liquida != 0 else 0
    
    cards_data.append({
        'produto': str(produto),
        'vl_perda': float(vl_perda),
        'vl_recuperacao': float(vl_recuperacao),
        'perda_liquida': float(perda_liquida),
        'quantidade_processos': int(quantidade_processos),
        'percentual': float(percentual)
    })

# ============================================================================
# 2. EVOLUÇÃO DAS PERDAS POR MÊS (2024 E 2025)
# ============================================================================
evolucao_mensal = []
for ano in sorted(df_perdas['Ano'].unique()):
    for mes in sorted(df_perdas[df_perdas['Ano'] == ano]['Mês'].unique()):
        df_filtro = df_perdas[(df_perdas['Ano'] == ano) & (df_perdas['Mês'] == mes)]
        evolucao_mensal.append({
            'ano': int(ano),
            'mes': int(mes),
            'perda_liquida': float(df_filtro['Perda Líquida'].sum()),
            'vl_perda': float(df_filtro['Vl. Perda'].sum()),
            'vl_recuperacao': float(df_filtro['Vl. Recuperação'].sum())
        })

# ============================================================================
# 3. EVOLUÇÃO POR FILIAL
# ============================================================================
evolucao_filial = []
for filial in sorted(df_perdas['Filiais'].unique()):
    if pd.isna(filial):
        continue
    
    df_filial = df_perdas[df_perdas['Filiais'] == filial]
    for ano in sorted(df_filial['Ano'].unique()):
        for mes in sorted(df_filial[df_filial['Ano'] == ano]['Mês'].unique()):
            df_filtro = df_filial[(df_filial['Ano'] == ano) & (df_filial['Mês'] == mes)]
            evolucao_filial.append({
                'filial': str(filial),
                'ano': int(ano),
                'mes': int(mes),
                'perda_liquida': float(df_filtro['Perda Líquida'].sum()),
                'vl_perda': float(df_filtro['Vl. Perda'].sum()),
                'vl_recuperacao': float(df_filtro['Vl. Recuperação'].sum())
            })

# ============================================================================
# 4. EVOLUÇÃO POR PRODUTO
# ============================================================================
evolucao_produto = []
for produto in sorted(df_perdas['Produto'].unique()):
    if pd.isna(produto):
        continue
    
    df_produto = df_perdas[df_perdas['Produto'] == produto]
    for ano in sorted(df_produto['Ano'].unique()):
        for mes in sorted(df_produto[df_produto['Ano'] == ano]['Mês'].unique()):
            df_filtro = df_produto[(df_produto['Ano'] == ano) & (df_produto['Mês'] == mes)]
            evolucao_produto.append({
                'produto': str(produto),
                'ano': int(ano),
                'mes': int(mes),
                'perda_liquida': float(df_filtro['Perda Líquida'].sum()),
                'vl_perda': float(df_filtro['Vl. Perda'].sum()),
                'vl_recuperacao': float(df_filtro['Vl. Recuperação'].sum())
            })

# ============================================================================
# 5. DADOS POR FILIAL (PARA MAPA COROPLÉTICO)
# ============================================================================
dados_filial = []
for filial in sorted(df_perdas['Filiais'].unique()):
    if pd.isna(filial):
        continue
    
    df_filial = df_perdas[df_perdas['Filiais'] == filial]
    regional = df_filial['Regionais'].iloc[0] if len(df_filial) > 0 else 'N/A'
    estado = df_filial['Estado'].iloc[0] if len(df_filial) > 0 else 'N/A'
    
    dados_filial.append({
        'filial': str(filial),
        'regional': str(regional) if not pd.isna(regional) else 'N/A',
        'estado': str(estado) if not pd.isna(estado) else 'N/A',
        'perda_liquida': float(df_filial['Perda Líquida'].sum()),
        'vl_perda': float(df_filial['Vl. Perda'].sum()),
        'vl_recuperacao': float(df_filial['Vl. Recuperação'].sum()),
        'quantidade_processos': len(df_filial)
    })

# ============================================================================
# 6. VARIAÇÃO PERCENTUAL POR MÊS E ANO
# ============================================================================
variacao_percentual = []
df_sorted = df_perdas.sort_values(['Ano', 'Mês'])
for i in range(1, len(evolucao_mensal)):
    anterior = evolucao_mensal[i-1]
    atual = evolucao_mensal[i]
    
    if anterior['perda_liquida'] != 0:
        variacao = ((atual['perda_liquida'] - anterior['perda_liquida']) / anterior['perda_liquida'] * 100)
    else:
        variacao = 0 if atual['perda_liquida'] == 0 else 100
    
    variacao_percentual.append({
        'ano': atual['ano'],
        'mes': atual['mes'],
        'variacao': float(variacao)
    })

# ============================================================================
# 7. PERDAS POR TIPO DE DIFERENÇA (BaseGeral)
# ============================================================================
perdas_tipo_diferenca = []
for tipo in sorted(df_geral['Tipo de Diferença'].unique()):
    if pd.isna(tipo):
        continue
    
    df_tipo = df_geral[df_geral['Tipo de Diferença'] == tipo]
    perdas_tipo_diferenca.append({
        'tipo': str(tipo),
        'vl_debito_credito': float(df_tipo['Vl. Débito_Crédito'].sum()),
        'quantidade_processos': len(df_tipo)
    })

# ============================================================================
# 8. REGIONAIS
# ============================================================================
regionais = sorted([str(r) for r in df_perdas['Regionais'].unique() if not pd.isna(r)])
filiais = sorted([str(f) for f in df_perdas['Filiais'].unique() if not pd.isna(f)])
produtos = sorted([str(p) for p in df_perdas['Produto'].unique() if not pd.isna(p)])
meses = list(range(1, 13))
anos = sorted(df_perdas['Ano'].unique())

# ============================================================================
# 9. ANÁLISE DE PERDAS POR REGIONAL
# ============================================================================
analise_regional = []
for regional in regionais:
    df_regional = df_perdas[df_perdas['Regionais'] == regional]
    analise_regional.append({
        'regional': regional,
        'perda_liquida': float(df_regional['Perda Líquida'].sum()),
        'vl_perda': float(df_regional['Vl. Perda'].sum()),
        'vl_recuperacao': float(df_regional['Vl. Recuperação'].sum()),
        'quantidade_processos': len(df_regional)
    })

# ============================================================================
# 10. ANÁLISE DE PERDAS POR RECEITA
# ============================================================================
analise_perda_receita = []
for filial in filiais:
    df_filial = df_perdas[df_perdas['Filiais'] == filial]
    for produto in df_filial['Produto'].unique():
        if pd.isna(produto):
            continue
        df_prod = df_filial[df_filial['Produto'] == produto]
        
        vl_receita = df_prod['Vl. Receita'].sum()
        perda_liquida = df_prod['Perda Líquida'].sum()
        
        if vl_receita != 0:
            percentual_perda = (perda_liquida / vl_receita * 100)
        else:
            percentual_perda = 0
        
        analise_perda_receita.append({
            'filial': filial,
            'produto': str(produto),
            'vl_receita': float(vl_receita),
            'perda_liquida': float(perda_liquida),
            'percentual_perda': float(percentual_perda)
        })

# ============================================================================
# 11. ANÁLISE MENSAL INTERNA E EXTERNA
# ============================================================================
analise_mensal_interna_externa = []
for ano in sorted(df_geral['Ano'].unique()):
    for mes in sorted(df_geral[df_geral['Ano'] == ano]['Mês'].unique()):
        df_filtro = df_geral[(df_geral['Ano'] == ano) & (df_geral['Mês'] == mes)]
        
        # Assumindo que 'Recuperação Produto' indica se é interna ou externa
        df_interna = df_filtro[df_filtro['Recuperação Produto'] == 'PERDA']
        df_externa = df_filtro[df_filtro['Recuperação Produto'] != 'PERDA']
        
        vl_receita_total = df_filtro['Vl. Débito_Crédito'].sum()
        
        analise_mensal_interna_externa.append({
            'ano': int(ano),
            'mes': int(mes),
            'vl_interna': float(df_interna['Vl. Débito_Crédito'].sum()),
            'vl_externa': float(df_externa['Vl. Débito_Crédito'].sum()),
            'vl_receita': float(vl_receita_total)
        })

# ============================================================================
# 12. ANÁLISE DE PERDAS EXTERNAS
# ============================================================================
analise_perdas_externas = []
df_externas = df_geral[df_geral['Recuperação Produto'] != 'PERDA']
for tipo in sorted(df_externas['Tipo de Diferença'].unique()):
    if pd.isna(tipo):
        continue
    df_tipo = df_externas[df_externas['Tipo de Diferença'] == tipo]
    analise_perdas_externas.append({
        'tipo': str(tipo),
        'vl_debito_credito': float(df_tipo['Vl. Débito_Crédito'].sum()),
        'quantidade_processos': len(df_tipo)
    })

# ============================================================================
# COMPILAR TODOS OS DADOS
# ============================================================================
dashboard_data = {
    'cards': cards_data,
    'evolucao_mensal': evolucao_mensal,
    'evolucao_filial': evolucao_filial,
    'evolucao_produto': evolucao_produto,
    'dados_filial': dados_filial,
    'variacao_percentual': variacao_percentual,
    'perdas_tipo_diferenca': perdas_tipo_diferenca,
    'regionais': regionais,
    'filiais': filiais,
    'produtos': produtos,
    'meses': meses,
    'anos': list(map(int, anos)),
    'analise_regional': analise_regional,
    'analise_perda_receita': analise_perda_receita,
    'analise_mensal_interna_externa': analise_mensal_interna_externa,
    'analise_perdas_externas': analise_perdas_externas,
    'total_perda_liquida': float(total_perda_liquida)
}

# Salvar como JSON
with open('dashboard_data.json', 'w', encoding='utf-8') as f:
    json.dump(dashboard_data, f, ensure_ascii=False, indent=2)

print('Dashboard data gerado com sucesso!')
print(f'Total de produtos: {len(cards_data)}')
print(f'Total de filiais: {len(filiais)}')
print(f'Total de regionais: {len(regionais)}')
print(f'Perda líquida total: R$ {total_perda_liquida:,.2f}')

