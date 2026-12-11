from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.services.world_bank_service import (
    WorldBankServiceError,
    fetch_measles_records,
    get_record_by_year,
    get_records_by_region,
)

vacunas_bp = Blueprint("vacunas", __name__)


@vacunas_bp.get("/vacunas")
def listar_vacunas():
    """Devuelve todos los registros historicos disponibles de SH.IMM.MEAS para Panama."""
    try:
        records = fetch_measles_records()
        return jsonify(
            {
                "count": len(records),
                "data": records,
            }
        ), 200
    except WorldBankServiceError as exc:
        return jsonify({"error": str(exc)}), 502


@vacunas_bp.get("/vacunas/<int:year>")
def obtener_vacuna_por_ano(year: int):
    """Devuelve el registro correspondiente al año especificado."""
    try:
        record = get_record_by_year(year)
        if record is None:
            return jsonify(
                {
                    "error": f"No se encontro un registro para el año {year}.",
                    "year": year,
                }
            ), 404
        return jsonify({"data": record}), 200
    except WorldBankServiceError as exc:
        return jsonify({"error": str(exc)}), 502


@vacunas_bp.get("/vacunas/provincia/<string:nombre>")
def obtener_vacuna_por_provincia(nombre: str):
    """
    Devuelve los datos de cobertura para la provincia o comarca indicada.
    Permite pasar ?year=YYYY de forma opcional.
    """
    raw_year = request.args.get("year")
    target_year: int | None = None

    if raw_year is not None:
        try:
            target_year = int(raw_year)
        except ValueError:
            return jsonify(
                {"error": "El parametro 'year' debe ser un numero entero valido."}
            ), 400

    try:
        result = get_records_by_region(nombre, year=target_year)
        return jsonify({"data": result}), 200
    except KeyError as exc:
        return jsonify({"error": str(exc).strip("'")}), 404
    except LookupError as exc:
        return jsonify({"error": str(exc)}), 404
    except WorldBankServiceError as exc:
        return jsonify({"error": str(exc)}), 502