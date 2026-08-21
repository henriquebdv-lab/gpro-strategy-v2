from dataclasses import dataclass
import json
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .archive import ArchivedResponse, RawResponseArchive
from .errors import (
    GproApiAuthenticationError,
    GproApiConfigurationError,
    GproApiRequestError,
)
from .settings import GproApiSettings


@dataclass(frozen=True)
class GproApiResult:
    endpoint_name: str
    payload: Any
    archived: ArchivedResponse


class GproApiClient:
    def __init__(self, settings: GproApiSettings, archive: RawResponseArchive | None = None):
        if not settings.base_url.startswith(("https://", "http://")):
            raise GproApiConfigurationError("GPRO_API_BASE_URL deve ser uma URL HTTP ou HTTPS")
        if not settings.token:
            raise GproApiConfigurationError("GPRO_API_TOKEN nao foi configurado no arquivo .env")
        if settings.timeout_seconds <= 0:
            raise GproApiConfigurationError("GPRO_API_TIMEOUT_SECONDS deve ser maior que zero")
        self.settings = settings
        self.archive = archive or RawResponseArchive(settings.raw_data_dir)

    def get(
        self,
        endpoint_name: str,
        path: str,
        query: Mapping[str, Any] | None = None,
    ) -> GproApiResult:
        if not path or not path.startswith("/"):
            raise GproApiConfigurationError(
                f"Caminho do endpoint {endpoint_name!r} ausente ou invalido; deve comecar com /"
            )
        query_data = {"lang": self.settings.language}
        if query:
            query_data.update({key: value for key, value in query.items() if value is not None})
        url = f"{self.settings.base_url}{path}"
        if query_data:
            url = f"{url}?{urlencode(query_data, doseq=True)}"

        request = Request(
            url,
            method="GET",
            headers={
                "Accept": "application/json",
                "Authorization": f"Bearer {self.settings.token}",
                "User-Agent": "gpro-strategy-v2/0.2",
            },
        )
        try:
            with urlopen(request, timeout=self.settings.timeout_seconds) as response:
                raw = response.read()
        except HTTPError as exc:
            if exc.code in (401, 403):
                raise GproApiAuthenticationError(
                    f"API rejeitou a autenticacao no endpoint {endpoint_name} (HTTP {exc.code})"
                ) from exc
            raise GproApiRequestError(
                f"API retornou HTTP {exc.code} no endpoint {endpoint_name}"
            ) from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise GproApiRequestError(
                f"Falha de rede ou timeout no endpoint {endpoint_name}: {exc}"
            ) from exc

        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise GproApiRequestError(
                f"Resposta nao JSON recebida no endpoint {endpoint_name}"
            ) from exc

        archived = self.archive.save(endpoint_name, payload)
        return GproApiResult(endpoint_name=endpoint_name, payload=payload, archived=archived)
