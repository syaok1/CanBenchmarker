"""
clean_surgery_reports.py — 检测手术报告中的辅助治疗建议段落

功能：
    手术报告中外科医生直接给出的辅助治疗建议（如"建议术后放疗"）
    会造成 Step 4 的 GT 泄露，必须从 Step 2 输入中删除。

    本脚本扫描所有手术报告，标记含辅助治疗建议的段落，
    输出待人工确认和删除的列表。脚本不自动修改文件。

检测关键词（英文）：
    adjuvant, postoperative radiation, recommend radiation,
    postoperative chemo, suggest radiation, further treatment,
    follow-up treatment

输入：
    - --text-dir: reports_english/ 目录路径
    - --output: 标记列表 CSV 输出路径
    - --dry-run: 使用内置含关键词的假报告验证逻辑

输出：
    adjuvant_suggestion_list.csv
    列：patient_id, file_path, matched_keyword, matched_sentence

    注：人工确认后需手动删去对应句子/段落，保存修改后的报告文本。

运行示例：
    python data_processing/clean_surgery_reports.py \\
        --text-dir /path/to/HANCOCK/TextData/reports_english \\
        --output expert_review/adjuvant_suggestion_list.csv \\
        --dry-run
"""

import argparse
import csv
import re
from pathlib import Path
from typing import Any


ADJUVANT_PATTERNS = [
    r"adjuvant",
    r"postoperative\s+radi",
    r"recommend\s+radi",
    r"postoperative\s+chemo",
    r"suggest\s+radi",
    r"further\s+treatment\s+recommend",
    r"follow.up\s+treatment",
    r"radiotherapy\s+is\s+recommended",
    r"chemotherapy\s+is\s+recommended",
]

MOCK_REPORTS = {
    "0001": (
        "Total laryngopharyngectomy was performed. "
        "Resection margins were free of tumor. "
        "Postoperative radiation therapy is recommended given the extent of disease."
    ),
    "0002": (
        "Wide local excision of the floor of mouth. "
        "Bilateral selective neck dissection performed. "
        "No evidence of perineural invasion. Margins clear."
    ),
    "0003": (
        "Partial glossectomy with right level I-III neck dissection. "
        "Frozen sections negative. The surgeon recommends adjuvant chemoradiation."
    ),
    "0004": (
        "Supraglottic laryngectomy. "
        "Histopathology confirmed squamous cell carcinoma G2. "
        "No lymphovascular invasion identified."
    ),
    "0005": (
        "Hemiglossectomy. Multiple lymph nodes positive for metastatic SCC. "
        "Perineural invasion present. Suggest further treatment with radiation."
    ),
}


def scan_report_for_adjuvant(
    text: str,
    patient_id: str,
    file_path: str,
) -> list[dict[str, Any]]:
    """扫描单个报告文本，返回含辅助治疗建议的句子。

    Args:
        text: 报告文本内容。
        patient_id: 患者 ID。
        file_path: 文件路径（用于报告）。

    Returns:
        匹配结果列表，每条包含：
        patient_id, file_path, matched_keyword, matched_sentence。
    """
    pass


def scan_all_reports(
    text_dir: Path,
    dry_run: bool,
) -> list[dict[str, Any]]:
    """扫描所有手术报告。

    Args:
        text_dir: reports_english/ 目录路径。
        dry_run: True 时使用内置 MOCK_REPORTS，不读取真实文件。

    Returns:
        所有匹配结果的合并列表。
    """
    pass


def write_suggestion_csv(
    suggestions: list[dict[str, Any]],
    output_path: Path,
) -> None:
    """将辅助治疗建议标记写入 CSV。

    Args:
        suggestions: scan_all_reports 的返回值。
        output_path: 输出 CSV 路径。
    """
    pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="检测手术报告中的辅助治疗建议段落（GT 泄露防护）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python data_processing/clean_surgery_reports.py \\
      --text-dir /path/to/HANCOCK/TextData/reports_english \\
      --output expert_review/adjuvant_suggestion_list.csv \\
      --dry-run
        """,
    )
    parser.add_argument(
        "--text-dir",
        type=Path,
        default=Path("/path/to/HANCOCK/TextData/reports_english"),
        help="reports_english/ 目录路径",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("expert_review/adjuvant_suggestion_list.csv"),
        help="标记列表 CSV 输出路径",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="使用内置含关键词的假报告验证逻辑",
    )
    return parser.parse_args()


def main() -> None:
    """脚本主入口。"""
    parse_args()  # ensures --help works; business logic not yet implemented
    pass


if __name__ == "__main__":
    main()
