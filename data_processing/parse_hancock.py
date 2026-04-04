"""
parse_hancock.py — 解析 Hancock 结构化数据，输出字段完整性报告

功能：
    读取 clinical_data.json 和 pathological_data.json，逐字段统计缺失率，
    输出 completeness_report.csv 供数据运行方参考。

输入：
    - --hancock-root: Hancock 数据集根目录（含 StructuredData/ 子目录）
    - --output: 输出的 CSV 文件路径（默认 completeness_report.csv）
    - --dry-run: 使用脚本内置的 5 条 mock 患者数据，不读取真实文件

输出：
    completeness_report.csv
    列：field_name, total, missing_count, missing_rate_pct, example_value

运行示例：
    # dry-run（无需数据）
    python data_processing/parse_hancock.py --dry-run

    # 真实数据
    python data_processing/parse_hancock.py \\
        --hancock-root /path/to/HANCOCK \\
        --output completeness_report.csv
"""

import argparse
import csv
import json
from pathlib import Path
from typing import Any


# ── 内置 mock 数据（5 条假患者，用于 --dry-run）────────────────────────────
MOCK_CLINICAL = [
    {"patient_id": "0001", "age_at_initial_diagnosis": 63, "sex": "male",
     "smoking_status": "former", "primary_tumor_site": "Hypopharynx",
     "icd_code": "C13.9", "primarily_metastasis": False,
     "year_of_initial_diagnosis": 2012},
    {"patient_id": "0002", "age_at_initial_diagnosis": 55, "sex": "female",
     "smoking_status": "never", "primary_tumor_site": "Oropharynx",
     "icd_code": "C10.9", "primarily_metastasis": False,
     "year_of_initial_diagnosis": 2015},
    {"patient_id": "0003", "age_at_initial_diagnosis": 71, "sex": "male",
     "smoking_status": "current", "primary_tumor_site": "Oral Cavity",
     "icd_code": "C04.9", "primarily_metastasis": False,
     "year_of_initial_diagnosis": 2010},
    {"patient_id": "0004", "age_at_initial_diagnosis": 48, "sex": "male",
     "smoking_status": "never", "primary_tumor_site": "Larynx",
     "icd_code": "C32.0", "primarily_metastasis": False,
     "year_of_initial_diagnosis": 2018},
    {"patient_id": "0005", "age_at_initial_diagnosis": 67, "sex": "female",
     "smoking_status": "former", "primary_tumor_site": "Larynx",
     "icd_code": "C32.1", "primarily_metastasis": False,
     "year_of_initial_diagnosis": 2016},
]

MOCK_PATHOLOGICAL = [
    {"patient_id": "0001", "cT_stage": "cT3", "cN_stage": "cN2b",
     "pT_stage": "pT4a", "pN_stage": "pN2b", "resection_status": "R0",
     "perinodal_invasion": "yes", "lymphovascular_invasion_L": "no",
     "vascular_invasion_V": "no", "perineural_invasion_Pn": "yes",
     "grading_hpv": "G2", "infiltration_depth_in_mm": 8.5,
     "closest_resection_margin_in_cm": 0.15, "histologic_type": "SCC",
     "adjuvant_radiotherapy": "yes", "adjuvant_systemic_therapy": "yes",
     "adjuvant_chemoradiotherapy": "yes",
     "adjuvant_systemic_therapy_mode": "cisplatin"},
    {"patient_id": "0002", "cT_stage": "cT2", "cN_stage": "cN1",
     "pT_stage": "pT2", "pN_stage": "pN1", "resection_status": "R0",
     "perinodal_invasion": "no", "lymphovascular_invasion_L": "no",
     "vascular_invasion_V": "no", "perineural_invasion_Pn": "no",
     "grading_hpv": "G1", "infiltration_depth_in_mm": 4.0,
     "closest_resection_margin_in_cm": 0.30, "histologic_type": "SCC",
     "adjuvant_radiotherapy": "yes", "adjuvant_systemic_therapy": "no",
     "adjuvant_chemoradiotherapy": "no", "adjuvant_systemic_therapy_mode": None},
    {"patient_id": "0003", "cT_stage": "cT1", "cN_stage": "cN0",
     "pT_stage": "pT2", "pN_stage": "pN0", "resection_status": "R0",
     "perinodal_invasion": "no", "lymphovascular_invasion_L": None,
     "vascular_invasion_V": "no", "perineural_invasion_Pn": "no",
     "grading_hpv": "G2", "infiltration_depth_in_mm": None,
     "closest_resection_margin_in_cm": 0.20, "histologic_type": "SCC",
     "adjuvant_radiotherapy": "no", "adjuvant_systemic_therapy": "no",
     "adjuvant_chemoradiotherapy": "no", "adjuvant_systemic_therapy_mode": None},
    {"patient_id": "0004", "cT_stage": "cT2", "cN_stage": "cN0",
     "pT_stage": "pT2", "pN_stage": "pN0", "resection_status": "R0",
     "perinodal_invasion": "no", "lymphovascular_invasion_L": "no",
     "vascular_invasion_V": "no", "perineural_invasion_Pn": "no",
     "grading_hpv": "G2", "infiltration_depth_in_mm": 3.5,
     "closest_resection_margin_in_cm": 0.25, "histologic_type": "SCC",
     "adjuvant_radiotherapy": "no", "adjuvant_systemic_therapy": "no",
     "adjuvant_chemoradiotherapy": "no", "adjuvant_systemic_therapy_mode": None},
    {"patient_id": "0005", "cT_stage": "cT3", "cN_stage": "cN1",
     "pT_stage": None, "pN_stage": None, "resection_status": None,
     "perinodal_invasion": None, "lymphovascular_invasion_L": None,
     "vascular_invasion_V": None, "perineural_invasion_Pn": None,
     "grading_hpv": None, "infiltration_depth_in_mm": None,
     "closest_resection_margin_in_cm": None, "histologic_type": None,
     "adjuvant_radiotherapy": None, "adjuvant_systemic_therapy": None,
     "adjuvant_chemoradiotherapy": None, "adjuvant_systemic_therapy_mode": None},
]

# 重点检查字段列表（按优先级排序）
KEY_FIELDS = [
    "cT_stage", "cN_stage",  # Step 1 输入，必须完整
    "pT_stage", "pN_stage", "resection_status",
    "perinodal_invasion", "lymphovascular_invasion_L",
    "vascular_invasion_V", "perineural_invasion_Pn",
    "grading_hpv", "infiltration_depth_in_mm",
    "closest_resection_margin_in_cm", "histologic_type",
    "adjuvant_radiotherapy", "adjuvant_systemic_therapy",
    "adjuvant_chemoradiotherapy", "adjuvant_systemic_therapy_mode",
]


def load_hancock_data(
    hancock_root: Path,
    dry_run: bool,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Hancock 结构化数据加载。

    Args:
        hancock_root: Hancock 数据集根目录路径。
        dry_run: True 时返回内置 mock 数据，不读取真实文件。

    Returns:
        (clinical_records, pathological_records)：两个患者记录列表。

    Raises:
        FileNotFoundError: 真实模式下文件不存在时抛出。
    """
    pass


def compute_field_completeness(
    records: list[dict[str, Any]],
    fields: list[str],
) -> list[dict[str, Any]]:
    """按字段统计缺失率。

    Args:
        records: 患者记录列表，每条为 dict。
        fields: 需要统计的字段名列表。

    Returns:
        每个字段的统计结果列表，每条包含：
        field_name, total, missing_count, missing_rate_pct, example_value。
    """
    pass


def write_completeness_report(
    stats: list[dict[str, Any]],
    output_path: Path,
) -> None:
    """将完整性统计写入 CSV 文件。

    Args:
        stats: compute_field_completeness 的返回值。
        output_path: 输出 CSV 文件路径。
    """
    pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="解析 Hancock 结构化数据，输出字段完整性报告",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # dry-run（无需数据）
  python data_processing/parse_hancock.py --dry-run

  # 真实数据
  python data_processing/parse_hancock.py \\
      --hancock-root /path/to/HANCOCK \\
      --output completeness_report.csv
        """,
    )
    parser.add_argument(
        "--hancock-root",
        type=Path,
        default=Path("/path/to/HANCOCK"),
        help="Hancock 数据集根目录（含 StructuredData/ 子目录）",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("completeness_report.csv"),
        help="输出 CSV 文件路径（默认 completeness_report.csv）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="使用内置 mock 数据，不读取真实 Hancock 文件",
    )
    return parser.parse_args()


def main() -> None:
    """脚本主入口。"""
    parse_args()  # ensures --help works; business logic not yet implemented
    pass


if __name__ == "__main__":
    main()
