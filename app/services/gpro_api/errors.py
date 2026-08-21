class GproApiError(RuntimeError):
    """Erro base de comunicacao ou validacao da API do GPRO."""


class GproApiConfigurationError(GproApiError):
    """Configuracao obrigatoria ausente ou invalida."""


class GproApiAuthenticationError(GproApiError):
    """Token ausente, expirado ou rejeitado."""


class GproApiRequestError(GproApiError):
    """Falha HTTP, rede, timeout ou resposta invalida."""
