"""
run_benchmark.py — 批量评测主入口

功能：
    批量运行指定模型对所有评测案例的四步推理，
    并对每个 Case 进行完整评分。支持断点续跑。

输出目录结构：
    results/{model_name}/{case_id}/
        step{n}_output.json    模型原始输出
        step{n}_score.json     该步骤评分结果
        case_report.json       完整评分报告

运行示例：
    # 完整评测（AR 模式）
    python evaluation/run_benchmark.py \\
        --model gpt-4o \\
        --dataset-dir ./dataset/cases \\
        --case-list ./dataset/benchmark_cases.json \\
        --output-dir ./results \\
        --mode AR

    # IND 模式（每步注入GT）
    python evaluation/run_benchmark.py \\
        --model claude-sonnet-4-6 \\
        --dataset-dir ./dataset/cases \\
        --case-list ./dataset/benchmark_cases.json \\
        --output-dir ./results \\
        --mode IND \\
        --resume

    # mock 模式（不调用真实 API，用于调试评分器）
    python evaluation/run_benchmark.py \\
        --model gpt-4o \\
        --dataset-dir ./dataset/cases \\
        --case-list ./dataset/benchmark_cases.json \\
        --output-dir ./results \\
        --mode AR \\
        --mock
"""

import argparse
import json
from pathlib import Path
from typing import Any


def load_case_list(
    case_list_path: Path,
    dataset_dir: Path,
    difficulty_filter: list[str] | None = None,
) -> list[Path]:
    """加载评测案例列表。

    Args:
        case_list_path: benchmark_cases.json 路径。
        dataset_dir: Case 数据集目录。
        difficulty_filter: 按难度过滤，如 ["Hard", "Medium"]，None 不过滤。

    Returns:
        Case 目录路径列表。

    Raises:
        FileNotFoundError: case_list_path 不存在时。
    """
    pass


def is_case_complete(
    result_dir: Path,
    mode: str,
) -> bool:
    """检查某 Case 是否已有完整评测结果（用于断点续跑）。

    Args:
        result_dir: 该 Case 的结果目录。
        mode: 评测模式（"AR"/"IND"）。

    Returns:
        True 表示已有完整结果，断点续跑时跳过。
    """
    pass


def run_single_case(
    case_dir: Path,
    model_name: str,
    output_dir: Path,
    config: dict[str, Any],
    mode: str = "AR",
    mock: bool = False,
) -> dict[str, Any]:
    """运行单个 Case 的完整评测（推理 + 评分）。

    Args:
        case_dir: Case 目录路径。
        model_name: 模型名称。
        output_dir: 结果输出目录。
        config: 配置字典（含 api_key 等）。
        mode: "AR" 或 "IND"。
        mock: True 时使用 mock 推理（不调用真实 API）。

    Returns:
        Case 评分报告字典。
    """
    pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="HNC-Benchmark 批量评测主入口",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # AR 模式完整评测
  python evaluation/run_benchmark.py \\
      --model gpt-4o \\
      --dataset-dir ./dataset/cases \\
      --case-list ./dataset/benchmark_cases.json \\
      --output-dir ./results \\
      --mode AR

  # mock 模式（调试评分器）
  python evaluation/run_benchmark.py \\
      --model gpt-4o \\
      --dataset-dir ./dataset/cases \\
      --case-list ./dataset/benchmark_cases.json \\
      --output-dir ./results \\
      --mock

  # 断点续跑（跳过已完成的 Case）
  python evaluation/run_benchmark.py \\
      --model gpt-4o \\
      --dataset-dir ./dataset/cases \\
      --case-list ./dataset/benchmark_cases.json \\
      --output-dir ./results \\
      --resume
        """,
    )
    parser.add_argument("--model", required=True, help="模型名称，如 gpt-4o")
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=Path("./dataset/cases"),
        help="Case 数据集目录",
    )
    parser.add_argument(
        "--case-list",
        type=Path,
        default=Path("./dataset/benchmark_cases.json"),
        help="评测集案例列表 JSON",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("./results"),
        help="结果输出目录（默认 ./results）",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config.yaml"),
        help="配置文件路径（默认 config.yaml）",
    )
    parser.add_argument(
        "--mode",
        choices=["AR", "IND"],
        default="AR",
        help="评测模式：AR=级联传播，IND=每步注入GT（默认 AR）",
    )
    parser.add_argument(
        "--difficulty",
        nargs="+",
        choices=["Simple", "Medium", "Hard"],
        help="按难度过滤评测案例（不指定则评测全部）",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="断点续跑，跳过已有完整结果的 Case",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="不调用真实 API，使用 mock 输出（调试评分器）",
    )
    return parser.parse_args()


def main() -> None:
    """脚本主入口。"""
    parse_args()  # ensures --help works; business logic not yet implemented
    pass


if __name__ == "__main__":
    main()
