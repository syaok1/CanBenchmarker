"""
detect_cTcN_leak.py — 扫描手术报告和病史文本，检测 cT/cN 明确描述

功能：
    部分手术报告或病史中可能直接写出临床分期（如 "cT3 cN2b"），
    若不处理会导致 Step 2 输入存在 GT 泄露。
    本脚本扫描所有文本文件，标记含泄露的案例，供人工删除相关内容。

    注意：脚本不自动修改文本，仅输出标记列表。

关键词：
    cT0~cT4b, cN0~cN3, clinical staging, 临床分期, clinical stage

输入：
    - --text-dir: TextData/ 根目录（含 reports_english/ 和 histories_english/）
    - --output: 泄露列表 CSV 输出路径
    - --dry-run: 使用内置含关键词的假文本验证逻辑

输出：
    leak_list.csv
    列：patient_id, file_path, matched_keyword, leaked_snippet (±50 chars)

    同时在控制台打印泄露案例数量和 patient_id 列表。

运行示例：
    python data_processing/detect_cTcN_leak.py \\
        --text-dir /path/to/HANCOCK/TextData \\
        --output expert_review/leak_list.csv \\
        --dry-run
"""

import argparse
import csv
import re
from pathlib import Path
from typing import Any


# 检测关键词（正则，忽略大小写）
LEAK_PATTERNS = [
    r"\bcT[0-4][a-b]?\b",      # cT0, cT1, cT2, cT3, cT4, cT4a, cT4b
    r"\bcN[0-3][a-c]?\b",      # cN0, cN1, cN2, cN2a, cN2b, cN2c, cN3
    r"clinical\s+stag",        # clinical staging / clinical stage
    r"临床分期",
    r"clinical\s+T\s*stage",
    r"clinical\s+N\s*stage",
]

MOCK_TEXTS = {
    "0001": {
        "report": "The tumor was staged as cT3 cN2b before surgery. Total laryngopharyngectomy performed.",
        "history": "Patient presented with dysphagia. No prior head and neck cancer.",
    },
    "0002": {
        "report": "Wide resection of the floor of mouth. Margins clear.",
        "history": "Long history of smoking. Clinical staging performed prior to surgery.",
    },
    "0003": {
        "report": "Partial glossectomy with right neck dissection. Frozen sections negative.",
        "history": "No significant medical history.",
    },
    "0004": {
        "report": "Total laryngectomy. Histopathology confirmed SCC G2. cT2 was assessed preoperatively.",
        "history": "Former smoker, 30 pack-years.",
    },
    "0005": {
        "report": "Supraglottic laryngectomy with bilateral neck dissection.",
        "history": "Hypertension, no prior cancer.",
    },
}


def scan_text_for_leaks(
    text: str,
    patient_id: str,
    file_path: str,
) -> list[dict[str, Any]]:
    """扫描单个文本文件，返回所有匹配的泄露片段。

    Args:
        text: 文件内容字符串。
        patient_id: 患者 ID。
        file_path: 文件路径（用于报告）。

    Returns:
        匹配结果列表，每条包含：
        patient_id, file_path, matched_keyword, leaked_snippet。
    """
    pass


def scan_all_texts(
    text_dir: Path,
    dry_run: bool,
) -> list[dict[str, Any]]:
    """扫描所有手术报告和病史文本。

    Args:
        text_dir: TextData/ 根目录（含 reports_english/ 和 histories_english/）。
        dry_run: True 时使用内置 MOCK_TEXTS，不读取真实文件。

    Returns:
        所有泄露匹配结果的合并列表。
    """
    pass


def write_leak_csv(
    leaks: list[dict[str, Any]],
    output_path: Path,
) -> None:
    """将泄露结果写入 CSV。

    Args:
        leaks: scan_all_texts 的返回值。
        output_path: 输出 CSV 路径。
    """
    pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="扫描手术报告和病史文本，检测 cT/cN 明确描述（GT 泄露）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python data_processing/detect_cTcN_leak.py \\
      --text-dir /path/to/HANCOCK/TextData \\
      --output expert_review/leak_list.csv \\
      --dry-run
        """,
    )
    parser.add_argument(
        "--text-dir",
        type=Path,
        default=Path("/path/to/HANCOCK/TextData"),
        help="TextData/ 根目录（含 reports_english/ 和 histories_english/）",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("expert_review/leak_list.csv"),
        help="泄露列表 CSV 输出路径",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="使用内置含关键词的假文本验证逻辑",
    )
    return parser.parse_args()


def main() -> None:
    """脚本主入口。"""
    parse_args()  # ensures --help works; business logic not yet implemented
    pass


if __name__ == "__main__":
    main()
