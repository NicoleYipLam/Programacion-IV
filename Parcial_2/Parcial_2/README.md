# API RESTful de Vacunación contra el Sarampión en Panamá (`SH.IMM.MEAS`)

API RESTful de solo lectura (`GET`) desarrollada en Python con **Flask** para consultar los datos históricos de cobertura de vacunación contra el sarampión en niños de 12 a 23 meses en Panamá, tomando como fuente oficial el indicador **`SH.IMM.MEAS`** del **Banco Mundial**.

## Estructura del Proyecto

Parcial_2/
├── app/
│   ├── __init__.py
│   ├── routes.py
│   └── services/
│       ├── __init__.py
│       └── world_bank_service.py
├── tests/
│   ├── __init__.py
│   └── test_vacunas_routes.py
├── requirements.txt
├── run.py
└── README.md

Requisitos e Instalación
Crear y activar el entorno virtual:
Bash
python3 -m venv .venv
source .venv/bin/activate
Instalar las dependencias:
Bash
pip install -r requirements.txt
Ejecución del Servidor
Bash
python3 run.py
El servidor quedará disponible en http://127.0.0.1:5000.