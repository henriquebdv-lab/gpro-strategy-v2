from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from .errors import UnknownFuelUnitError
from .models import ConvertedFuelValue

TANK_CAPACITY_LITRES = Decimal("180")
PERCENT_UNITS = {"%", "pct", "percent", "percentage", "porcentagem", "percentual"}
LITRE_UNITS = {"l", "lt", "liter", "litre", "liters", "litres", "litro", "litros"}


def _number(value: Any, field_name: str) -> Decimal:
    raw = str(value).strip().replace("%", "").replace(",", ".")
    try:
        return Decimal(raw)
    except Exception as exc:
        raise UnknownFuelUnitError(
            f"Valor de combustivel invalido em {field_name}: {value!r}"
        ) from exc


def _rounded(value: Decimal) -> float:
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def convert_fuel_value(field_name: str, value: Any, unit: str | None) -> ConvertedFuelValue:
    if unit is None or not str(unit).strip():
        raise UnknownFuelUnitError(f"Unidade ausente para o campo {field_name}")
    normalized_unit = str(unit).strip().lower()
    numeric = _number(value, field_name)

    if normalized_unit in PERCENT_UNITS:
        if not Decimal("0") <= numeric <= Decimal("100"):
            raise UnknownFuelUnitError(
                f"Percentual fora de 0-100 em {field_name}: {numeric}"
            )
        litres = TANK_CAPACITY_LITRES * numeric / Decimal("100")
        description = (
            f"{numeric}% do tanque de 180 L convertido para {_rounded(litres)} L"
        )
    elif normalized_unit in LITRE_UNITS:
        if numeric < 0:
            raise UnknownFuelUnitError(f"Litros negativos em {field_name}: {numeric}")
        litres = numeric
        description = f"Valor recebido em litros; nenhuma conversao aplicada"
    else:
        raise UnknownFuelUnitError(
            f"Unidade desconhecida para {field_name}: {unit!r}"
        )

    return ConvertedFuelValue(
        field_name=field_name,
        original_value=float(numeric),
        original_unit=str(unit),
        litres=_rounded(litres),
        conversion_description=description,
    )
