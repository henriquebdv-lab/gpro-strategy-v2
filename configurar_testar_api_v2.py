"""Configura e testa a API real do GPRO na Strategy App V2.

Execute na raiz do projeto com o ambiente virtual ativo:
    python configurar_testar_api_v2.py

O script:
- preserva backup do .env;
- nunca imprime o token;
- configura URL e endpoints confirmados na V1;
- testa próxima pista, piloto, carro, clima/treino e Race Analysis;
- salva JSON bruto em data/raw_api/diagnostico_real/;
- gera data/raw_api/diagnostico_real/resumo.json sem segredos.
"""
from __future__ import annotations

from datetime import datetime, timezone
import gzip
import json
import os
from pathlib import Path
import shutil
import ssl
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
ENV_PATH = ROOT / ".env"
RAW_DIR = ROOT / "data" / "raw_api" / "diagnostico_real"
BASE_URL = "https://gpro.net"
API_PREFIX = "/backend/api/v2"
TIMEOUT_SECONDS = 30

ENDPOINTS = {
    "next_race": "TrackProfile",
    "driver": "DriProfile",
    "car": "UpdateCar",
    "weather_practice": "Practice",
    "race_analysis": "RaceAnalysis",
}

ENV_UPDATES = {
    "GPRO_API_ENABLED": "true",
    "GPRO_API_BASE_URL": BASE_URL,
    "GPRO_API_NEXT_RACE_PATH": f"{API_PREFIX}/TrackProfile",
    "GPRO_API_DRIVER_PATH": f"{API_PREFIX}/DriProfile",
    "GPRO_API_CAR_PATH": f"{API_PREFIX}/UpdateCar",
    "GPRO_API_WEATHER_PATH": f"{API_PREFIX}/Practice",
    "GPRO_API_RACE_ANALYSIS_PATH": f"{API_PREFIX}/RaceAnalysis",
}


def read_env(path: Path) -> tuple[list[str], dict[str, str]]:
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    values: dict[str, str] = {}
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return lines, values


def update_env(path: Path, updates: dict[str, str]) -> Path | None:
    lines, _ = read_env(path)
    backup = None
    if path.is_file():
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup = path.with_name(f".env.antes_api_{stamp}.bak")
        shutil.copy2(path, backup)

    pending = dict(updates)
    output: list[str] = []
    for raw in lines:
        if "=" in raw and not raw.lstrip().startswith("#"):
            key = raw.split("=", 1)[0].strip()
            if key in pending:
                output.append(f"{key}={pending.pop(key)}")
                continue
        output.append(raw)
    if output and output[-1] != "":
        output.append("")
    if pending:
        output.append("# Endpoints confirmados no cliente funcional da V1")
        output.extend(f"{key}={value}" for key, value in pending.items())
    path.write_text("\n".join(output) + "\n", encoding="utf-8")
    return backup


def request_json(token: str, endpoint: str):
    query = urllib.parse.urlencode({"lang": "en"})
    url = f"{BASE_URL}{API_PREFIX}/{endpoint}?{query}"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "Authorization": f"Bearer {token}",
            "User-Agent": "gpro-strategy-v2/0.2-api-diagnostic",
        },
    )
    context = ssl.create_default_context()
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS, context=context) as response:
            body = response.read()
            if response.headers.get("Content-Encoding", "").lower() == "gzip":
                body = gzip.decompress(body)
            text = body.decode("utf-8-sig")
            return response.status, json.loads(text)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Falha de rede: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("A resposta não é JSON válido") from exc


def summarize(payload) -> dict:
    if isinstance(payload, dict):
        keys = list(payload.keys())
        error_fields = {
            key: payload[key]
            for key in keys
            if key.lower() in {"error", "message", "detail", "status"}
        }
        return {
            "type": "dict",
            "keys": keys[:40],
            "key_count": len(keys),
            "reported_status": error_fields,
        }
    if isinstance(payload, list):
        first = payload[0] if payload else None
        return {
            "type": "list",
            "length": len(payload),
            "first_item_keys": list(first.keys())[:40] if isinstance(first, dict) else [],
        }
    return {"type": type(payload).__name__}


def main() -> int:
    if not ENV_PATH.is_file():
        print(f"ERRO: arquivo .env não encontrado em {ENV_PATH}")
        return 2

    _, current = read_env(ENV_PATH)
    token = current.get("GPRO_API_TOKEN", "") or os.environ.get("GPRO_API_TOKEN", "")
    if not token:
        print("ERRO: GPRO_API_TOKEN não está configurado no .env")
        return 2

    backup = update_env(ENV_PATH, ENV_UPDATES)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print("CONFIGURAÇÃO_API_OK")
    if backup:
        print(f"BACKUP_ENV={backup.name}")
    print("TOKEN=CONFIGURADO_E_OCULTO")

    results = {}
    successful = 0
    for logical_name, endpoint in ENDPOINTS.items():
        try:
            status, payload = request_json(token, endpoint)
            raw_path = RAW_DIR / f"{logical_name}.json"
            raw_path.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            summary = summarize(payload)
            summary.update({"ok": True, "http_status": status, "endpoint": endpoint})
            results[logical_name] = summary
            successful += 1
            print(
                f"[OK] {logical_name}: HTTP {status}; "
                f"tipo={summary['type']}; arquivo={raw_path.relative_to(ROOT)}"
            )
        except Exception as exc:
            results[logical_name] = {
                "ok": False,
                "endpoint": endpoint,
                "error": str(exc),
            }
            print(f"[FALHA] {logical_name}: {exc}")

    summary_path = RAW_DIR / "resumo.json"
    summary_path.write_text(
        json.dumps(
            {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "base_url": BASE_URL,
                "api_prefix": API_PREFIX,
                "successful_endpoints": successful,
                "total_endpoints": len(ENDPOINTS),
                "results": results,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"RESUMO={summary_path.relative_to(ROOT)}")
    print(f"RESULTADO={successful}/{len(ENDPOINTS)} endpoints responderam")
    return 0 if successful else 3


if __name__ == "__main__":
    raise SystemExit(main())
