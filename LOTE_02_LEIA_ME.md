# GPRO Strategy App V2 - Lote 02

## Objetivo

Normalizar as respostas brutas carregadas pelo Lote 01 para objetos internos estáveis da V2:

- temporada, corrida e próxima pista;
- atributos do piloto;
- carro com as 11 peças;
- clima de Q1, Q2 e corrida;
- origem e chave original de cada campo.

## Dependência

Este lote inclui novamente os arquivos do Lote 01 que foram alterados ou necessários. Extraia na raiz do projeto V2, preservando os caminhos.

## Arquivos

### Criar

- `app/domain/account_snapshot/__init__.py`
- `app/domain/account_snapshot/aliases.py`
- `app/domain/account_snapshot/errors.py`
- `app/domain/account_snapshot/models.py`
- `app/domain/account_snapshot/normalizer.py`
- `app/services/gpro_api/normalized_snapshot.py`

### Substituir

- `app/services/gpro_api/__init__.py`

### Mantidos no pacote para consistência

- demais arquivos de `app/services/gpro_api/` do Lote 01.

## Regras de segurança dos dados

- campos obrigatórios ausentes interrompem a normalização;
- números inválidos não são aceitos silenciosamente;
- desgaste atual precisa estar entre 0% e 100%;
- as 11 peças são obrigatórias no snapshot completo;
- nenhum nome de pista recebe fallback;
- cada valor preserva a chave original da API;
- aliases apenas reconhecem variações de nomes, não inventam valores;
- clima ausente permanece ausente.

## Estado de validação

Validado com respostas simuladas nos formatos direto e encapsulado em `data`. Foram testados:

- temporada, corrida e Zandvoort;
- nove atributos do piloto;
- normalização das 11 peças;
- Q1, Q2 e corrida;
- valores numéricos com `%` e vírgula decimal;
- rejeição de corrida sem pista;
- rejeição de carro incompleto;
- rejeição de desgaste maior que 100%;
- serviço integrado do Lote 01 ao modelo normalizado.

Os nomes reais das chaves ainda serão confirmados quando a primeira resposta da conta for coletada. Campos desconhecidos não são descartados do JSON bruto, porque o Lote 01 preserva a resposta integral.
