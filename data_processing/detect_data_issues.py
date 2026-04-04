"""
detect_data_issues.py — 检测 Hancock 病理数据中的矛盾案例

功能：
    检测两类数据矛盾：
    类型A：指南应辅助治疗但数据显示未做（patient_declined）
    类型B：adjuvant 字段内部矛盾（如 systemic_therapy=no 但 mode 有值）

    输出待专家确认的矛盾案例列表。

检测逻辑：
    - adjuvant_systemic_therapy=no 但 adjuvant_systemic_therapy_mode 有值
    - adjuvant 字段全为 no 但 adjuvant_treatment_intent=curative
    - adjuvant_chemoradiotherapy=yes 但 adjuvant_radiotherapy=no（逻辑矛盾）

输入：
    - --input: pathological_data.json 和 clinical_data.json 路径（空格分隔）
    - --output: 矛盾案例 CSV 输出路径
    - --dry-run: 使用内置 mock 数据

输出：
    data_contradiction_list.csv
    列：patient_id, contradiction_type, field_a, value_a, field_b, value_b, description

运行示例：
    python data_processing/detect_data_issues.py \\
        --input /path/to/pathological_data.json /path/to/clinical_data.json \\
        --output expert_review/data_contradiction_list.csv \\
        --dry-run
"""

import argparse
import csv
from pathlib import Path
from typing import Any


MOCK_PATHOLOGICAL = [
    {
        "patient_id": "0010",
        "adjuvant_radiotherapy": "no",
        "adjuvant_systemic_therapy": "no",
        "adjuvant_chemoradiotherapy": "no",
        "adjuvant_systemic_therapy_mode": "cisplatin",  # 矛盾：no 但 mode 有值
        "adjuvant_treatment_intent": "curative",
    },
    {
        "patient_id": "0011",
        "adjuvant_radiotherapy": "no",
        "adjuvant_systemic_therapy": "no",
        "adjuvant_chemoradiotherapy": "yes",  # 矛盾：放化疗=yes 但放疗=no
        "adjuvant_systemic_therapy_mode": None,
        "adjuvant_treatment_intent": "curative",
    },
    {
        "patient_id": "0012",
        "adjuvant_radiotherapy": "no",
        "adjuvant_systemic_therapy": "no",
        "adjuvant_chemoradiotherapy": "no",
        "adjuvant_systemic_therapy_mode": None,
        "adjuvant_treatment_intent": "curative",  # 可疑：intent=curative 但全为 no
    },
    {
        "patient_id": "0013",
        "adjuvant_radiotherapy": "yes",
        "adjuvant_systemic_therapy": "yes",
        "adjuvant_chemoradiotherapy": "yes",
        "adjuvant_systemic_therapy_mode": "cisplatin",
        "adjuvant_treatment_intent": "curative",
    },
    {
        "patient_id": "0014",
        "adjuvant_radiotherapy": "yes",
        "adjuvant_systemic_therapy": "no",
        "adjuvant_chemoradiotherapy": "no",
        "adjuvant_systemic_therapy_mode": None,
        "adjuvant_treatment_intent": "curative",
    },
]


def detect_contradictions(
    pathological_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """检测所有矛盾案例。

    Args:
        pathological_records: pathological_data.json 的患者记录列表。

    Returns:
        矛盾案例列表，每条包含：
        patient_id, contradiction_type (A/B), field_a, value_a,
        field_b, value_b, description。
    """
    pass


def write_contradiction_csv(
    contradictions: list[dict[str, Any]],
    output_path: Path,
) -> None:
    """将矛盾案例写入 CSV。

    Args:
        contradictions: detect_contradictions 的返回值。
        output_path: 输出 CSV 路径。
    """
    pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="检测 Hancock 病理数据中的矛盾案例",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python data_processing/detect_data_issues.py \\
      --input /path/to/pathological_data.json /path/to/clinical_data.json \\
      --output expert_review/data_contradiction_list.csv \\
      --dry-run
        """,
    )
    parser.add_argument(
        "--input",
        type=Path,
        nargs="+",
        default=[
            Path("/path/to/HANCOCK/StructuredData/pathological_data.json"),
            Path("/path/to/HANCOCK/StructuredData/clinical_data.json"),
        ],
        help="pathological_data.json 和 clinical_data.json 路径（空格分隔）",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("expert_review/data_contradiction_list.csv"),
        help="矛盾案例 CSV 输出路径",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="使用内置 mock 数据，不读取真实文件",
    )
    return parser.parse_args()


def main() -> None:
    """脚本主入口。"""
    parse_args()  # ensures --help works; business logic not yet implemented
    pass


if __name__ == "__main__":
    main()
