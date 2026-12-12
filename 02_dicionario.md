# 02 — Dicionário de Dados do Sistema

Os tipos seguem a implementação SQLite. Datas são armazenadas como `TEXT` no formato ISO 8601 (`AAAA-MM-DD`), pois o SQLite não possui tipo DATE nativo. Os campos numéricos de medição usam `REAL`.

| Campo | Tipo SQLite | Chave | Aceita nulo? | Descrição / regra |
|---|---|---|---|---|
| id_pessoa | INTEGER | PK | Não | Identificador único do técnico/solicitante. |
| nome | TEXT | — | Não | Nome da pessoa (ex.: José Alcides Rosa Junior). |
| tipo_papel | TEXT | — | Não | TÉCNICO, SIGNATÁRIO ou SOLICITANTE. |
| setor | TEXT | — | Sim | Setor solicitante (ex.: Usinagem I). |
| id_equipamento | INTEGER | PK | Não | Identificador interno do equipamento. |
| codigo_instrumento | TEXT | UNIQUE | Não | Código do dispositivo (ex.: 703.1208). |
| denominacao | TEXT | — | Não | Nome do instrumento/dispositivo de controle. |
| fabricante | TEXT | — | Sim | Fabricante; quando ausente, diagnóstico recomenda padrão NÃO CONSTA. |
| padrao_utilizado | TEXT | — | Não | Descrição do padrão/MMC (ex.: Carl Zeiss 500.011). |
| certificado_padrao | TEXT | — | Não | Número do certificado do padrão (ex.: 241120502390). |
| validade_padrao | TEXT (DATE) | — | Não | Data limite de validade do padrão, AAAA-MM-DD. |
| procedimento | TEXT | — | Não | Procedimento metrológico (ex.: ITL-0026 rev 2). |
| id_medicao | INTEGER | PK | Não | Identificador único do registro de medição. |
| numero_certificado | TEXT | — | Não | Número do certificado emitido (ex.: 00091/2026). |
| data_calibracao | TEXT (DATE) | — | Não | Data da realização da calibração, AAAA-MM-DD. |
| parametro | TEXT | — | Não | Parâmetro avaliado (ex.: 62P_POSICAO_1). |
| valor_nominal | REAL | — | Não | Valor nominal/projetado. |
| tolerancia_pos | REAL | — | Não | Limite superior (+). |
| tolerancia_neg | REAL | — | Não | Limite inferior (-). |
| valor_obtido | REAL | — | Não | Valor medido na MMC. |
| erro_calculado | REAL | — | Não | Diferença calculada: valor obtido − valor nominal. |
| status_parametro | TEXT | — | Não | APROVADO ou REPROVADO conforme tolerâncias. |
| incerteza_medicao | REAL | — | Não | Incerteza expandida (ex.: 0,002 mm). |
| id_tecnico | INTEGER | FK | Não | Pessoa que executou a medição. |
| id_signatario | INTEGER | FK | Não | Pessoa responsável pela aprovação/assinatura. |

## Observações de mapeamento
- `Solicitante`, `Técnico` e `Signatário` foram organizados em uma única entidade de pessoas, diferenciados por `tipo_papel`; isso evita repetir cadastros.
- Os campos de padrão e procedimento foram alocados em `equipamento`, pois identificam a referência metrológica usada para aquele dispositivo no modelo simplificado. Caso o padrão varie por ensaio, esses campos podem ser movidos para `medicao` em uma evolução do modelo.
- `erro_calculado` é armazenado para rastreabilidade, mas deve ser recalculado pela aplicação e validado contra `valor_obtido - valor_nominal`.
- A documentação de origem menciona 14 parâmetros por certificado, mas não fornece os 14 nomes. O campo `parametro` permite registrar cada um sem presumir valores não documentados.
