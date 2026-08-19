# GPRO Strategy App V2

Projeto separado da V1. O primeiro MVP calcula stints manualmente e estabelece a arquitetura para integrar API, Race Analysis, pista dinamica e modelo comunitario sem colocar regras de negocio nas rotas.

## Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env
pytest
python run.py
```

## Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env
pytest
python run.py
```

Acesse `http://127.0.0.1:5000`.

## Proximo incremento

1. Importar modelo comunitario de pistas.
2. Integrar TrackProfile.
3. Importar Race Analysis da temporada atual.
4. Calibrar combustivel e pneus.
