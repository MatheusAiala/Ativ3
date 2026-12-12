# 01 — Organização dos Dados (Modelo Conceitual Simplificado)

## Objetivo
O banco de dados proposto atende ao processo de calibração de dispositivos de controle da Schulz S.A. e substitui a troca manual de informações entre planilhas Excel e documentos de certificado. O modelo foi elaborado com três entidades principais: **Técnico/Solicitante**, **Equipamento** e **Medição**.

## 1. Entidade Técnico/Solicitante
Esta entidade reúne as pessoas e setores envolvidos no processo. O campo `tipo_papel` diferencia o técnico executante, o signatário autorizado e o solicitante interno. Assim, um mesmo cadastro pode ser relacionado a diferentes atividades sem repetir nome, setor e demais dados em cada medição. O técnico executante realiza as medições; o signatário autorizado confere e homologa os resultados; e o solicitante identifica o setor cliente, como Usinagem I.

## 2. Entidade Equipamento
Armazena os dados de identificação do dispositivo de controle, como código, denominação e fabricante. Também mantém os dados do padrão metrológico utilizado, seu certificado, validade e procedimento aplicável. O código do instrumento funciona como identificador de negócio e evita que o mesmo equipamento seja cadastrado várias vezes com grafias diferentes. A validade do padrão permite verificar se ele estava válido na data da calibração.

## 3. Entidade Medição
Registra cada parâmetro avaliado em uma calibração, vinculado a um equipamento e aos responsáveis cadastrados. Guarda data da calibração, parâmetro, valor nominal, tolerâncias positiva e negativa, valor obtido, erro calculado, incerteza, status e número do certificado. O erro deve obedecer à regra `valor obtido - valor nominal`. O status individual registra se o parâmetro foi aprovado ou reprovado.

## Relacionamentos
- Um registro de Técnico/Solicitante pode estar associado a várias medições, conforme seu papel no processo.
- Um Equipamento pode possuir várias medições ao longo do tempo.
- Cada Medição pertence a um único Equipamento e referencia os responsáveis cadastrados.
- As chaves estrangeiras garantem que uma medição não seja gravada para um equipamento ou responsável inexistente.

## Por que evitar dados duplicados?
A repetição de nomes de técnicos, setores, fabricantes e equipamentos em cada linha aumenta o risco de divergências de escrita, como espaços extras, abreviações e variações de nomenclatura. Quando uma informação muda, seria necessário corrigir várias linhas, o que favorece inconsistências. Com cadastros centralizados, cada pessoa e equipamento é registrado uma vez e referenciado por identificadores.

A normalização também reduz o tamanho do banco e facilita consultas históricas. É possível localizar todas as medições de um equipamento, identificar quem executou ou aprovou cada ensaio e recuperar os dados usados em um certificado. As chaves primárias identificam unicamente os registros; as chaves estrangeiras preservam os relacionamentos; e restrições `NOT NULL`, `UNIQUE` e `CHECK` ajudam a impedir dados inválidos.

## Regras consideradas
1. A data é armazenada no padrão ISO `AAAA-MM-DD`.
2. Valores metrológicos são armazenados como `REAL` no SQLite.
3. O erro é calculado como valor obtido menos valor nominal.
4. A aprovação individual considera o erro dentro do intervalo de tolerância.
5. A data da calibração deve ser menor ou igual à validade do padrão.
6. A chave composta equipamento + data + parâmetro impede duplicidade do mesmo parâmetro no mesmo ensaio.
7. Um certificado identifica o conjunto de medições do ensaio; por isso, seu número pode aparecer em várias linhas de parâmetros.
8. A regra geral do processo informa que o certificado é não conforme se qualquer um dos 14 parâmetros estiver fora da tolerância. O banco registra o status de cada parâmetro para permitir essa consolidação pela aplicação.

## Limitação da entrega
O material de diagnóstico descreve 14 parâmetros avaliados, mas não apresenta a lista completa dos nomes dos 14 parâmetros nem o script Python citado no roteiro. Por isso, o modelo armazena cada parâmetro como registro na tabela `medicao`, sem inventar nomes ausentes. A aplicação poderá inserir os 14 registros correspondentes a cada ensaio.
