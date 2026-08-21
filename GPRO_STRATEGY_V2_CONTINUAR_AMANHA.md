# GPRO Strategy App V2 - Continuar Amanhã

## 1. Objetivo deste arquivo

Este documento preserva o estado do desenvolvimento da GPRO Strategy App V2 ao final da sessão de 20/08/2026. Deve ser lido integralmente antes de qualquer alteração futura.

## 2. Forma de trabalho obrigatória

Henrique não quer:

- snippets ou trechos para inserir manualmente;
- procurar partes do código;
- adivinhar nome ou destino de arquivo;
- CSS ou JavaScript embutidos em HTML;
- CSS dentro de Python;
- muitos passos operacionais misturados;
- alterações na V1;
- comandos para apagar pastas do projeto.

Henrique quer:

- arquivos completos para download;
- caminho exato de cada arquivo;
- indicação objetiva de criar ou substituir;
- pacotes completos preservando a estrutura de diretórios;
- comandos completos e curtos;
- testes antes da entrega;
- HTML, CSS e JavaScript rigorosamente separados;
- uma solicitação resultando em uma funcionalidade completa.

## 3. Identificação dos projetos

### V1

Linux:

```text
~/Documentos/gpro
```

Windows:

```text
E:\gpro_strategy_app
```

A V1 deve permanecer intacta como referência e contingência.

### V2

Linux:

```text
~/Documentos/gpro_strategy_v2
```

Windows planejado:

```text
E:\gpro-strategy-v2
```

Repositório privado:

```text
henriquebdv-lab/gpro-strategy-v2
```

Branch principal:

```text
main
```

## 4. Stack definida

- Python 3.11 ou superior;
- Flask;
- Flask-SQLAlchemy;
- Flask-Migrate/Alembic;
- SQLite inicialmente;
- openpyxl para importar a planilha comunitária;
- Jinja;
- CSS externo;
- JavaScript externo;
- compatibilidade obrigatória com Linux e Windows.

A V2 usa a porta `5001` para não conflitar com a V1 na porta `5000`.

## 5. Arquivos de referência anteriores

Os documentos anteriores continuam válidos:

- `README.md`;
- `GPRO_STRATEGY_V2_CONTINUAR_AQUI.md`;
- `GPRO_STRATEGY_V2_HISTORICO_PARA_COPILOT.md`;
- planilha `PLANILHA - TEMPORADA #112 09_Agosto_2026.xlsx`.

Este arquivo complementa os anteriores e registra os lotes gerados na sessão atual.

## 6. Lotes concluídos

### Lote 01 - Cliente da API

Implementado:

- cliente HTTP com autenticação Bearer;
- token somente no `.env`;
- timeout;
- tratamento de erros HTTP, autenticação, rede e JSON inválido;
- preservação do JSON bruto;
- checksum SHA-256;
- snapshot de próxima corrida, piloto, carro e clima;
- nenhum endpoint inventado.

### Lote 02 - Normalização

Implementado:

- temporada;
- número da corrida;
- próxima pista;
- atributos do piloto;
- carro;
- 11 peças;
- clima de Q1, Q2 e corrida;
- aliases de campos;
- preservação do nome original de cada campo da API;
- rejeição de dados obrigatórios ausentes ou inválidos.

### Lote 03 - Race Analysis

Implementado:

- importação do Race Analysis;
- validação de perfil, temporada e corrida;
- preservação do JSON bruto;
- prevenção de duplicidade;
- reprocessamento somente de forma explícita;
- unidade original obrigatória;
- percentual do tanque convertido com base em 180 L;
- `20% = 36 L`;
- valores já em litros não são reconvertidos;
- cálculo medido em L/volta e L/km;
- unidade desconhecida ou ausente é rejeitada.

### Lote 04 - Planilha e calibração

Implementado:

- importador da aba `Tracks`;
- catálogo JSON versionado;
- SHA-256 da planilha original;
- pista, voltas, distância, P/H/A, tempo de pit, setup-base, combustível seco e chuva, pneu e desgaste-base das 11 peças;
- resolução entre nome da API e nome canônico;
- aliases explícitos;
- pista desconhecida permanece com o nome da API;
- nenhum fallback silencioso para A1-Ring;
- calibração pessoal por perfil e métrica;
- somente observações comparáveis entram na calibração;
- uso da mediana dos fatores válidos;
- confiança baixa quando há poucos dados.

### Lote 05 - Setup e desgaste

Implementado:

- setup com asa dianteira, asa traseira, motor, freios, câmbio e suspensão;
- faixa baixa, recomendada e alta;
- sessão vinculada a perfil, temporada, corrida e pista;
- registro sequencial de até oito voltas;
- tempo da volta;
- erro do piloto;
- tempo líquido;
- volta válida ou inválida;
- comentário do piloto preservado;
- melhor volta líquida válida;
- melhor setup preservado;
- projeção de desgaste das 11 peças;
- origem, versão e confiança;
- nenhuma recomendação de peças baseada apenas em duração média genérica.

### Lote 06 - Primeira versão consolidada

Arquivo entregue:

```text
GPRO_STRATEGY_V2_PRIMEIRA_VERSAO_COMPLETA.tar.gz
```

SHA-256 registrado na entrega:

```text
7948ce569cf4e428528d4008062d331beaeaf4900b290a632952e363a7671e72
```

Implementado:

- módulos dos lotes 01 a 05 consolidados;
- configuração corrigida do SQLite;
- modelos `Profile`, `Track`, `Race`, `Measurement`, `CommunityModelVersion` e `Prediction`;
- perfil principal criado automaticamente;
- interface inicial semelhante em organização aos screenshots fornecidos, mas com identidade própria;
- fundo grafite e cores sem copiar a identidade da página de referência;
- azul para API;
- roxo para modelo comunitário;
- verde para dados medidos;
- amarelo para estimativas;
- laranja como cor principal;
- tela com pista, clima, pneus, estratégia, piloto, saída para o GPRO, setup e peças;
- campos ainda não calculados aparecem como pendentes, sem números inventados;
- endpoint `/health`;
- aplicação configurada na porta `5001`.

## 7. Separação obrigatória da interface

HTML:

```text
app/templates/base.html
app/templates/dashboard.html
```

CSS:

```text
app/static/css/base.css
app/static/css/dashboard.css
```

JavaScript:

```text
app/static/js/dashboard.js
```

Foi verificado que os templates não possuem:

- bloco `<style>`;
- JavaScript embutido;
- atributo `style=""`.

Essa regra deve continuar em todos os próximos módulos.

## 8. Regras de negócio que não podem ser quebradas

### Dados

- toda medição particular possui `profile_id`;
- dados possuem temporada e corrida;
- JSON bruto é preservado;
- fórmulas comunitárias possuem versão;
- unidades são explícitas;
- falhas da API não são ignoradas;
- nenhuma chave da API vai para o Git;
- temporadas antigas não entram silenciosamente na estratégia atual;
- perfis diferentes não compartilham medições.

### Pistas

- a próxima pista vem da API;
- qualquer pista válida retornada pela API deve ser aceita;
- dados comunitários apenas completam campos ausentes;
- nunca usar A1-Ring como fallback silencioso;
- preservar nome da API e nome canônico.

### Combustível

- tanque máximo de 180 L;
- 180 L é permitido;
- acima de 180 L é inviável;
- necessidade, carga possível e déficit são valores diferentes;
- valor de pit significa completar o tanque até aquele total;
- não significa adicionar aquela quantidade ao combustível restante;
- Race Analysis comparável tem prioridade sobre modelo genérico;
- unidade original e conversão precisam aparecer.

### Pneus

- comparar pelo menos Médio e Duro;
- mostrar fonte, faixa e confiança;
- não declarar composto mais rápido sem tempos comparáveis;
- sem tempos comparáveis, mostrar somente conclusões neutras.

### Setup

- permitir oito voltas;
- preservar comentário do piloto;
- registrar erro do piloto;
- comparar tempo líquido;
- preservar melhor setup;
- não interpretar automaticamente comentário livre sem regra validada.

### Peças

- projetar as 11 peças;
- não recomendar substituição, upgrade ou downgrade somente por médias genéricas;
- todo ajuste precisa de fonte e descrição;
- valores projetados podem superar 100%;
- desgaste atual da API continua limitado a 0-100%.

## 9. Situação da API

Os caminhos dos endpoints permanecem configuráveis no `.env`:

```text
GPRO_API_NEXT_RACE_PATH=
GPRO_API_DRIVER_PATH=
GPRO_API_CAR_PATH=
GPRO_API_WEATHER_PATH=
GPRO_API_RACE_ANALYSIS_PATH=
```

Os caminhos ficaram vazios porque não foram confirmados contra a conta real. Não inventar endpoints.

O token real deve existir somente em:

```text
.env
```

Nunca solicitar que Henrique envie o token e nunca versionar `.env`.

## 10. Situação dos testes

Passaram nos pacotes gerados:

```text
LOTE_01_TESTES_OK
LOTE_02_TESTES_OK
LOTE_03_TESTES_OK
LOTE_04_TESTES_OK
LOTE_05_TESTES_OK
LOTE_06_ESTRUTURA_DOMINIO_OK
LOTE_06_TEMPLATE_OK
```

A aplicação Flask completa ainda precisa ser executada no Linux de Henrique com as dependências instaladas. Não afirmar que chamadas reais da conta foram validadas antes desse teste.

## 11. Próximo passo operacional

Após extrair a versão consolidada e subir ao Git, executar no Linux:

```bash
cd ~/Documentos/gpro_strategy_v2
source .venv/bin/activate
pip install -e ".[dev]"
cp -n .env.example .env
python run.py
```

Abrir:

```text
http://127.0.0.1:5001
```

Depois importar a planilha original, ajustando somente o caminho real do arquivo no comando:

```bash
python import_community_tracks.py "/caminho/real/PLANILHA - TEMPORADA #112 09_Agosto_2026.xlsx" --version "T112-2026-08-09"
```

Executar novamente `python run.py` e verificar a tela.

## 12. O que verificar na próxima conversa

1. Confirmar se a versão consolidada foi extraída na raiz correta.
2. Verificar `git status`.
3. Confirmar instalação das dependências.
4. Executar a aplicação na porta 5001.
5. Confirmar criação do banco em `instance/gpro_v2.db`.
6. Importar a planilha real.
7. Confirmar criação de `data/community_model/tracks.json`.
8. Abrir a interface e revisar visualmente.
9. Revisar os endpoints reais usados pela V1 sem copiar banco, `.env` ou dados incorretos.
10. Ativar a API somente após confirmar os caminhos.
11. Coletar a primeira resposta real e ajustar aliases se necessário.
12. Só então validar próxima pista, piloto, carro, clima e Race Analysis contra a conta.

## 13. Instrução para o próximo Copilot

Antes de propor qualquer código:

1. Leia este arquivo inteiro.
2. Leia os documentos anteriores da V2.
3. Peça ou abra o estado atual completo do repositório somente se necessário.
4. Não recrie a V2 do zero.
5. Não altere a V1.
6. Não entregue snippets.
7. Entregue arquivos completos ou pacote completo.
8. Informe caminhos exatos.
9. Preserve CSS e JavaScript externos.
10. Não invente endpoint, campo da API, fórmula, unidade ou resultado.
11. Não diga que a API real foi validada sem execução local com a conta.
12. Continue a partir do teste da primeira versão consolidada no Linux.
