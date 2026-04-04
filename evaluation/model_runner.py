"""
model_runner.py — 统一多模型调用接口

功能：
    封装多个 MLLM 提供商的 API 调用，处理四步诊疗流程的
    输入构造、图像编码和输出解析。

支持的模型后端：
    - OpenAI（GPT-4o, GPT-4V）
    - Anthropic（claude-sonnet-4-6, claude-opus-4-6）
    - Google（Gemini Pro Vision）
    - 本地模型（通过 ollama 或 vllm，兼容 OpenAI API 格式）

输入：
    - --model: 模型名称，如 "gpt-4o", "claude-sonnet-4-6"
    - --case-dir: Case 目录路径
    - --output: 输出目录（结果 JSON 写入此处）
    - --step: 运行单步（1-4），不指定则运行全部四步
    - --mode: "AR"（级联）或 "IND"（每步注入GT）
    - --mock: 不调用真实 API，返回预设假输出（用于调试评分器）

运行示例：
    # 运行单 Case 全部步骤（真实 API）
    python evaluation/model_runner.py \\
        --model gpt-4o \\
        --case-dir ./dataset/cases/Case_0001 \\
        --output ./results/gpt-4o/Case_0001

    # mock 模式（调试评分器）
    python evaluation/model_runner.py \\
        --model gpt-4o \\
        --case-dir ./dataset/cases/Case_0001 \\
        --output ./results/gpt-4o/Case_0001 \\
        --mock
"""

import argparse
import json
from pathlib import Path
from typing import Any, Optional


SUPPORTED_PROVIDERS = {
    "gpt-4o": "openai",
    "gpt-4-vision-preview": "openai",
    "claude-sonnet-4-6": "anthropic",
    "claude-opus-4-6": "anthropic",
    "gemini-pro-vision": "google",
    "local": "local",
}


class ModelRunner:
    """统一多模型调用接口。

    Args:
        model_name: 模型名称，如 "gpt-4o"。
        api_key: 对应提供商的 API Key。
        mock: True 时不调用真实 API，返回预设假输出。
    """

    def __init__(
        self,
        model_name: str,
        api_key: str = "",
        mock: bool = False,
    ) -> None:
        pass

    def run_step(
        self,
        step: int,
        case_dir: Path,
        previous_outputs: Optional[dict[str, Any]] = None,
        mode: str = "AR",
    ) -> dict[str, Any]:
        """运行单个步骤的模型推理。

        Args:
            step: 步骤编号（1-4）。
            case_dir: Case 目录路径。
            previous_outputs: 前步骤输出（AR 模式为模型自身输出，
                IND 模式为 GT）。
            mode: "AR" 或 "IND"。

        Returns:
            模型原始 JSON 输出字典（已解析）。

        Raises:
            ValueError: 模型输出无法解析为有效 JSON 时。
            RuntimeError: API 调用失败时（含重试后仍失败）。
        """
        pass

    def run_all_steps(
        self,
        case_dir: Path,
        mode: str = "AR",
    ) -> dict[str, dict[str, Any]]:
        """运行完整四步推理链。

        Args:
            case_dir: Case 目录路径。
            mode: "AR"（级联传播）或 "IND"（每步注入GT）。

        Returns:
            各步骤输出字典：{"step1": {...}, "step2": {...}, ...}
        """
        pass

    def _call_api(
        self,
        prompt: str,
        images: Optional[list[dict]] = None,
        max_tokens: int = 4096,
    ) -> str:
        """调用模型 API 获取原始文本输出。

        Args:
            prompt: 输入 Prompt 文本。
            images: 图像列表（base64 格式，Step 3 使用）。
            max_tokens: 最大生成 token 数。

        Returns:
            模型原始文本响应。

        Raises:
            RuntimeError: API 调用失败（已重试 3 次）时。
        """
        pass

    def _parse_json_output(
        self,
        raw_output: str,
    ) -> dict[str, Any]:
        """从模型原始输出中提取并解析 JSON。

        处理模型可能在 JSON 前后附加解释文字的情况。

        Args:
            raw_output: 模型原始文本输出。

        Returns:
            解析后的字典。

        Raises:
            ValueError: 无法找到有效 JSON 时。
        """
        pass

    def _get_mock_output(self, step: int, case_dir: Path) -> dict[str, Any]:
        """返回预设的假输出（mock 模式）。

        Args:
            step: 步骤编号。
            case_dir: Case 目录（用于读取 GT 作为 mock 输出）。

        Returns:
            该步骤的 mock 输出字典（基于 GT 加入一些随机误差）。
        """
        pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="统一多模型调用接口，运行 HNC-Benchmark 四步推理",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # 运行单 Case（真实 API）
  python evaluation/model_runner.py \\
      --model gpt-4o \\
      --case-dir ./dataset/cases/Case_0001 \\
      --output ./results/gpt-4o/Case_0001

  # mock 模式（调试评分器，不调用真实 API）
  python evaluation/model_runner.py \\
      --model gpt-4o \\
      --case-dir ./dataset/cases/Case_0001 \\
      --output ./results/gpt-4o/Case_0001 \\
      --mock

支持的模型：
  openai:    gpt-4o, gpt-4-vision-preview
  anthropic: claude-sonnet-4-6, claude-opus-4-6
  google:    gemini-pro-vision
  local:     local（需要兼容 OpenAI API 的本地服务）
        """,
    )
    parser.add_argument("--model", required=True, help="模型名称")
    parser.add_argument(
        "--case-dir",
        type=Path,
        required=True,
        help="Case 目录路径",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="结果输出目录",
    )
    parser.add_argument(
        "--step",
        type=int,
        choices=[1, 2, 3, 4],
        help="运行单步（1-4），不指定则运行全部四步",
    )
    parser.add_argument(
        "--mode",
        choices=["AR", "IND"],
        default="AR",
        help="评测模式：AR=级联传播，IND=每步注入GT（默认 AR）",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="不调用真实 API，返回基于 GT 的假输出（用于调试评分器）",
    )
    return parser.parse_args()


def main() -> None:
    """脚本主入口。"""
    parse_args()  # ensures --help works; business logic not yet implemented
    pass


if __name__ == "__main__":
    main()
