# Enade Analytics — Business Intelligence

# Autores: Kauan F. Molodowski, Leandro B. Prado, Lucas G. Zolrze, Luiz F. L. Teixeira & Nathan G. Cruz 

Projeto acadêmico de Business Intelligence desenvolvido para a disciplina de **Business Intelligence**, do curso de **Gestão da Tecnologia da Informação**.

O Enade Analytics tem como objetivo aplicar conceitos de integração, organização, análise e visualização de dados por meio da construção de uma solução de BI, utilizando como contexto o desempenho de estudantes em questões relacionadas à área de Tecnologia da Informação.

## Sobre o projeto

O projeto contempla o desenvolvimento de uma solução de Business Intelligence, desde a estruturação do banco de dados transacional (OLTP) até a construção de um Data Warehouse (DW), execução do processo ETL e elaboração de dashboards no Power BI.

A solução permite analisar o desempenho dos estudantes, identificar questões com maiores e menores índices de acerto, comparar resultados por eixo temático e observar indicadores relacionados ao tempo de resposta.

## Objetivos

- Desenvolver uma estrutura de banco de dados relacional para armazenamento das respostas.
- Implementar um processo ETL para extração, validação, transformação e carga dos dados.
- Construir um Data Warehouse utilizando modelagem dimensional.
- Aplicar conceitos de modelo estrela (Star Schema).
- Criar indicadores e métricas para análise de desempenho.
- Desenvolver dashboards interativos no Power BI.
- Demonstrar a aplicação prática de conceitos de Business Intelligence.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| MySQL | Banco de dados relacional OLTP e Data Warehouse |
| Python | Desenvolvimento do processo ETL |
| Pandas | Manipulação e transformação dos dados |
| MySQL Connector/Python | Conexão entre Python e MySQL |
| Power BI Desktop | Modelagem analítica e criação dos dashboards |
| Power BI Service | Publicação e compartilhamento do relatório |
| SQL | Criação de tabelas, consultas, views e validações |

## Arquitetura da solução

O fluxo de processamento foi organizado nas seguintes etapas:

1. **Preparação dos dados:** criação da base de dados utilizada para simular respostas dos estudantes.
2. **Banco OLTP:** armazenamento das informações de estudantes, questões e respostas.
3. **Processo ETL:** extração dos dados do OLTP, validação das informações, transformação e carga no Data Warehouse.
4. **Data Warehouse:** organização dos dados em um modelo dimensional.
5. **Power BI:** construção de indicadores, análises e dashboards interativos.

```text
Dados simulados
      |
      v
Banco de dados OLTP
      |
      v
Processo ETL (Python)
      |
      v
Data Warehouse (MySQL)
      |
      v
Power BI
      |
      v
Dashboards e indicadores
```

## Banco de dados OLTP

O banco transacional foi desenvolvido em MySQL e estruturado para armazenar os dados utilizados na análise.

Principais estruturas:

- `estudante`: informações dos estudantes participantes da simulação.
- `questao`: cadastro das questões e seus respectivos eixos temáticos.
- `stg_respostas`: estrutura de apoio para preparação dos dados.
- `resposta`: armazenamento das respostas registradas.
- `vw_resultado_respostas`: view utilizada para consolidar informações das respostas.

## Processo ETL

O processo ETL foi desenvolvido em Python e organizado em etapas:

- **Extract:** extração dos dados do banco OLTP.
- **Validation:** verificação de integridade, consistência, duplicidades, campos obrigatórios e relacionamentos.
- **Transform:** preparação dos dados e geração das chaves substitutas utilizadas no modelo dimensional.
- **Load:** carga das dimensões e da tabela fato no Data Warehouse.
- **DW Validation:** conferência dos dados carregados e reconciliação dos resultados entre OLTP e DW.
- **Export:** exportação das tabelas do Data Warehouse em arquivos CSV para utilização no Power BI.

## Data Warehouse — Modelo dimensional

O Data Warehouse foi desenvolvido em MySQL utilizando o modelo estrela (Star Schema).

### Tabelas dimensão

- `dim_estudante`: informações dos estudantes.
- `dim_questao`: informações das questões e gabaritos preliminares.
- `dim_assunto`: assuntos e eixos temáticos.
- `dim_tempo`: informações temporais relacionadas às respostas.

### Tabela fato

- `fato_resposta`: armazena os registros das respostas, incluindo estudante, questão, assunto, tempo, alternativa selecionada e indicador de acerto.

O modelo dimensional permite realizar análises por estudante, questão, assunto, eixo temático e período.

## Dashboard — Power BI

O relatório foi organizado em três páginas analíticas:

### 1. Visão Geral

Apresenta os principais indicadores do projeto, permitindo uma visão consolidada dos resultados.

Indicadores contemplados:
- Total de respostas.
- Total de acertos e erros.
- Taxa de acerto e erro.
- Quantidade de estudantes.
- Tempo médio de resposta.
- Desempenho por eixo temático.
- Desempenho por questão.

### 2. Análise das Questões

Permite avaliar o comportamento das respostas por questão.

Análises contempladas:
- Percentual de acertos por questão.
- Classificação de dificuldade.
- Alternativas selecionadas pelos estudantes.
- Identificação de distratores.
- Comparação entre questões com maiores e menores índices de acerto.

### 3. Análise dos Estudantes

Apresenta o desempenho individual e comparativo dos participantes.

Análises contempladas:
- Ranking de desempenho.
- Quantidade de acertos por estudante.
- Média de desempenho.
- Nota em escala de 0 a 10.
- Identificação dos estudantes com desempenho igual ou superior a 60%.
- Comparação de resultados por eixo temático.

## Resultados gerais

A base de dados utilizada no projeto contempla:

| Indicador | Resultado |
|---|---:|
| Estudantes | 30 |
| Questões | 15 |
| Respostas | 450 |
| Acertos | 299 |
| Erros | 151 |
| Taxa geral de acerto | 66,44% |
| Taxa geral de erro | 33,56% |
| Tempo médio de resposta | 80,69 segundos |
| Média de acertos por estudante | 9,97 |
| Nota média na escala de 0 a 10 | 6,64 |

Esses indicadores representam os resultados da base simulada utilizada para fins acadêmicos.

## Estrutura do repositório

A organização dos arquivos pode seguir a seguinte estrutura:

```text
Enade-Analytics/
│
├── Etapa_1_Preparacao_Dados/
│   └── Arquivos da preparação dos dados
│
├── Etapa_2_OLTP/
│   └── Scripts SQL do banco transacional
│
├── Etapa_3_ETL/
│   ├── etl.py
│   ├── config.py
│   └── requirements.txt
│
├── Etapa_4_DW/
│   ├── Enade_Analytics_Etapa_4_DW.sql
│   └── dw_export/
│       └── Arquivos CSV exportados
│
├── Etapa_5_Power_BI/
│   ├── Arquivo do relatório Power BI (.pbix)
│   └── Materiais e evidências do dashboard
│
└── README.md
```

*Observação: a estrutura acima é uma sugestão de organização. Os nomes das pastas devem corresponder aos arquivos efetivamente publicados no repositório.*

## Como executar o projeto

Para reproduzir o ambiente:

1. Instale o MySQL Server e o Python.
2. Crie o banco OLTP utilizando o script SQL disponibilizado.
3. Configure as credenciais de conexão no arquivo `config.py` ou `.env`, conforme a implementação do ETL.
4. Instale as dependências Python:

```bash
pip install -r requirements.txt
```

5. Execute o script SQL de criação do Data Warehouse.
6. Execute o processo ETL:

```bash
python etl.py
```

7. Abra o arquivo `.pbix` no Power BI Desktop ou utilize os arquivos CSV exportados para carregar os dados.
8. Atualize as conexões e consulte os dashboards.

## Considerações sobre os dados

**Importante:** os dados utilizados neste projeto são sintéticos, gerados para fins acadêmicos e demonstração de conceitos de Business Intelligence. Não representam respostas reais de estudantes nem resultados oficiais do ENADE.

O gabarito utilizado possui caráter preliminar e foi adotado como referência para a simulação dos cálculos de desempenho. Portanto, os indicadores apresentados não devem ser interpretados como resultados oficiais do INEP.

Os identificadores dos estudantes foram utilizados de forma anonimizada na base de dados.

## Aprendizados e competências desenvolvidas

O desenvolvimento do Enade Analytics proporcionou a aplicação prática de conhecimentos relacionados a:

- Business Intelligence e análise de dados.
- Modelagem de bancos de dados relacionais.
- Linguagem SQL e MySQL.
- Modelagem dimensional e Data Warehouse.
- Desenvolvimento de processos ETL com Python.
- Validação e qualidade de dados.
- Criação de indicadores e medidas analíticas.
- Visualização de dados e desenvolvimento de dashboards com Power BI.

## Autoria

Projeto acadêmico desenvolvido como atividade da disciplina **Business Intelligence**, do curso de **Gestão da Tecnologia da Informação**.

**Enade Analytics — Transformando dados em informações para apoiar a análise de desempenho acadêmico.**
