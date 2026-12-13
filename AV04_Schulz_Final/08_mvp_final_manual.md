# 08_mvp_final_manual.md — AV04 Schulz S.A.

## 1. Objetivo
Finalizar o MVP da AV03 com interface simples para o técnico, importação e saneamento de planilhas, gravação no SQLite, consulta relacional e emissão de certificado com resultado APROVADO/REPROVADO.

## 2. Continuidade da AV03
A solução mantém Python, SQLite e as classes originais `Tecnico`, `Equipamento`, `Medicao` e `ConexaoBanco` de `04_classes.py`. O programa AV03 (`05_main.py`) foi a base da consulta relacional e dos dados de demonstração. A AV04 acrescenta o módulo integrado `07_gerador_certificado.py`, que importa as classes existentes e utiliza as mesmas tabelas `tecnicos`, `equipamentos` e `medicoes`.

## 3. Arquitetura final e fluxo
```text
Planilha CSV/XLSX
       |
       v
Interface Tkinter (seleção do ficheiro)
       |
       v
ETL: normalização dos cabeçalhos, espaços, datas e decimais
       |
       v
Validação dos campos obrigatórios e duplicidades
       |
       v
Classes AV03 (Tecnico / Equipamento / Medicao)
       |
       v
SQLite: tecnicos + equipamentos + medicoes
       |
       v
Consulta SQL com JOIN (equipamento + técnico + medições)
       |
       v
Cálculo/resultado APROVADO ou REPROVADO
       |
       v
Certificado PDF demonstrativo
```

## 4. Módulos implementados
- `04_classes.py`: classes e persistência SQLite originais da AV03.
- `07_gerador_certificado.py`: interface Tkinter, leitura CSV/XLSX, higienização, validação, consulta JOIN e emissão PDF.
- `requirements.txt`: bibliotecas necessárias para Excel, PDF e empacotamento.
- `build_windows.bat`: instalação de dependências e geração do executável via PyInstaller.

## 5. Regras de saneamento e validação
1. Normalização dos cabeçalhos para maiúsculas e sublinhados.
2. Remoção de espaços excedentes nos campos textuais.
3. Conversão de datas para `AAAA-MM-DD` (entrada `DD/MM/AAAA` ou ISO).
4. Conversão de decimais com vírgula para números.
5. Rejeição de linhas sem TAG, data, parâmetro ou valores numéricos obrigatórios.
6. Verificação de tolerância mínima menor ou igual à máxima.
7. Ignorar duplicidades para o mesmo equipamento, técnico, data e parâmetro.
8. Registo das linhas rejeitadas em `logs/erros_importacao.txt`.

## 6. Regra de negócio AV03
A classe `Medicao` calcula `erro = valor_obtido - valor_nominal`. Conforme a documentação da AV03, compara o valor obtido com os limites absolutos: `tolerancia_minima <= valor_obtido <= tolerancia_maxima`. Dentro do intervalo, `APROVADO`; fora, `REPROVADO`. O resultado final do certificado é `REPROVADO` quando pelo menos uma medição do equipamento/data estiver reprovada.

## 7. Manual de utilização
1. Abrir `Schulz_Calibracao.exe` no Windows, ou executar o `.py` no ambiente de desenvolvimento.
2. Clicar em **Importar planilha** e selecionar CSV ou XLSX.
3. Conferir o resumo de importadas/rejeitadas; linhas com problemas são registadas em `logs`.
4. Consultar os resultados na tabela principal.
5. Clicar em **Gerar certificado**, escolher equipamento/data e clicar em **Emitir PDF**.
6. O PDF é guardado na pasta `certificados`.
7. O banco `schulz_calibracao.db` fica na pasta da aplicação.

## 8. Formato de entrada
Cabeçalhos recomendados: `MATRICULA`, `TECNICO`, `SETOR`, `CODIGO_TAG`, `DESCRICAO`, `FABRICANTE`, `DATA_CALIBRACAO`, `PARAMETRO`, `VALOR_NOMINAL`, `TOLERANCIA_MINIMA`, `TOLERANCIA_MAXIMA`, `VALOR_OBTIDO`, `INCERTEZA`. O sistema também reconhece aliases definidos no código. CSV pode usar ponto e vírgula e vírgula decimal.

## 9. Plano de testes e evidências
| Teste | Entrada | Resultado esperado/obtido |
|---|---|---|
| T01 | 62P_POSICAO 1: nominal 10,00; limites 9,90–10,10; obtido 10,02 | APROVADO |
| T02 | 62P_POSICAO 2: nominal 20,00; limites 19,90–20,10; obtido 20,15 | REPROVADO |
| T03 | Reimportar mesma planilha | Duplicidades ignoradas |
| T04 | Campo numérico vazio | Linha rejeitada e log criado |
| T05 | Limite mínimo maior que máximo | Linha rejeitada |
| T06 | Certificado com uma medição reprovada | Resultado global REPROVADO |

## 10. Geração do executável Windows
1. Utilizar um computador Windows com Python instalado.
2. Descompactar o projeto numa pasta.
3. Executar `build_windows.bat`.
4. O PyInstaller cria `dist/Schulz_Calibracao/Schulz_Calibracao.exe` com os ficheiros necessários.
5. Testar a aplicação num Windows sem ambiente Python de desenvolvimento antes de distribuir.

## 11. Limitações e pontos de validação
O certificado emitido é um relatório demonstrativo do MVP, não um certificado metrológico oficial homologado. A AV03 descreve uma regra simplificada e indica que a regra final deve ser conferida com o procedimento metrológico oficial da empresa. Os ficheiros AV03 fornecidos contêm dois registos de exemplo e não a lista completa de parâmetros nem um modelo oficial de certificado; por isso, não foram inventados parâmetros ou campos oficiais. O empacotamento `.exe` deve ser efetivamente executado em Windows; não é possível validar o binário Windows neste ambiente Linux.

## 12. Conclusão
A AV04 integra o núcleo POO e SQLite da AV03 com ingestão e saneamento de planilhas, interface de operação, consulta JOIN, emissão PDF e script de build Windows, mantendo as três tabelas originais e tornando o fluxo demonstrável ponta a ponta.
