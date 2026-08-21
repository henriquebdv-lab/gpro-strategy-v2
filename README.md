# GPRO Strategy App V2

Aplicação separada da V1, em Python e Flask, preparada para Linux e Windows.

## Componentes consolidados

- cliente da API com autenticação Bearer e arquivo bruto;
- próxima corrida, piloto, carro, 11 peças e clima;
- Race Analysis com unidade explícita e conversão percentual para litros;
- catálogo `Tracks` versionado a partir da planilha comunitária;
- calibração pessoal;
- setup de oito voltas;
- projeção de desgaste das 11 peças;
- banco SQLite com perfil, pista, corrida, medição, versão comunitária e previsão;
- interface própria com HTML, CSS e JavaScript separados.

## Linux

```bash
cd ~/Documentos/gpro_strategy_v2
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python import_community_tracks.py "PLANILHA - TEMPORADA #112 09_Agosto_2026.xlsx" --version "T112-2026-08-09"
python run.py
```

Abra `http://127.0.0.1:5001`.

## Segurança

O token real fica somente em `.env`. Nunca envie ou versione esse arquivo.

## API

Os caminhos dos endpoints permanecem configuráveis no `.env` porque precisam corresponder à API efetivamente usada pela conta. A aplicação não inventa endpoint nem substitui pista desconhecida por A1-Ring.
