# GPRO Strategy App V2 - Lote 01

## Objetivo

Primeiro lote da integracao real com a API do GPRO. Este lote cria o cliente HTTP autenticado, tratamento de erros, configuracao por ambiente, preservacao do JSON bruto e servico de snapshot da conta.

## Arquivos e destinos

- `app/services/gpro_api/__init__.py`
- `app/services/gpro_api/errors.py`
- `app/services/gpro_api/settings.py`
- `app/services/gpro_api/archive.py`
- `app/services/gpro_api/client.py`
- `app/services/gpro_api/snapshot.py`
- `.env.example`

## Regras atendidas

- token somente no `.env`;
- autenticacao Bearer;
- timeout;
- erros HTTP e de rede explicitos;
- nenhuma falha silenciosa;
- nenhum endpoint inventado;
- respostas brutas preservadas em `data/raw_api/<endpoint>/`;
- checksum SHA-256 de cada resposta arquivada;
- codigo independente das rotas Flask;
- compatibilidade com Windows e Linux por `pathlib`.

## Estado de validacao

O lote foi validado localmente com servidor HTTP simulado, incluindo:

- envio do cabecalho Bearer;
- query de idioma;
- leitura de JSON;
- persistencia do JSON bruto;
- checksum;
- rejeicao de token ausente;
- rejeicao de endpoint sem `/` inicial;
- captura de erro HTTP 401;
- carregamento combinado de proxima corrida, piloto, carro e clima.

A chamada contra a conta real ainda depende dos caminhos de endpoint confirmados pelo cliente da V1 ou pela resposta da API usada pela conta. O token real nunca deve ser anexado.
