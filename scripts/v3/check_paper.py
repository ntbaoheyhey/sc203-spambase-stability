"""Read-only G audit: reconstruct all numbers and trace spans from current CSVs."""
import json
from msr_lab.paper import audit


if __name__ == '__main__':
    result = audit()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(0 if result['numbers_pass'] and not result['unsupported_claims'] else 1)
