import json
from pathlib import Path

_patients: dict[str, dict] = {}
_loaded = False


def _load() -> None:
    global _loaded, _patients
    if _loaded:
        return
    path = Path("/app/seed_data/patient_profiles.json")
    if path.exists():
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        _patients = {p["id"]: p for p in data}
    _loaded = True


def get_patient(patient_id: str) -> dict | None:
    _load()
    return _patients.get(patient_id)
