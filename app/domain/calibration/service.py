from statistics import median

from .models import CalibrationObservation, CalibrationResult


def calibrate(observations: list[CalibrationObservation], *, minimum_high_confidence: int = 3) -> CalibrationResult:
    usable = [item for item in observations if item.comparable and item.predicted_value > 0 and item.measured_value > 0]
    if not usable:
        raise ValueError("Nao existem observacoes comparaveis para calibracao")
    metrics = {item.metric for item in usable}
    profiles = {item.profile_id for item in usable}
    if len(metrics) != 1:
        raise ValueError("Nao misture metricas diferentes na mesma calibracao")
    if len(profiles) != 1:
        raise ValueError("Nao misture perfis diferentes na mesma calibracao")
    factors = [item.measured_value / item.predicted_value for item in usable]
    factor = round(median(factors), 6)
    confidence = "alta" if len(usable) >= minimum_high_confidence else "baixa"
    return CalibrationResult(metric=usable[0].metric, factor=factor, observations_used=len(usable), confidence=confidence)


def apply_calibration(base_value: float, result: CalibrationResult) -> float:
    if base_value <= 0:
        raise ValueError("base_value deve ser maior que zero")
    return round(base_value * result.factor, 6)
