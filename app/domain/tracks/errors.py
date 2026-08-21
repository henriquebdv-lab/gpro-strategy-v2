class TrackImportError(ValueError):
    """Planilha ou linha de pista nao pode ser importada com seguranca."""


class AmbiguousTrackMatchError(ValueError):
    """Nome da API corresponde a mais de uma pista comunitaria."""
