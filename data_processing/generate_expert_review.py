"""
generate_expert_review.py — 生成专家标注工作表

功能：
    汇总所有需要人工审核的项目，生成结构化的 CSV/XLSX 工作表，
    供专家批量审核和确认。

    生成以下工作表：
    1. evidence_anchor_review.csv   pT/R/histotype 对应原文短语（AI提取，需确认）
    2. data_contradiction_list.csv  矛盾数据（类型A/B，需修正）
    3. icd_larynx_review.csv        C32.9 NOS 声门归类（需人工确认）
    4. nccn_node_sample_review.csv  20% 抽样验证路径节点
    5. adjuvant_deviation_list.csv  指南与实际治疗不符案例
    6. leak_list.csv                cTcN 泄露片段（需人工删除）

    同时生成汇总 XLSX（每个工作表对应一个 Sheet）。

输入：
    - --dataset-dir: Case 数据集目录（含 Case_XXXX/ 子目录）
    - --output-dir: 专家审核文件输出目录
    - --sample-rate: NCCN 节点抽样比例（默认 0.20）
    - --dry-run: 使用 mock 数据

运行示例：
    python data_processing/generate_expert_review.py \\
        --dataset-dir ./dataset/cases \\
        --output-dir ./expert_review \\
        --dry-run
"""

import argparse
import csv
import json
import random
from pathlib import Path
from typing import Any


def collect_evidence_anchors(
    dataset_dir: Path,
    dry_run: bool = False,
) -> list[dict[str, Any]]:
    """从所有 step2_gt.json 收集 evidence anchor（AI提取，待专家确认）。

    Args:
        dataset_dir: Case 数据集目录。
        dry_run: True 时使用 mock 数据。

    Returns:
        evidence anchor 列表，每条包含：
        patient_id, field, gt_value, evidence_text, needs_confirmation。
    """
    pass


def collect_nccn_sample_review(
    dataset_dir: Path,
    sample_rate: float = 0.20,
    dry_run: bool = False,
) -> list[dict[str, Any]]:
    """抽样 20% 的案例用于 NCCN 节点专家验证。

    Args:
        dataset_dir: Case 数据集目录。
        sample_rate: 抽样比例（默认 0.20）。
        dry_run: True 时使用 mock 数据。

    Returns:
        抽样案例列表，每条包含：
        patient_id, nccn_node, cT_stage, cN_stage,
        tumor_site, expert_confirmed（空，待专家填写）。
    """
    pass


def collect_adjuvant_deviations(
    dataset_dir: Path,
    dry_run: bool = False,
) -> list[dict[str, Any]]:
    """收集指南建议与实际治疗不符的案例。

    类型A：指南应辅助治疗但数据显示未做（patient_declined）
    类型B：数据矛盾（由 detect_data_issues.py 已标记）

    Args:
        dataset_dir: Case 数据集目录。
        dry_run: True 时使用 mock 数据。

    Returns:
        偏差案例列表，每条包含：
        patient_id, deviation_type, guideline_recommendation,
        actual_treatment, notes。
    """
    pass


def write_review_files(
    output_dir: Path,
    evidence_anchors: list[dict],
    nccn_samples: list[dict],
    adjuvant_deviations: list[dict],
) -> None:
    """将所有审核文件写入输出目录。

    Args:
        output_dir: 输出目录路径。
        evidence_anchors: collect_evidence_anchors 的返回值。
        nccn_samples: collect_nccn_sample_review 的返回值。
        adjuvant_deviations: collect_adjuvant_deviations 的返回值。
    """
    pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="生成专家标注工作表（汇总所有需人工审核的项目）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python data_processing/generate_expert_review.py \\
      --dataset-dir ./dataset/cases \\
      --output-dir ./expert_review \\
      --dry-run
        """,
    )
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=Path("./dataset/cases"),
        help="Case 数据集目录（含 Case_XXXX/ 子目录）",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("./expert_review"),
        help="专家审核文件输出目录",
    )
    parser.add_argument(
        "--sample-rate",
        type=float,
        default=0.20,
        help="NCCN 节点抽样比例（默认 0.20 = 20%%）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="使用 mock 数据，不读取真实 Case 文件",
    )
    return parser.parse_args()


def main() -> None:
    """脚本主入口。"""
    parse_args()  # ensures --help works; business logic not yet implemented
    pass


if __name__ == "__main__":
    main()
