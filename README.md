# Sistema de Distribuição Automática de Metas Comerciais

Sistema robusto para distribuição de metas de volume e receita entre representantes comerciais, baseado em histórico de vendas, orçamento, estrutura comercial e tratamento de grandes contas.

## Características

### Funcionalidades Principais

- **Cálculo de Participação**: Determina automaticamente a participação de cada cliente/representante em cada SKU com base no histórico
- **Distribuição Proporcional**: Distribui metas de forma proporcional às participações históricas
- **Ajuste de Arredondamento**: Corrige automaticamente discrepâncias de arredondamento
- **Grandes Contas (Key Accounts)**: Aplica reduções de meta para clientes estratégicos
- **SKUs sem Histórico**: Distribui igualmente metas para produtos novos
- **Agregação por Representante**: Consolida metas por representante e gerente

### Melhorias Implementadas

- ✅ **Logging Estruturado**: Registro completo de todas as operações para auditoria
- ✅ **Validação Robusta**: Verificação de integridade de todos os dados de entrada
- ✅ **Tratamento de Erros**: Mensagens claras e detalhadas de erro
- ✅ **Interface Amigável**: Seleção gráfica de arquivos via tkinter
- ✅ **Arquivos de Exemplo**: Geração automática de dados de teste
- ✅ **Código Modular**: Funções bem organizadas e documentadas
- ✅ **Performance Otimizada**: Operações vetorizadas com pandas/numpy

## Requisitos

### Software Necessário

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### Dependências

```bash
pip install -r requirements.txt
```

Pacotes instalados:
- `pandas>=2.0.0` - Manipulação de dados
- `numpy>=1.24.0` - Cálculos numéricos
- `openpyxl>=3.1.0` - Leitura/escrita de arquivos Excel

## Estrutura dos Arquivos de Entrada

### 1. historico_vendas.xlsx

Histórico de vendas passadas.

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| COD_CLIENTE | String | Código do cliente |
| CLIENTE | String | Nome do cliente |
| SKU | String | Código do produto |
| VOLUME | Numérico | Volume vendido |
| REP | String | Código do representante |

**Exemplo:**
```
COD_CLIENTE | CLIENTE    | SKU  | VOLUME | REP
101         | Cliente A  | P001 | 150    | REP01
102         | Cliente B  | P001 | 100    | REP02
```

### 2. orcado.xlsx

Metas orçadas por SKU.

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| SKU | String | Código do produto |
| VOL_FAT | Numérico | Volume orçado (meta) |
| RECEITA | Numérico | Receita orçada (meta) |

**Exemplo:**
```
SKU  | VOL_FAT | RECEITA
P001 | 500     | 50000
P002 | 600     | 72000
```

### 3. estrutura_comercial.xlsx

Relacionamento entre representantes e gerentes.

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| REP | String | Código do representante |
| GERENTE | String | Código do gerente |

**Exemplo:**
```
REP   | GERENTE
REP01 | GER01
REP02 | GER01
REP03 | GER02
```

### 4. grandes_contas.xlsx

Clientes estratégicos com tratamento especial.

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| CLIENTE | String | Nome do cliente |
| PERC_KA | Numérico | Percentual de redução (0-1) |

**Exemplo:**
```
CLIENTE   | PERC_KA
Cliente A | 0.3
```

**Nota**: PERC_KA = 0.3 significa que 30% da meta deste cliente será retirada (meta reduzida em 30%).

## Como Usar

### Opção 1: Arquivos Locais (Recomendado)

1. Prepare os 4 arquivos Excel com os nomes exatos:
   - `historico_vendas.xlsx`
   - `orcado.xlsx`
   - `estrutura_comercial.xlsx`
   - `grandes_contas.xlsx`

2. Coloque os arquivos na mesma pasta do script `distribuicao_metas.py`

3. Execute o script:
```bash
python distribuicao_metas.py
```

### Opção 2: Seleção Interativa

1. Execute o script sem os arquivos na pasta:
```bash
python distribuicao_metas.py
```

2. Janelas de diálogo irão abrir para você selecionar cada arquivo

### Opção 3: Arquivos de Exemplo

1. Execute o script sem os arquivos:
```bash
python distribuicao_metas.py
```

2. Se cancelar a seleção, arquivos de exemplo serão criados automaticamente

3. Execute o script novamente para usar os exemplos

## Arquivos de Saída

O script gera um arquivo Excel com timestamp:

**Exemplo**: `RESULTADO_METAS_20260314_153045.xlsx`

### Abas Geradas

#### 1. Metas_Detalhado

Todas as metas distribuídas com detalhamento completo.

**Colunas:**
- `SKU` - Código do produto
- `COD_CLIENTE` - Código do cliente
- `CLIENTE` - Nome do cliente
- `REP` - Representante
- `VOLUME` - Volume histórico
- `PARTICIPACAO` - Percentual de participação
- `VOL_FAT` - Volume orçado (total do SKU)
- `RECEITA` - Receita orçada (total do SKU)
- `META_VOLUME` - Meta de volume distribuída
- `META_RECEITA` - Meta de receita distribuída
- `PERC_KA` - Percentual de grande conta
- `META_VOLUME_ORIGINAL` - Meta antes do ajuste de KA
- `META_RECEITA_ORIGINAL` - Meta antes do ajuste de KA

#### 2. Metas_por_REP

Metas agregadas por representante e SKU.

**Colunas:**
- `REP` - Representante
- `SKU` - Código do produto
- `META_VOLUME` - Meta total de volume
- `META_RECEITA` - Meta total de receita
- `GERENTE` - Gerente responsável

#### 3. Resumo_SKU

Comparação entre orçado e distribuído por SKU.

**Colunas:**
- `SKU` - Código do produto
- `VOL_FAT` - Volume orçado
- `RECEITA` - Receita orçada
- `META_VOLUME` - Volume distribuído
- `META_RECEITA` - Receita distribuída
- `DIFF_VOLUME` - Diferença (distribuído - orçado)
- `DIFF_RECEITA` - Diferença (distribuído - orçado)
- `PERC_ATINGIDO_VOLUME` - % de distribuição do volume
- `PERC_ATINGIDO_RECEITA` - % de distribuição da receita

## Logs

O sistema gera dois tipos de logs:

### 1. Log em Tela (Console)

Mensagens em tempo real durante a execução:
```
2026-03-14 15:30:45 - INFO - ============================================================
2026-03-14 15:30:45 - INFO - SISTEMA DE DISTRIBUIÇÃO DE METAS COMERCIAIS
2026-03-14 15:30:45 - INFO - ============================================================
2026-03-14 15:30:46 - INFO - ✅ Todos os arquivos encontrados localmente
2026-03-14 15:30:47 - INFO - Carregando histórico de vendas...
...
```

### 2. Arquivo de Log

Arquivo permanente com timestamp: `distribuicao_metas_20260314_153045.log`

Contém todo o histórico de execução para auditoria.

## Lógica de Negócio

### 1. Cálculo de Participação

Para cada combinação de (SKU, Cliente, Representante):

```
Participação = Volume do Cliente no SKU / Volume Total do SKU
```

Normalização para garantir soma = 100% por grupo.

### 2. Distribuição de Metas

```
Meta Volume = Participação × Volume Orçado do SKU
Meta Receita = Participação × Receita Orçada do SKU
```

### 3. Ajuste de Arredondamento

Se a soma das metas distribuídas ≠ orçado (diferença > 0.01):
- A diferença é ajustada no cliente com maior meta do SKU
- Garante que soma exata = orçado

### 4. Grandes Contas

Para clientes na tabela de grandes contas:

```
Meta Ajustada = Meta Original × (1 - PERC_KA)
```

**Exemplo**: Se PERC_KA = 0.3 (30%):
- Meta original: 100
- Meta ajustada: 100 × (1 - 0.3) = 70

### 5. SKUs sem Histórico

Para produtos novos (no orçado mas sem histórico):
- Meta distribuída igualmente entre todos os representantes
- `META_POR_REP = Volume Orçado / Número de Representantes`

## Validações Realizadas

### Histórico de Vendas
- ✅ Colunas obrigatórias presentes
- ✅ Não está vazio
- ⚠️ Alerta para volumes negativos

### Orçado
- ✅ Colunas obrigatórias presentes
- ✅ Não está vazio
- ⚠️ Alerta para valores negativos

### Estrutura Comercial
- ✅ Colunas obrigatórias presentes
- ✅ Não está vazia

### Grandes Contas
- ✅ Colunas obrigatórias presentes
- ⚠️ Alerta para percentuais fora de 0-1

## Solução de Problemas

### Erro: "Colunas faltando no histórico"

**Causa**: Arquivo histórico sem colunas obrigatórias

**Solução**: Verifique se o Excel tem as colunas: COD_CLIENTE, CLIENTE, SKU, VOLUME, REP

### Erro: "Falha na validação dos dados"

**Causa**: Dados inconsistentes nos arquivos

**Solução**: Verifique os logs para identificar qual arquivo tem problema

### Erro: "FileNotFoundError"

**Causa**: Arquivos não encontrados e seleção cancelada

**Solução**:
1. Coloque os arquivos na pasta do script, OU
2. Use a seleção interativa, OU
3. Deixe criar arquivos de exemplo

### Aviso: "Encontrados valores negativos"

**Causa**: Dados de entrada com valores negativos

**Solução**: Revise os dados de origem. Valores negativos são convertidos para 0.

## Exemplos de Uso

### Caso 1: Primeira Execução com Arquivos de Exemplo

```bash
# Execute sem arquivos na pasta
python distribuicao_metas.py

# Sistema cria arquivos de exemplo automaticamente
# Execute novamente
python distribuicao_metas.py
```

### Caso 2: Execução com Arquivos Reais

```bash
# 1. Prepare os arquivos na pasta:
#    - historico_vendas.xlsx
#    - orcado.xlsx
#    - estrutura_comercial.xlsx
#    - grandes_contas.xlsx

# 2. Execute
python distribuicao_metas.py

# 3. Resultado gerado: RESULTADO_METAS_YYYYMMDD_HHMMSS.xlsx
```

### Caso 3: Seleção Manual de Arquivos

```bash
# Execute sem arquivos locais
python distribuicao_metas.py

# Selecione cada arquivo quando solicitado
# Resultado gerado automaticamente
```

## Estrutura do Código

```
distribuicao_metas.py
│
├── DataValidator           # Classe de validação
│   ├── validate_historico()
│   ├── validate_orcado()
│   ├── validate_estrutura()
│   └── validate_grandes_contas()
│
├── Funções de I/O
│   ├── select_files_interactive()
│   ├── create_sample_files()
│   └── load_data_flexible()
│
├── Funções de Cálculo
│   ├── calculate_participation()
│   ├── distribute_targets()
│   ├── adjust_rounding()
│   ├── handle_grandes_contas()
│   └── handle_no_history()
│
├── Funções de Agregação
│   ├── aggregate_by_rep()
│   └── generate_summary_report()
│
└── main()                  # Função principal
```

## Contribuindo

Este código foi desenvolvido com base em análise de requisitos de negócio.

Sugestões de melhorias:
1. Adicionar interface web (Streamlit/Dash)
2. Implementar distribuição por região geográfica
3. Adicionar análise de sazonalidade
4. Criar dashboard de visualização
5. Integração com banco de dados

## Licença

Este código é fornecido como exemplo educacional e pode ser adaptado para uso comercial.

## Suporte

Para dúvidas ou problemas:
1. Verifique os logs gerados
2. Consulte a seção "Solução de Problemas"
3. Revise as validações de dados

---

**Versão**: 1.0
**Data**: Março 2026
**Desenvolvido com**: Python 3.x + Pandas + NumPy
