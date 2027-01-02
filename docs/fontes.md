# Fontes de dados

## IBAMA: Termos de Embargo

- Dataset: https://dados.gov.br/dados/conjuntos-dados/fiscalizacao-termo-de-embargo
- Arquivo CSV (observado em jan/2027): https://stibamadadosabertosprd.blob.core.windows.net/dados-abertos/dados/TERMOS_DE_EMBARGO/TERMO_EMBARGO/termo_de_embargo.csv
- Formato: CSV, UTF-8, separador `;`, campos entre aspas, 52 colunas
- Atualização: frequente (campo `ULTIMA_ATUALIZACAO_RELATORIO`)
- Chave única: `SEQ_TAD`

### Campos principais

| Campo | Uso |
| --- | --- |
| SEQ_TAD | Chave primária do termo |
| NUM_TAD, SER_TAD | Número e série impressos no termo |
| DES_STATUS_FORMULARIO | Lavrado, Cancelado, Substituído, Excluído |
| SIT_CANCELADO | S ou N |
| DAT_EMBARGO | Data do embargo |
| NOME_EMBARGADO | Nome do embargado |
| CPF_CNPJ_EMBARGADO | CPF (11 dígitos) ou CNPJ (14), sem máscara |
| COD_MUNICIPIO, MUNICIPIO, UF | Localização |
| QTD_AREA_EMBARGADA | Área em hectares (vírgula decimal) |
| GEOM_AREA_EMBARGADA | Geometria em WKT |
| SIT_DESEMBARGO, DAT_DESEMBARGO | Desembargo |
| SEQ_AUTO_INFRACAO, NUM_AUTO_INFRACAO | Vínculo com o auto de infração |
| DAT_ULT_ALTERACAO | Última alteração (coleta incremental) |

### Problemas encontrados

- Datas impossíveis (anos 2925 e 2090 na amostra)
- Área com vírgula decimal; latitude e longitude com ponto
- CPF/CNPJ sem máscara e possível perda de zeros à esquerda
- Geometria grande em WKT
- Textos longos (possível quebra de linha dentro do campo)
- Quantidade de registros com geometria inconsistente ainda a medir
- 3.007 de 117.744 linhas (cerca de 2,6%) não têm `SEQ_TAD` e são ignoradas, pois é a chave do registro
- Geometrias com erro na fonte (ex.: anel aberto): o registro é gravado sem geometria
- Geometrias simplificadas na carga (tolerância de ~11 m) para reduzir o tamanho do banco (72 MB para ~114 mil registros)


### Decisões

- Gravação por upsert em `SEQ_TAD` (sem duplicar)
- Leitura com parser CSV real
- Datas fora de 1990 até hoje viram nulas e são sinalizadas
- Geometria em PostGIS
- Embargo ativo: status `Lavrado`, não cancelado e sem desembargo (validado em jan/2027: 90.615 de 114.737 registros). Reflete o registro do IBAMA, não uma verificação em campo
- Checagem de fornecedores e exibição pública apenas por CNPJ; nome e CPF de pessoa física não são exibidos

## IBAMA: Autos de Infração

A mapear.

## MapBiomas Alerta

- API GraphQL v2: https://plataforma.alerta.mapbiomas.org/api/v2/graphql
- Token via mutation `signIn` com conta da plataforma (sem conta de serviço)
- Política de uso da API: a verificar