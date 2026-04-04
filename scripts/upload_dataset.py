"""
upload_dataset.py — 将本地数据集上传到 OSS/COS 云存储

功能：
    将 dataset/cases/ 下的 Case 文件增量上传到阿里云 OSS 或腾讯云 COS。
    仅上传新增或修改的文件（基于 ETag/MD5 比对）。

    目标存储路径：
        hnc-benchmark/dataset/cases/{case_id}/

    注：WSI 原始文件（.svs）不上传；仅上传 JSON 和 JPEG。

输入：
    - --config: config.yaml 路径（含 OSS/COS 配置）
    - --dataset-dir: 本地数据集目录（默认 ./dataset/cases）
    - --case-ids: 指定上传的 Case ID 列表（不指定则上传全部）
    - --dry-run: 仅打印待上传文件列表，不实际上传

运行示例：
    python scripts/upload_dataset.py \\
        --config config.yaml \\
        --dry-run

    python scripts/upload_dataset.py \\
        --config config.yaml \\
        --case-ids Case_0001 Case_0002
"""

import argparse
from pathlib import Path
from typing import Any


UPLOAD_EXTENSIONS = {".json", ".jpg", ".jpeg", ".md"}
SKIP_EXTENSIONS = {".svs"}  # WSI 原始文件不上传


def list_local_files(
    dataset_dir: Path,
    case_ids: list[str] | None = None,
) -> list[Path]:
    """列出本地数据集目录下需要上传的文件。

    Args:
        dataset_dir: 本地 dataset/cases/ 目录。
        case_ids: 指定的 Case ID 列表（None 表示全部）。

    Returns:
        需要上传的文件路径列表（已按 UPLOAD_EXTENSIONS 过滤）。
    """
    pass


def compute_file_md5(file_path: Path) -> str:
    """计算文件的 MD5 哈希（用于增量上传比对）。

    Args:
        file_path: 文件路径。

    Returns:
        十六进制 MD5 字符串。
    """
    pass


def upload_files(
    files: list[Path],
    dataset_dir: Path,
    config: dict[str, Any],
    dry_run: bool = False,
) -> dict[str, Any]:
    """批量上传文件到 OSS/COS。

    Args:
        files: 待上传文件列表。
        dataset_dir: 本地数据集根目录（用于计算相对路径）。
        config: 配置字典（含 oss 或 cos 配置）。
        dry_run: True 时仅打印，不实际上传。

    Returns:
        上传结果统计：{uploaded, skipped, failed, total}
    """
    pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="将本地数据集上传到 OSS/COS（增量上传）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # dry-run（只打印待上传文件列表）
  python scripts/upload_dataset.py --config config.yaml --dry-run

  # 上传全部
  python scripts/upload_dataset.py --config config.yaml

  # 上传指定 Case
  python scripts/upload_dataset.py \\
      --config config.yaml \\
      --case-ids Case_0001 Case_0002
        """,
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config.yaml"),
        help="配置文件路径（含 OSS/COS 配置）",
    )
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=Path("./dataset/cases"),
        help="本地数据集目录（默认 ./dataset/cases）",
    )
    parser.add_argument(
        "--case-ids",
        nargs="+",
        help="指定上传的 Case ID 列表（不指定则上传全部）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="仅打印待上传文件列表，不实际上传",
    )
    return parser.parse_args()


def main() -> None:
    """脚本主入口。"""
    parse_args()  # ensures --help works; business logic not yet implemented
    pass


if __name__ == "__main__":
    main()
