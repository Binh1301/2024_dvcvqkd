"""Print actual platform drift and the existing native numerical budgets."""

import json
from hap_uav_cvqkd.portability import pe_fixture_diagnostic

if __name__ == "__main__":
    print(json.dumps(pe_fixture_diagnostic(), indent=2, allow_nan=False))
