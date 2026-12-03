"""ERM × FP&A 統合パイプライン。"""

from erm_fpa.metrics import (
    calculate_ermi,
    calculate_rdc,
    calculate_roic,
    calculate_saroic,
    calculate_var_es,
    expected_loss,
)

__version__ = "0.1.0"
__all__ = [
    "calculate_ermi",
    "calculate_rdc",
    "calculate_roic",
    "calculate_saroic",
    "calculate_var_es",
    "expected_loss",
]
