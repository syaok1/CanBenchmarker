"""
classify_larynx_icd.py — 按 ICD codes 区分声门喉癌与声门上喉癌

功能：
    Hancock 数据集将声门喉癌和声门上喉癌统一标注为"喉癌"。
    本脚本按 ICD-10 C32.x 编码自动归类，并将 C32.9（NOS）案例
    输出到专家审核列表。

ICD 规则：
    C32.0 → glottic（声门喉癌）
    C32.1 → supraglottic（声门上喉癌）
    C32.2 → subglottic（声门下，罕见）
    C32.9 → NOS（需专家人工确认，输出至审核列表）

输入：
    - --input: clinical_data.json 路径
    - --output: 专家审核 CSV 输出路径（C32.9 NOS 案例列表）
    - --dataset-dir: Case 目录（写入 meta.json icd_codes_larynx_subtype 字段）
    - --dry-run: 使用内置 mock 数据

输出：
    - expert_review/icd_larynx_review.csv
      列：patient_id, icd_code, auto_classification, needs_expert_review
    - 更新各患者 meta.json 的 icd_codes_larynx_subtype 字段

运行示例：
    python data_processing/classify_larynx_icd.py \\
        --input /path/to/HANCOCK/StructuredData/clinical_data.json \\
        --output expert_review/icd_larynx_review.csv \\
        --dry-run
"""

import argparse
import csv
import json
from pathlib import Path
from typing import Optional


# ICD C32.x 映射表
ICD_LARYNX_MAP: dict[str, str] = {
    "C32.0": "glottic",
    "C32.1": "supraglottic",
    "C32.2": "subglottic",
    "C32.9": "NOS",
}

MOCK_CLINICAL = [
    {"patient_id": "0004", "icd_code": "C32.0", "primary_tumor_site": "Larynx"},
    {"patient_id": "0005", "icd_code": "C32.1", "primary_tumor_site": "Larynx"},
    {"patient_id": "0006", "icd_code": "C32.9", "primary_tumor_site": "Larynx"},
    {"patient_id": "0007", "icd_code": "C32.0", "primary_tumor_site": "Larynx"},
    {"patient_id": "0001", "icd_code": "C13.9", "primary_tumor_site": "Hypopharynx"},
]


def classify_single_patient(
    patient_id: str,
    icd_code: str,
) -> tuple[Optional[str], bool]:
    """对单个患者按 ICD code 归类喉癌亚型。

    Args:
        patient_id: 患者 ID（如 "0004"）。
        icd_code: ICD-10 编码（如 "C32.0"）。

    Returns:
        (subtype, needs_expert_review)：
        subtype 为 "glottic"/"supraglottic"/"subglottic"/"NOS"/None（非喉癌）。
        needs_expert_review 为 True 表示该案例需专家人工确认。
    """
    pass


def classify_all(
    clinical_records: list[dict],
) -> list[dict]:
    """对所有患者进行 ICD 归类。

    仅处理 primary_tumor_site 为 "Larynx" 的患者，其他癌种跳过。

    Args:
        clinical_records: clinical_data.json 的患者记录列表。

    Returns:
        归类结果列表，每条包含：
        patient_id, icd_code, auto_classification, needs_expert_review。
    """
    pass


def write_review_csv(
    results: list[dict],
    output_path: Path,
) -> None:
    """将需要专家审核的 NOS 案例写入 CSV。

    Args:
        results: classify_all 的返回值。
        output_path: 输出 CSV 路径。
    """
    pass


def update_meta_jsons(
    results: list[dict],
    dataset_dir: Path,
) -> None:
    """将归类结果写入各患者 meta.json 的 icd_codes_larynx_subtype 字段。

    Args:
        results: classify_all 的返回值。
        dataset_dir: Case 数据集目录（含 Case_XXXX/ 子目录）。
    """
    pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="按 ICD codes 区分声门喉癌与声门上喉癌",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python data_processing/classify_larynx_icd.py \\
      --input /path/to/HANCOCK/StructuredData/clinical_data.json \\
      --output expert_review/icd_larynx_review.csv \\
      --dry-run
        """,
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("/path/to/HANCOCK/StructuredData/clinical_data.json"),
        help="clinical_data.json 路径",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("expert_review/icd_larynx_review.csv"),
        help="输出专家审核 CSV 路径",
    )
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=Path("./dataset/cases"),
        help="Case 目录（用于写入 meta.json），不指定则跳过写入",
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
