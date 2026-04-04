"""
record_ln_wsi_status.py — 记录每个患者的淋巴结 WSI 可用状态

功能：
    检查 WSI_LymphNode/ 目录中的文件存在性，结合 pN 状态，
    确定每个患者的淋巴结 WSI 可用状态，写入 meta.json。

    处理规则（来自 hnc-benchmark-context-v5.md 第4节）：
    - pN0：ln_wsi_missing_reason = "pN0"（无需 WSI，评分时输出 not_applicable）
    - pN+ 且文件存在：ln_wsi_missing_reason = null（正常）
    - pN+ 且文件不存在：ln_wsi_missing_reason = "specimen_unavailable"

输入：
    - --ln-wsi-dir: WSI_LymphNode/ 目录
    - --pathological-data: pathological_data.json 路径
    - --dataset-dir: Case 目录（读写各患者 meta.json）
    - --dry-run: 使用内置 mock 数据

输出：
    更新各患者 meta.json 中的以下字段：
    - has_lymphnode_wsi (bool)
    - ln_wsi_missing_reason (str | null)：null/"pN0"/"specimen_unavailable"

运行示例：
    python data_processing/record_ln_wsi_status.py \\
        --ln-wsi-dir /path/to/HANCOCK/WSI_LymphNode \\
        --pathological-data /path/to/HANCOCK/StructuredData/pathological_data.json \\
        --dataset-dir ./dataset/cases \\
        --dry-run
"""

import argparse
import json
from pathlib import Path
from typing import Optional


MOCK_PATHOLOGICAL = [
    {"patient_id": "0001", "pN_stage": "pN2b"},
    {"patient_id": "0002", "pN_stage": "pN0"},
    {"patient_id": "0003", "pN_stage": "pN1"},
    {"patient_id": "0004", "pN_stage": "pN0"},
    {"patient_id": "0005", "pN_stage": "pN2a"},
]

MOCK_LN_WSI_FILES = {"0001", "0003"}  # 模拟只有这两个患者有淋巴结 WSI


def get_ln_wsi_status(
    patient_id: str,
    pN_stage: str,
    ln_wsi_dir: Path,
    dry_run: bool = False,
) -> tuple[bool, Optional[str]]:
    """判断单个患者的淋巴结 WSI 状态。

    Args:
        patient_id: 患者 ID。
        pN_stage: 术后 N 分期，如 "pN0", "pN2b"。
        ln_wsi_dir: WSI_LymphNode/ 目录路径。
        dry_run: True 时使用 MOCK_LN_WSI_FILES 判断文件存在性。

    Returns:
        (has_wsi, missing_reason)：
        has_wsi 表示淋巴结 WSI 文件实际存在。
        missing_reason：null/"pN0"/"specimen_unavailable"。
    """
    pass


def update_meta_json(
    case_dir: Path,
    has_lymphnode_wsi: bool,
    ln_wsi_missing_reason: Optional[str],
) -> None:
    """更新患者 meta.json 中的淋巴结 WSI 状态字段。

    若 meta.json 不存在，跳过并打印警告。

    Args:
        case_dir: 患者 Case 目录（含 meta.json）。
        has_lymphnode_wsi: 是否有淋巴结 WSI 文件。
        ln_wsi_missing_reason: 缺失原因（None/"pN0"/"specimen_unavailable"）。
    """
    pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="记录每个患者的淋巴结 WSI 可用状态，写入 meta.json",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python data_processing/record_ln_wsi_status.py \\
      --ln-wsi-dir /path/to/HANCOCK/WSI_LymphNode \\
      --pathological-data /path/to/HANCOCK/StructuredData/pathological_data.json \\
      --dataset-dir ./dataset/cases \\
      --dry-run
        """,
    )
    parser.add_argument(
        "--ln-wsi-dir",
        type=Path,
        default=Path("/path/to/HANCOCK/WSI_LymphNode"),
        help="WSI_LymphNode/ 目录",
    )
    parser.add_argument(
        "--pathological-data",
        type=Path,
        default=Path("/path/to/HANCOCK/StructuredData/pathological_data.json"),
        help="pathological_data.json 路径",
    )
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=Path("./dataset/cases"),
        help="Case 数据集目录（含 Case_XXXX/ 子目录）",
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
