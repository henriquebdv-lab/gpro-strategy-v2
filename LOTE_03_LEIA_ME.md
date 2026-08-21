# GPRO Strategy App V2 - Lote 03

## Objetivo

Importar e validar Race Analysis, preservar a resposta bruta, impedir duplicidade e converter combustível com unidade explícita.

## Funcionalidades

- valida `profile_id`, temporada, corrida e pista;
- rejeita Race Analysis de outra temporada ou corrida;
- exige lista de stints;
- converte percentual do tanque usando capacidade de 180 L;
- mantém valores já recebidos em litros sem reconversão;
- rejeita unidade ausente ou desconhecida;
- registra valor original, unidade, litros, descrição da conversão, fonte e confiança;
- valida pneu restante entre 0% e 100%;
- impede duplicação pelo conjunto perfil, temporada, corrida e SHA-256;
- exige reprocessamento explícito se o mesmo evento chegar com conteúdo diferente;
- calcula consumo medido em L/volta e L/km;
- integra o endpoint configurado no Lote 01.

## Arquivos criados

- `app/domain/race_analysis/__init__.py`
- `app/domain/race_analysis/deduplication.py`
- `app/domain/race_analysis/errors.py`
- `app/domain/race_analysis/fuel_units.py`
- `app/domain/race_analysis/metrics.py`
- `app/domain/race_analysis/models.py`
- `app/domain/race_analysis/parser.py`
- `app/services/gpro_api/race_analysis.py`

## Arquivo substituído

- `app/services/gpro_api/__init__.py`

## Regra de combustível validada

- `20%` do tanque de `180 L` = `36 L`;
- `fuelLeft` em percentual é convertido;
- `startFuel`, `refilledTo` e `finishFuel` em litros são preservados;
- o parser não deduz unidade apenas pelo nome do campo;
- toda unidade precisa vir explicitamente no payload normalizado.

## Testes executados

O pacote foi validado sem pytest, sem cache e sem pyc para:

- 20% = 36 L;
- litros sem conversão;
- rejeição de percentual >100;
- rejeição de unidade desconhecida;
- rejeição de unidade ausente;
- validação de temporada e corrida;
- dois stints com unidades diferentes;
- consumo do exemplo: 218 L fornecidos, 13,8 L restantes, 204,2 L usados;
- cálculo de L/volta e L/km;
- detecção de duplicidade;
- bloqueio de reprocessamento implícito;
- integração HTTP simulada e arquivamento do JSON bruto.

## Observação

Os aliases de campos serão refinados quando o primeiro JSON real da conta for coletado. O JSON bruto é preservado integralmente para permitir reprocessamento sem nova chamada à API.
