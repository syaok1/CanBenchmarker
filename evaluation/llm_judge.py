"""
llm_judge.py — LLM-as-Judge 评分封装

功能：
    使用 Claude claude-sonnet-4-6 对自由文本字段进行评判。
    每个字段评估2次取多数（防止随机性）。
    支持 --mock 模式跳过真实 API 调用（返回预设结果）。

评判字段（来自 context-v5 第8节，40% 权重部分）：
    nccn_pathway_reasoning：NCCN 路径推演逻辑
    pT_stage_evidence：pT 分期依据原文
    histotype_evidence：组织型依据原文
    resection_evidence：切缘状态依据原文

评判标准（3条，逐条 T/F）：
    1. 内容基于提供的原始信息，无幻觉
    2. 逻辑可追溯，结论与依据有因果关系
    3. 领域术语使用准确

输入（作为可导入模块）：
    from evaluation.llm_judge import LLMJudge
    judge = LLMJudge(api_key="sk-...", model="claude-sonnet-4-6")
    result = judge.evaluate(
        field_name="nccn_pathway_reasoning",
        predicted_text="...",
        source_context="...",
        criteria=["无幻觉", "逻辑可追溯", "术语准确"],
        mock=False,
    )
    # 返回：{"criteria_results": [True, True, False], "score": 0.67}
"""

from typing import Optional


DEFAULT_CRITERIA = [
    "内容基于提供的原始信息，无幻觉（不引用输入中未出现的信息）",
    "逻辑可追溯，结论与依据之间有明确因果关系",
    "医学领域术语使用准确，符合 NCCN 标准表述",
]

MOCK_RESULTS = {
    "nccn_pathway_reasoning": {"criteria_results": [True, True, True], "score": 1.0},
    "pT_stage_evidence": {"criteria_results": [True, True, False], "score": 0.67},
    "histotype_evidence": {"criteria_results": [True, False, True], "score": 0.67},
    "resection_evidence": {"criteria_results": [False, True, True], "score": 0.67},
}


class LLMJudge:
    """LLM-as-Judge 评分器，封装 Anthropic Claude API 调用。

    Args:
        api_key: Anthropic API Key（mock=True 时可传空字符串）。
        model: 评判模型 ID（默认 claude-sonnet-4-6）。
        eval_rounds: 每字段评估次数，取多数（默认 2）。
    """

    def __init__(
        self,
        api_key: str,
        model: str = "claude-sonnet-4-6",
        eval_rounds: int = 2,
    ) -> None:
        pass

    def evaluate(
        self,
        field_name: str,
        predicted_text: str,
        source_context: str,
        criteria: Optional[list[str]] = None,
        mock: bool = False,
    ) -> dict:
        """对单个自由文本字段进行 LLM 评判。

        Args:
            field_name: 字段名，如 "nccn_pathway_reasoning"。
            predicted_text: 模型输出的文本内容。
            source_context: 原始输入（用于核验无幻觉）。
            criteria: 评判标准列表（None 时使用 DEFAULT_CRITERIA）。
            mock: True 时返回 MOCK_RESULTS 对应结果，不调用真实 API。

        Returns:
            {
              "criteria_results": list[bool],  # 每条标准 T/F
              "score": float,                  # 满足率 (n_true / n_criteria)
              "raw_responses": list[str],       # 原始 API 响应（mock 时为空）
            }
        """
        pass

    def _call_api_once(
        self,
        prompt: str,
        criteria: list[str],
    ) -> list[bool]:
        """调用一次 Claude API 进行评判。

        Args:
            prompt: 完整评判提示词（含原文、待评文本、评分标准）。
            criteria: 评判标准列表（用于解析输出）。

        Returns:
            每条标准对应的 bool 列表。
        """
        pass

    def _build_judge_prompt(
        self,
        field_name: str,
        predicted_text: str,
        source_context: str,
        criteria: list[str],
    ) -> str:
        """构建评判 Prompt。

        格式：
            系统角色设定（临床评判者）
            原始输入上下文
            待评文本
            评判标准（编号列表）
            输出格式要求（JSON，每条标准 T/F）

        Args:
            field_name: 字段名（用于上下文描述）。
            predicted_text: 待评文本。
            source_context: 原始输入上下文。
            criteria: 评判标准列表。

        Returns:
            完整 Prompt 字符串。
        """
        pass

    def _majority_vote(
        self,
        results_per_round: list[list[bool]],
    ) -> list[bool]:
        """多轮结果取多数投票。

        Args:
            results_per_round: 每轮评判结果（每条标准 bool 列表）。

        Returns:
            多数投票后的最终结果列表。
        """
        pass

    def evaluate_step(
        self,
        step_predictions: dict,
        step_name: str,
        source_context: str,
        mock: bool = False,
    ) -> dict:
        """对一步骤的所有自由文本字段进行批量评判。

        Args:
            step_predictions: 该步骤的模型输出字典（含自由文本字段）。
            step_name: "step1"/"step2"/"step3"/"step4"。
            source_context: 该步骤的原始输入上下文（用于核验）。
            mock: True 时使用 mock 结果。

        Returns:
            各字段评判结果字典 {field_name: evaluate() 返回值}。
        """
        pass
