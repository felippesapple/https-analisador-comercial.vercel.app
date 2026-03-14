"""
Sistema de Distribuição Automática de Metas Comerciais

Este script realiza a distribuição de metas de volume e receita entre representantes
comerciais com base em histórico de vendas, orçamento, estrutura comercial e grandes contas.

Melhorias implementadas:
- Logging estruturado para auditoria
- Validação robusta de dados de entrada
- Tratamento de erros detalhado
- Código modular e bem documentado
- Otimizações de performance
"""

import pandas as pd
import numpy as np
from typing import Tuple, Dict, Optional, List
import logging
import os
import sys
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(f'distribuicao_metas_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)
logger = logging.getLogger(__name__)


class DataValidator:
    """Classe para validação de integridade dos dados."""

    @staticmethod
    def validate_historico(df: pd.DataFrame) -> bool:
        """Valida estrutura do histórico de vendas."""
        required_cols = ['COD_CLIENTE', 'CLIENTE', 'SKU', 'VOLUME', 'REP']
        missing = [col for col in required_cols if col not in df.columns]

        if missing:
            logger.error(f"Colunas faltando no histórico: {missing}")
            return False

        if df.empty:
            logger.error("Histórico de vendas está vazio")
            return False

        # Verificar valores inválidos
        invalid_volumes = df[df['VOLUME'] < 0]
        if not invalid_volumes.empty:
            logger.warning(f"Encontrados {len(invalid_volumes)} registros com volume negativo")

        logger.info(f"Histórico validado: {len(df)} registros, {df['SKU'].nunique()} SKUs únicos")
        return True

    @staticmethod
    def validate_orcado(df: pd.DataFrame) -> bool:
        """Valida estrutura do orçado."""
        required_cols = ['SKU', 'VOL_FAT', 'RECEITA']
        missing = [col for col in required_cols if col not in df.columns]

        if missing:
            logger.error(f"Colunas faltando no orçado: {missing}")
            return False

        if df.empty:
            logger.error("Orçado está vazio")
            return False

        # Verificar valores negativos
        if (df['VOL_FAT'] < 0).any() or (df['RECEITA'] < 0).any():
            logger.warning("Encontrados valores negativos no orçado")

        logger.info(f"Orçado validado: {len(df)} SKUs, Volume total: {df['VOL_FAT'].sum():.2f}")
        return True

    @staticmethod
    def validate_estrutura(df: pd.DataFrame) -> bool:
        """Valida estrutura comercial."""
        required_cols = ['REP', 'GERENTE']
        missing = [col for col in required_cols if col not in df.columns]

        if missing:
            logger.error(f"Colunas faltando na estrutura: {missing}")
            return False

        if df.empty:
            logger.error("Estrutura comercial está vazia")
            return False

        logger.info(f"Estrutura validada: {len(df)} representantes, {df['GERENTE'].nunique()} gerentes")
        return True

    @staticmethod
    def validate_grandes_contas(df: pd.DataFrame) -> bool:
        """Valida grandes contas."""
        required_cols = ['CLIENTE', 'PERC_KA']
        missing = [col for col in required_cols if col not in df.columns]

        if missing:
            logger.error(f"Colunas faltando em grandes contas: {missing}")
            return False

        # Verificar percentuais válidos (0-1)
        invalid_perc = df[(df['PERC_KA'] < 0) | (df['PERC_KA'] > 1)]
        if not invalid_perc.empty:
            logger.warning(f"Encontrados {len(invalid_perc)} percentuais inválidos (fora de 0-1)")

        logger.info(f"Grandes contas validadas: {len(df)} clientes")
        return True


def select_files_interactive() -> Optional[Dict[str, str]]:
    """
    Abre interface gráfica para seleção de arquivos.

    Returns:
        Dicionário com caminhos dos arquivos ou None se cancelado
    """
    root = tk.Tk()
    root.withdraw()

    logger.info("Iniciando seleção interativa de arquivos...")

    file_configs = {
        'historico': {
            'default': 'historico_vendas.xlsx',
            'title': 'Selecione o arquivo de Histórico de Vendas'
        },
        'orcado': {
            'default': 'orcado.xlsx',
            'title': 'Selecione o arquivo de Orçado'
        },
        'estrutura': {
            'default': 'estrutura_comercial.xlsx',
            'title': 'Selecione o arquivo de Estrutura Comercial'
        },
        'grandes_contas': {
            'default': 'grandes_contas.xlsx',
            'title': 'Selecione o arquivo de Grandes Contas'
        }
    }

    files = {}
    for key, config in file_configs.items():
        default_path = config['default']

        if os.path.exists(default_path):
            logger.info(f"✅ {default_path} encontrado localmente")
            files[key] = default_path
        else:
            file_path = filedialog.askopenfilename(
                title=config['title'],
                filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
            )

            if not file_path:
                logger.error(f"❌ Seleção de {default_path} cancelada")
                messagebox.showerror("Erro", f"Arquivo {default_path} não selecionado!")
                return None

            logger.info(f"📁 {default_path} selecionado: {file_path}")
            files[key] = file_path

    return files


def create_sample_files() -> bool:
    """
    Cria arquivos de exemplo separados para teste.

    Returns:
        True se criado com sucesso
    """
    logger.info("📋 Criando arquivos de exemplo...")

    try:
        # Dados de exemplo - Histórico
        historico_data = pd.DataFrame({
            'COD_CLIENTE': [101, 101, 102, 103, 103, 104],
            'CLIENTE': ['Cliente A', 'Cliente A', 'Cliente B', 'Cliente C', 'Cliente C', 'Cliente D'],
            'SKU': ['P001', 'P002', 'P001', 'P002', 'P003', 'P001'],
            'VOLUME': [150, 200, 100, 180, 90, 120],
            'REP': ['REP01', 'REP01', 'REP02', 'REP01', 'REP02', 'REP03']
        })

        # Dados de exemplo - Orçado
        orcado_data = pd.DataFrame({
            'SKU': ['P001', 'P002', 'P003'],
            'VOL_FAT': [500, 600, 150],
            'RECEITA': [50000, 72000, 18000]
        })

        # Dados de exemplo - Estrutura
        estrutura_data = pd.DataFrame({
            'REP': ['REP01', 'REP02', 'REP03'],
            'GERENTE': ['GER01', 'GER01', 'GER02']
        })

        # Dados de exemplo - Grandes Contas
        grandes_contas_data = pd.DataFrame({
            'CLIENTE': ['Cliente A'],
            'PERC_KA': [0.3]
        })

        # Salvar em arquivos separados
        historico_data.to_excel('historico_vendas.xlsx', index=False)
        orcado_data.to_excel('orcado.xlsx', index=False)
        estrutura_data.to_excel('estrutura_comercial.xlsx', index=False)
        grandes_contas_data.to_excel('grandes_contas.xlsx', index=False)

        logger.info("✅ Arquivos de exemplo criados com sucesso!")
        logger.info("   - historico_vendas.xlsx")
        logger.info("   - orcado.xlsx")
        logger.info("   - estrutura_comercial.xlsx")
        logger.info("   - grandes_contas.xlsx")

        return True

    except Exception as e:
        logger.error(f"Erro ao criar arquivos de exemplo: {e}")
        return False


def load_data_flexible() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Carrega os 4 arquivos Excel necessários com tratamento robusto de erros.

    Returns:
        Tupla com (historico, orcado, estrutura, grandes_contas)
    """
    logger.info("=" * 60)
    logger.info("INICIANDO CARREGAMENTO DE DADOS")
    logger.info("=" * 60)

    required_files = {
        'historico': 'historico_vendas.xlsx',
        'orcado': 'orcado.xlsx',
        'estrutura': 'estrutura_comercial.xlsx',
        'grandes_contas': 'grandes_contas.xlsx'
    }

    missing_files = [f for f in required_files.values() if not os.path.exists(f)]

    files_dict = None

    if missing_files:
        logger.warning(f"Arquivos faltando: {missing_files}")
        files_dict = select_files_interactive()

        if not files_dict:
            logger.info("Criando arquivos de exemplo...")
            if create_sample_files():
                # Usar arquivos recém-criados
                files_dict = required_files
            else:
                raise FileNotFoundError("Não foi possível criar arquivos de exemplo")
    else:
        logger.info("✅ Todos os arquivos encontrados localmente")
        files_dict = required_files

    try:
        # Carregar dados
        logger.info("Carregando histórico de vendas...")
        historico = pd.read_excel(files_dict['historico'])

        logger.info("Carregando orçado...")
        orcado = pd.read_excel(files_dict['orcado'])

        logger.info("Carregando estrutura comercial...")
        estrutura = pd.read_excel(files_dict['estrutura'])

        logger.info("Carregando grandes contas...")
        grandes_contas = pd.read_excel(files_dict['grandes_contas'])

        # Padronização de tipos
        logger.info("Padronizando tipos de dados...")

        # Histórico
        historico['VOLUME'] = pd.to_numeric(historico['VOLUME'], errors='coerce').fillna(0)
        historico['COD_CLIENTE'] = historico['COD_CLIENTE'].astype(str)
        historico['CLIENTE'] = historico['CLIENTE'].astype(str).str.strip()
        historico['SKU'] = historico['SKU'].astype(str).str.strip()
        historico['REP'] = historico['REP'].astype(str).str.strip()

        # Orçado
        orcado['VOL_FAT'] = pd.to_numeric(orcado['VOL_FAT'], errors='coerce').fillna(0)
        orcado['RECEITA'] = pd.to_numeric(orcado['RECEITA'], errors='coerce').fillna(0)
        orcado['SKU'] = orcado['SKU'].astype(str).str.strip()

        # Estrutura
        estrutura['REP'] = estrutura['REP'].astype(str).str.strip()
        estrutura['GERENTE'] = estrutura['GERENTE'].astype(str).str.strip()

        # Grandes Contas
        grandes_contas['CLIENTE'] = grandes_contas['CLIENTE'].astype(str).str.strip()
        grandes_contas['PERC_KA'] = pd.to_numeric(grandes_contas['PERC_KA'], errors='coerce').fillna(0)

        # Validação
        validator = DataValidator()
        if not all([
            validator.validate_historico(historico),
            validator.validate_orcado(orcado),
            validator.validate_estrutura(estrutura),
            validator.validate_grandes_contas(grandes_contas)
        ]):
            raise ValueError("Falha na validação dos dados")

        logger.info("✅ Dados carregados e validados com sucesso!")
        return historico, orcado, estrutura, grandes_contas

    except Exception as e:
        logger.error(f"Erro ao carregar dados: {e}")
        raise


def calculate_participation(historico: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula a participação percentual de cada cliente/REP em cada SKU.

    Args:
        historico: DataFrame com histórico de vendas

    Returns:
        DataFrame com participações calculadas
    """
    logger.info("Calculando participações...")

    # Total por SKU
    total_sku = historico.groupby('SKU')['VOLUME'].sum().reset_index()
    total_sku.columns = ['SKU', 'TOTAL_VOLUME_SKU']

    # Merge e cálculo de participação
    df_part = historico.merge(total_sku, on='SKU', how='left')

    # Evitar divisão por zero
    df_part['PARTICIPACAO'] = np.where(
        df_part['TOTAL_VOLUME_SKU'] > 0,
        df_part['VOLUME'] / df_part['TOTAL_VOLUME_SKU'],
        0
    )

    # Normalizar participações por grupo (cliente + REP + SKU)
    # Garantir que soma = 1 dentro de cada grupo
    df_part['TOTAL_GRUPO'] = df_part.groupby(['SKU', 'COD_CLIENTE', 'CLIENTE', 'REP'])['PARTICIPACAO'].transform('sum')

    df_part['PARTICIPACAO'] = np.where(
        df_part['TOTAL_GRUPO'] > 0,
        df_part['PARTICIPACAO'] / df_part['TOTAL_GRUPO'],
        0
    )

    # Remover colunas auxiliares
    df_part = df_part.drop(columns=['TOTAL_VOLUME_SKU', 'TOTAL_GRUPO'])

    logger.info(f"✅ Participações calculadas para {len(df_part)} linhas")
    return df_part


def distribute_targets(df_part: pd.DataFrame, orcado: pd.DataFrame) -> pd.DataFrame:
    """
    Distribui metas de volume e receita proporcionalmente às participações.

    Args:
        df_part: DataFrame com participações
        orcado: DataFrame com metas orçadas

    Returns:
        DataFrame com metas distribuídas
    """
    logger.info("Distribuindo metas...")

    # Merge com orçado
    metas = df_part.merge(
        orcado[['SKU', 'VOL_FAT', 'RECEITA']],
        on='SKU',
        how='left'
    )

    # Calcular metas proporcionais
    metas['META_VOLUME'] = metas['PARTICIPACAO'] * metas['VOL_FAT']
    metas['META_RECEITA'] = metas['PARTICIPACAO'] * metas['RECEITA']

    # Garantir valores não-negativos
    metas['META_VOLUME'] = metas['META_VOLUME'].clip(lower=0)
    metas['META_RECEITA'] = metas['META_RECEITA'].clip(lower=0)

    # Preencher NaN (SKUs sem orçado)
    metas['META_VOLUME'] = metas['META_VOLUME'].fillna(0)
    metas['META_RECEITA'] = metas['META_RECEITA'].fillna(0)

    logger.info(f"✅ Metas distribuídas: Volume total = {metas['META_VOLUME'].sum():.2f}")
    return metas


def adjust_rounding(metas: pd.DataFrame, orcado: pd.DataFrame, tolerance: float = 0.01) -> pd.DataFrame:
    """
    Ajusta erros de arredondamento para garantir que soma das metas = orçado.

    Args:
        metas: DataFrame com metas distribuídas
        orcado: DataFrame com orçado original
        tolerance: Tolerância para diferenças (default: 0.01)

    Returns:
        DataFrame com metas ajustadas
    """
    logger.info("Ajustando arredondamentos...")

    # Totais calculados por SKU
    total_calc = metas.groupby('SKU').agg({
        'META_VOLUME': 'sum',
        'META_RECEITA': 'sum'
    }).reset_index()

    # Merge com orçado
    orcado_totals = orcado.set_index('SKU')[['VOL_FAT', 'RECEITA']]

    ajustes_feitos = 0

    for sku in metas['SKU'].unique():
        if sku not in orcado_totals.index:
            continue

        # Diferenças
        diff_volume = orcado_totals.loc[sku, 'VOL_FAT'] - total_calc[total_calc['SKU'] == sku]['META_VOLUME'].iloc[0]
        diff_receita = orcado_totals.loc[sku, 'RECEITA'] - total_calc[total_calc['SKU'] == sku]['META_RECEITA'].iloc[0]

        # Ajustar se acima da tolerância
        if abs(diff_volume) > tolerance or abs(diff_receita) > tolerance:
            # Encontrar linha com maior meta para este SKU
            sku_mask = metas['SKU'] == sku
            idx_max = metas.loc[sku_mask, 'META_VOLUME'].idxmax()

            # Aplicar ajuste
            metas.loc[idx_max, 'META_VOLUME'] += diff_volume
            metas.loc[idx_max, 'META_RECEITA'] += diff_receita

            ajustes_feitos += 1
            logger.debug(f"Ajustado SKU {sku}: Volume={diff_volume:.2f}, Receita={diff_receita:.2f}")

    logger.info(f"✅ {ajustes_feitos} SKUs ajustados por arredondamento")
    return metas


def handle_grandes_contas(metas: pd.DataFrame, grandes_contas: pd.DataFrame) -> pd.DataFrame:
    """
    Aplica redução de meta para grandes contas (Key Accounts).

    Args:
        metas: DataFrame com metas
        grandes_contas: DataFrame com percentuais de KA

    Returns:
        DataFrame com metas ajustadas
    """
    logger.info("Processando grandes contas...")

    # Merge com grandes contas
    metas = metas.merge(
        grandes_contas[['CLIENTE', 'PERC_KA']],
        on='CLIENTE',
        how='left'
    )

    # Preencher NaN com 0 (clientes que não são KA)
    metas['PERC_KA'] = metas['PERC_KA'].fillna(0)

    # Calcular meta reduzida
    metas['META_VOLUME_ORIGINAL'] = metas['META_VOLUME']
    metas['META_RECEITA_ORIGINAL'] = metas['META_RECEITA']

    metas['META_VOLUME'] = metas['META_VOLUME'] * (1 - metas['PERC_KA'])
    metas['META_RECEITA'] = metas['META_RECEITA'] * (1 - metas['PERC_KA'])

    # Calcular quanto foi retirado
    volume_retirado = (metas['META_VOLUME_ORIGINAL'] - metas['META_VOLUME']).sum()
    receita_retirada = (metas['META_RECEITA_ORIGINAL'] - metas['META_RECEITA']).sum()

    logger.info(f"✅ Grandes contas processadas:")
    logger.info(f"   Volume retirado: {volume_retirado:.2f}")
    logger.info(f"   Receita retirada: {receita_retirada:.2f}")

    return metas


def handle_no_history(orcado: pd.DataFrame, estrutura: pd.DataFrame, metas: pd.DataFrame) -> pd.DataFrame:
    """
    Distribui metas para SKUs sem histórico igualmente entre representantes.

    Args:
        orcado: DataFrame com orçado
        estrutura: DataFrame com estrutura comercial
        metas: DataFrame com metas já calculadas

    Returns:
        DataFrame com metas incluindo SKUs sem histórico
    """
    logger.info("Processando SKUs sem histórico...")

    # Identificar SKUs sem histórico
    skus_com_hist = set(metas['SKU'].unique())
    skus_orcado = set(orcado['SKU'].unique())
    skus_sem_hist = skus_orcado - skus_com_hist

    if not skus_sem_hist:
        logger.info("✅ Todos os SKUs do orçado têm histórico")
        return metas

    logger.info(f"⚠️  Encontrados {len(skus_sem_hist)} SKUs sem histórico: {skus_sem_hist}")

    # Obter lista de representantes
    reps = estrutura['REP'].unique()
    n_reps = len(reps)

    novos_registros = []

    for sku in skus_sem_hist:
        sku_orcado = orcado[orcado['SKU'] == sku]

        if sku_orcado.empty:
            continue

        vol_fat = sku_orcado['VOL_FAT'].iloc[0]
        receita = sku_orcado['RECEITA'].iloc[0]

        # Distribuir igualmente entre representantes
        meta_vol_por_rep = vol_fat / n_reps
        meta_rec_por_rep = receita / n_reps

        for rep in reps:
            novo_registro = {
                'SKU': sku,
                'COD_CLIENTE': 'N/A',
                'CLIENTE': 'SEM HISTÓRICO',
                'REP': rep,
                'VOLUME': 0,
                'PARTICIPACAO': 1 / n_reps,
                'VOL_FAT': vol_fat,
                'RECEITA': receita,
                'META_VOLUME': meta_vol_por_rep,
                'META_RECEITA': meta_rec_por_rep,
                'PERC_KA': 0
            }
            novos_registros.append(novo_registro)

    if novos_registros:
        df_novos = pd.DataFrame(novos_registros)
        metas = pd.concat([metas, df_novos], ignore_index=True)
        logger.info(f"✅ Adicionados {len(novos_registros)} registros para SKUs sem histórico")

    return metas


def aggregate_by_rep(metas: pd.DataFrame, estrutura: pd.DataFrame) -> pd.DataFrame:
    """
    Agrega metas por representante com informações do gerente.

    Args:
        metas: DataFrame com metas detalhadas
        estrutura: DataFrame com estrutura comercial

    Returns:
        DataFrame agregado por REP
    """
    logger.info("Agregando por representante...")

    # Agregar por REP e SKU
    metas_rep = metas.groupby(['REP', 'SKU']).agg({
        'META_VOLUME': 'sum',
        'META_RECEITA': 'sum'
    }).reset_index()

    # Merge com estrutura para adicionar gerente
    metas_rep = metas_rep.merge(estrutura[['REP', 'GERENTE']], on='REP', how='left')

    # Ordenar
    metas_rep = metas_rep.sort_values(['GERENTE', 'REP', 'SKU'])

    logger.info(f"✅ Agregação concluída: {len(metas_rep)} linhas")
    return metas_rep


def generate_summary_report(metas: pd.DataFrame, orcado: pd.DataFrame) -> pd.DataFrame:
    """
    Gera relatório resumido comparando metas distribuídas vs orçado.

    Args:
        metas: DataFrame com metas distribuídas
        orcado: DataFrame com orçado

    Returns:
        DataFrame com resumo por SKU
    """
    logger.info("Gerando relatório resumo...")

    # Totalizar por SKU
    metas_total = metas.groupby('SKU').agg({
        'META_VOLUME': 'sum',
        'META_RECEITA': 'sum'
    }).reset_index()

    # Merge com orçado
    resumo = orcado.merge(metas_total, on='SKU', how='outer', suffixes=('_ORCADO', '_DISTRIBUIDO'))

    # Preencher NaN
    resumo = resumo.fillna(0)

    # Calcular diferenças
    resumo['DIFF_VOLUME'] = resumo['META_VOLUME'] - resumo['VOL_FAT']
    resumo['DIFF_RECEITA'] = resumo['META_RECEITA'] - resumo['RECEITA']

    # Calcular percentuais
    resumo['PERC_ATINGIDO_VOLUME'] = np.where(
        resumo['VOL_FAT'] > 0,
        (resumo['META_VOLUME'] / resumo['VOL_FAT'] * 100),
        0
    )

    resumo['PERC_ATINGIDO_RECEITA'] = np.where(
        resumo['RECEITA'] > 0,
        (resumo['META_RECEITA'] / resumo['RECEITA'] * 100),
        0
    )

    logger.info("✅ Relatório resumo gerado")
    return resumo


def main():
    """Função principal de execução."""
    try:
        logger.info("=" * 60)
        logger.info("SISTEMA DE DISTRIBUIÇÃO DE METAS COMERCIAIS")
        logger.info("=" * 60)

        # 1. Carregar dados
        historico, orcado, estrutura, grandes_contas = load_data_flexible()

        # 2. Calcular participações
        df_participacao = calculate_participation(historico)

        # 3. Distribuir metas
        metas = distribute_targets(df_participacao, orcado)

        # 4. Ajustar arredondamentos
        metas = adjust_rounding(metas, orcado)

        # 5. Processar grandes contas
        metas = handle_grandes_contas(metas, grandes_contas)

        # 6. Processar SKUs sem histórico
        metas = handle_no_history(orcado, estrutura, metas)

        # 7. Agregar por representante
        metas_rep = aggregate_by_rep(metas, estrutura)

        # 8. Gerar relatório resumo
        resumo = generate_summary_report(metas, orcado)

        # 9. Salvar resultados
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        output_file = f'RESULTADO_METAS_{timestamp}.xlsx'

        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            metas.to_excel(writer, sheet_name='Metas_Detalhado', index=False)
            metas_rep.to_excel(writer, sheet_name='Metas_por_REP', index=False)
            resumo.to_excel(writer, sheet_name='Resumo_SKU', index=False)

        logger.info("=" * 60)
        logger.info("✅ PROCESSO CONCLUÍDO COM SUCESSO!")
        logger.info("=" * 60)
        logger.info(f"📄 Arquivo gerado: {output_file}")
        logger.info(f"   - Metas_Detalhado: {len(metas)} linhas")
        logger.info(f"   - Metas_por_REP: {len(metas_rep)} linhas")
        logger.info(f"   - Resumo_SKU: {len(resumo)} linhas")

        # Exibir totais
        logger.info("\n📊 TOTAIS:")
        logger.info(f"   Volume orçado: {orcado['VOL_FAT'].sum():.2f}")
        logger.info(f"   Volume distribuído: {metas['META_VOLUME'].sum():.2f}")
        logger.info(f"   Receita orçada: {orcado['RECEITA'].sum():.2f}")
        logger.info(f"   Receita distribuída: {metas['META_RECEITA'].sum():.2f}")

        messagebox.showinfo(
            "Sucesso!",
            f"Metas distribuídas com sucesso!\n\nArquivo gerado:\n{output_file}"
        )

    except Exception as e:
        logger.error(f"❌ Erro na execução: {e}", exc_info=True)
        messagebox.showerror("Erro", f"Erro ao processar metas:\n{str(e)}")
        raise


if __name__ == "__main__":
    main()
