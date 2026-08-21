class RaceAnalysisError(ValueError):
    """Erro base na validacao ou conversao do Race Analysis."""


class RaceIdentityMismatchError(RaceAnalysisError):
    """Temporada, corrida ou perfil nao corresponde ao contexto esperado."""


class UnknownFuelUnitError(RaceAnalysisError):
    """Unidade de combustivel ausente ou nao reconhecida."""


class DuplicateRaceAnalysisError(RaceAnalysisError):
    """Race Analysis ja importado com o mesmo conteudo."""
