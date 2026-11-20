# 06 – Documentação Técnica do MVP – Parte 1

## 1. Sobre o projeto

Este MVP é a primeira versão do sistema de controle de calibração da Schulz S.A. Nas atividades anteriores, o grupo trabalhou com o levantamento das informações e a modelagem do banco. Nesta etapa, começamos a transformar essa ideia em um programa usando Python.

O objetivo é cadastrar técnicos, equipamentos e medições, além de consultar os resultados das calibrações.

## 2. Linguagem e ferramentas

Foi escolhida a linguagem **Python**, que é uma das opções permitidas no roteiro. Para o banco foi utilizado o módulo `sqlite3`, que já faz parte do Python, então não é necessário instalar uma biblioteca extra.

## 3. Classes desenvolvidas

**Tecnico:** representa o profissional que realiza a calibração. Guarda matrícula, nome e setor.

**Equipamento:** representa o instrumento que será calibrado. Guarda código TAG, descrição e fabricante.

**Medicao:** representa cada parâmetro avaliado durante a calibração. Guarda data, valor nominal, limites de tolerância, valor obtido, erro, incerteza e status. Essa classe calcula o erro e verifica se o resultado está dentro dos limites.

**ConexaoBanco:** cuida da conexão com o SQLite, da criação das tabelas e da execução dos comandos SQL.

## 4. Organização das classes (UML em texto)

```text
ConexaoBanco
  conectar()
  criar_tabelas()
  executar()
  consultar()

Tecnico
  matricula, nome, setor
  salvar(), listar(), atualizar(), excluir()

Equipamento
  codigo_tag, descricao, fabricante
  salvar(), listar(), atualizar(), excluir()

Medicao
  data_calibracao, parametro, valor_nominal
  tolerancia_minima, tolerancia_maxima
  valor_obtido, erro, incerteza, status
  validar_status(), salvar(), listar(), atualizar(), excluir()
```

## 5. Banco de dados

Foram mantidas as três tabelas previstas na atividade anterior e citadas no roteiro AV03:

- `tecnicos`: informações dos profissionais;
- `equipamentos`: informações dos instrumentos;
- `medicoes`: resultados das calibrações.

A tabela `medicoes` possui as chaves estrangeiras `id_tecnico` e `id_equipamento`, ligando cada resultado ao técnico e ao equipamento utilizados.

## 6. Operações CRUD

O código possui operações para inserir, consultar, atualizar e excluir dados. Essas operações são conhecidas como CRUD: Create, Read, Update e Delete. Também foram utilizados parâmetros `?` nas consultas SQL, evitando montar comandos juntando diretamente os textos informados.

## 7. Regra de validação da medição

O erro é calculado pela fórmula:

`erro = valor_obtido - valor_nominal`

Depois, o programa verifica se o valor obtido está entre a tolerância mínima e a máxima. Se estiver dentro do intervalo, o status será `APROVADO`; se ficar fora, será `REPROVADO`.

Exemplo: para um intervalo de 9,90 até 10,10, o valor 10,02 é aprovado. Já o valor 10,15 é reprovado.

Essa regra é uma demonstração simplificada. A regra final deve ser conferida com o procedimento metrológico oficial utilizado pela empresa.

## 8. Tratamento de erros

As operações do banco possuem tratamento de exceções. Por exemplo, o sistema informa quando ocorre uma duplicidade de matrícula ou código TAG, quando existe algum problema em uma consulta ou quando um relacionamento impede uma exclusão.

## 9. Demonstração do funcionamento

Ao executar `05_main.py`, o programa cria o banco e as tabelas caso ainda não existam, cadastra um técnico e um equipamento de exemplo, inclui duas medições de teste (uma aprovada e outra reprovada) e faz uma consulta usando `JOIN` para mostrar os dados relacionados no terminal.

O programa verifica se os cadastros e medições de exemplo já existem, evitando duplicar esses registros em novas execuções.

## 10. Como executar

1. Coloque `04_classes.py` e `05_main.py` na mesma pasta.
2. Abra a pasta no VS Code.
3. Abra o terminal e execute:

```bash
python 05_main.py
```

O arquivo `schulz_calibracao.db` será criado automaticamente.

## 11. Considerações finais

Com essa etapa, o projeto passa da modelagem para uma primeira versão funcional. Ainda é um sistema simples, mas já demonstra o cadastro das informações, a validação de uma medição e a consulta dos dados relacionados. Em próximas etapas, o sistema poderá receber telas e outras funcionalidades.
