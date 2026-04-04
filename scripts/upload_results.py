"""
upload_results.py — 将评测结果上传到 OSS/COS 并触发排行榜更新

功能：
    将 results/{model_name}/ 下的评测结果上传到云存储，
    并更新 public/leaderboard.json 文件。

    目标存储路径：
        hnc-benchmark/results/{model_name}/{case_id}/

    排行榜更新：
        hnc-benchmark/public/leaderboard.json

输入：
    - --config: config.yaml 路径
    - --results-dir: 本地评测结果目录（如 ./results/gpt-4o）
    - --model-name: 模型名称（用于排行榜显示）
    - --leaderboard-entry: 排行榜条目 JSON 文件（由 results_aggregator.py 生成）
    - --dry-run: 仅打印，不实际上传

运行示例：
    # 先生成排行榜条目
    python evaluation/results_aggregator.py \\
        --results-dir ./results/gpt-4o \\
        --output leaderboard_entry.json

    # 再上传结果和更新排行榜
    python scripts/upload_results.py \\
        --config config.yaml \\
        --results-dir ./results/gpt-4o \\
        --model-name "GPT-4o" \\
        --leaderboard-entry leaderboard_entry.json \\
        --dry-run
"""

import argparse
import json
from pathlib import Path
from typing import Any


def upload_model_results(
    results_dir: Path,
    config: dict[str, Any],
    dry_run: bool = False,
) -> dict[str, Any]:
    """上传模型评测结果目录到 OSS/COS。

    Args:
        results_dir: 本地评测结果目录（含 Case_XXXX/ 子目录）。
        config: 配置字典（含 oss 或 cos 配置）。
        dry_run: True 时仅打印，不实际上传。

    Returns:
        上传结果统计：{uploaded, skipped, failed, total}
    """
    pass


def update_leaderboard(
    leaderboard_entry: dict[str, Any],
    config: dict[str, Any],
    dry_run: bool = False,
) -> None:
    """下载现有 leaderboard.json，合并新条目后重新上传。

    Args:
        leaderboard_entry: 新的排行榜条目（results_aggregator.py 生成）。
        config: 配置字典。
        dry_run: True 时仅打印新排行榜内容，不实际上传。
    """
    pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="上传评测结果并触发排行榜更新",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python scripts/upload_results.py \\
      --config config.yaml \\
      --results-dir ./results/gpt-4o \\
      --model-name "GPT-4o" \\
      --leaderboard-entry leaderboard_entry.json \\
      --dry-run
        """,
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config.yaml"),
        help="配置文件路径",
    )
    parser.add_argument(
        "--results-dir",
        type=Path,
        required=True,
        help="本地评测结果目录（如 ./results/gpt-4o）",
    )
    parser.add_argument(
        "--model-name",
        required=True,
        help="模型名称（用于排行榜显示）",
    )
    parser.add_argument(
        "--leaderboard-entry",
        type=Path,
        help="排行榜条目 JSON 文件（由 results_aggregator.py 生成）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="仅打印，不实际上传",
    )
    return parser.parse_args()


def main() -> None:
    """脚本主入口。"""
    parse_args()  # ensures --help works; business logic not yet implemented
    pass


if __name__ == "__main__":
    main()
