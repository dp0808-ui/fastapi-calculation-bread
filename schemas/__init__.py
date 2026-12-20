import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "_root_schemas",
    Path(__file__).resolve().parent.parent / "schemas.py",
)
_root_schemas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_root_schemas)

for _name in dir(_root_schemas):
    if not _name.startswith("_"):
        globals()[_name] = getattr(_root_schemas, _name)
