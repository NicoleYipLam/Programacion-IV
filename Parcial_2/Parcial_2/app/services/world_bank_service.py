from __future__ import annotations

from typing import Any
import requests

WORLD_BANK_URL = (
    "https://api.worldbank.org/v2/country/PAN/indicator/SH.IMM.MEAS"
)

# Variaciones relativas orientativas para simular desglose provincial/comarcal
# cuando la fuente oficial solo publica el dato nacional agregado.
REGION_OFFSETS: dict[str, float] = {
    "bocas del toro": -3.2,
    "chiriqui": 1.1,
    "cocle": 0.5,
    "colon": -1.8,
    "darien": -4.5,
    "herrera": 1.4,
    "los santos": 1.2,
    "panama": 0.8,
    "panama oeste": 0.4,
    "veraguas": -0.6,
    "embera-wounaan": -3.8,
    "gnabe-bugle": -5.0,
    "guna yala": -2.9,
}


class WorldBankServiceError(Exception):
    """Error al consultar o procesar los datos del Banco Mundial."""


def _normalize_region_name(name: str) -> str:
    replacements = {
        "á": "a",
        "é": "e",
        "í": "i",
        "ó": "o",
        "ú": "u",
        "ñ": "n",
    }
    cleaned = name.strip().lower()
    for src, dst in replacements.items():
        cleaned = cleaned.replace(src, dst)
    cleaned = " ".join(cleaned.replace("-", " ").split())
    return cleaned


def fetch_measles_records(per_page: int = 100) -> list[dict[str, Any]]:
    """Obtiene y normaliza los registros historicos de SH.IMM.MEAS para Panama."""
    params = {
        "format": "json",
        "per_page": per_page,
    }
    try:
        response = requests.get(WORLD_BANK_URL, params=params, timeout=15)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise WorldBankServiceError(
            "No fue posible conectar con la API del Banco Mundial."
        ) from exc
    except ValueError as exc:
        raise WorldBankServiceError(
            "La respuesta del Banco Mundial no tiene un formato JSON valido."
        ) from exc

    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        raise WorldBankServiceError(
            "Estructura inesperada en los datos devueltos por el Banco Mundial."
        )

    records: list[dict[str, Any]] = []
    for item in payload[1]:
        if not isinstance(item, dict):
            continue
        raw_year = item.get("date")
        try:
            year = int(str(raw_year).strip())
        except (TypeError, ValueError):
            continue

        raw_value = item.get("value")
        coverage_pct = float(raw_value) if raw_value is not None else None

        country_info = item.get("country") if isinstance(item.get("country"), dict) else {}
        indicator_info = item.get("indicator") if isinstance(item.get("indicator"), dict) else {}

        records.append(
            {
                "year": year,
                "country": country_info.get("value", "Panama"),
                "country_code": item.get("countryiso3code") or country_info.get("id", "PAN"),
                "indicator_id": indicator_info.get("id", "SH.IMM.MEAS"),
                "indicator_name": indicator_info.get(
                    "value",
                    "Immunization, measles (% of children ages 12-23 months)",
                ),
                "coverage_pct": coverage_pct,
                "unit": "percentage_of_children_12_23_months",
                "source": "World Bank",
            }
        )

    records.sort(key=lambda r: r["year"], reverse=True)
    return records


def get_record_by_year(year: int) -> dict[str, Any] | None:
    """Devuelve el registro correspondiente a un año especifico."""
    records = fetch_measles_records()
    for record in records:
        if record["year"] == year:
            return record
    return None


def get_records_by_region(region_name: str, year: int | None = None) -> dict[str, Any]:
    """
    Devuelve datos de cobertura por provincia o comarca de Panama.
    Como el Banco Mundial publica el valor nacional agregado, se aplica una
    simulacion estimada a partir del dato nacional (del año indicado o el mas reciente con dato).
    """
    normalized_region = _normalize_region_name(region_name)
    if not normalized_region or normalized_region not in REGION_OFFSETS:
        raise KeyError(f"Region o provincia no reconocida: '{region_name}'")

    records = fetch_measles_records()
    valid_records = [r for r in records if r["coverage_pct"] is not None]
    if not valid_records:
        raise WorldBankServiceError("No hay valores numericos disponibles para calcular estimaciones.")

    if year is not None:
        selected = next((r for r in valid_records if r["year"] == year), None)
        if selected is None:
            raise LookupError(f"No existen datos validos para el año {year}.")
    else:
        selected = valid_records[0]

    base_value = float(selected["coverage_pct"])
    offset = REGION_OFFSETS[normalized_region]
    estimated_coverage = round(max(0.0, min(100.0, base_value + offset)), 2)

    return {
        "region": region_name.strip().title(),
        "normalized_region": normalized_region,
        "year": selected["year"],
        "country": selected["country"],
        "indicator_id": selected["indicator_id"],
        "national_coverage_pct": base_value,
        "estimated_coverage_pct": estimated_coverage,
        "unit": selected["unit"],
        "is_simulated": True,
        "simulation_note": (
            "Estimacion simulada a partir del indicador nacional del Banco Mundial "
            "debido a que SH.IMM.MEAS se publica a nivel nacional."
        ),
        "source": "World Bank (simulated regional breakdown)",
    }