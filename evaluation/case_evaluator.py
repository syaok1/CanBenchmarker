"""
case_evaluator.py — 单 Case 完整评分器

功能：
    整合 StructuredScorer、LLMJudge 和 SafetyChecker，
    对单个 Case 进行完整四步评分，生成结构化评分报告。

评分体系（来自 context-v5 第8节）：
    步骤权重：Step1=25%, Step2=20%, Step3=30%, Step4=25%
    每步内部：60%×结构化字段 + 40%×LLM-Judge
    Step4：20%×汇总子任务 + 80%×决策子任务
    Case总分：Σ(权重×步骤分) × safety_multiplier
    AR Score 和 IND Score 分别报告

Step 1 口咽癌附加子任务：独立评分，不计入总分，单独报告。

输入（作为可导入模块）：
    from evaluation.case_evaluator import CaseEvaluator
    evaluator = CaseEvaluator(config)
    report = evaluator.evaluate(
        case_dir=Path("./dataset/cases/Case_0001"),
        model_output_dir=Path("./results/gpt4o/Case_0001"),
        mode="AR",
    )
"""

from pathlib import Path
from typing import Any


class CaseEvaluator:
    """单 Case 完整评分器。

    Args:
        config: 配置字典（含 api_key, judge_model 等）。
        mock_judge: True 时使用 mock LLM-Judge（不调用真实 API）。
    """

    def __init__(
        self,
        config: dict[str, Any],
        mock_judge: bool = False,
    ) -> None:
        pass

    def evaluate(
        self,
        case_dir: Path,
        model_output_dir: Path,
        mode: str = "AR",
    ) -> dict[str, Any]:
        """对单个 Case 进行完整四步评分。

        Args:
            case_dir: Case 目录路径（含 step*_gt.json 和 meta.json）。
            model_output_dir: 模型输出目录（含 step*_output.json）。
            mode: "AR"（级联传播）或 "IND"（每步注入GT）。

        Returns:
            完整评分报告字典：
            {
              "case_id": str,
              "mode": str,
              "total_score": float,
              "step_scores": {
                "step1": {"structured": float, "llm_judge": float, "combined": float},
                "step2": ..., "step3": ..., "step4": ...
              },
              "css_score": float,
              "safety_multiplier": float,
              "safety_flags": list[str],
              "p16_subtask_score": float | None,  # 口咽癌时有值
              "field_scores": {...},  # 各字段详细分数
            }
        """
        pass

    def evaluate_step1(
        self,
        predicted: dict[str, Any],
        ground_truth: dict[str, Any],
        meta: dict[str, Any],
        case_input: dict[str, Any],
    ) -> dict[str, Any]:
        """评估 Step 1（临床分期 + NCCN路径 + 治疗决策）。

        Args:
            predicted: Step 1 模型输出。
            ground_truth: step1_gt.json 内容。
            meta: 患者 meta.json。
            case_input: step1_input.json（用于 LLM-Judge 上下文）。

        Returns:
            Step 1 评分结果字典。
        """
        pass

    def evaluate_step2(
        self,
        predicted: dict[str, Any],
        ground_truth: dict[str, Any],
        case_input: dict[str, Any],
    ) -> dict[str, Any]:
        """评估 Step 2（手术报告 → 大体病理）。

        Args:
            predicted: Step 2 模型输出。
            ground_truth: step2_gt.json 内容。
            case_input: step2_input.json（含手术报告，用于幻觉检测）。

        Returns:
            Step 2 评分结果字典。
        """
        pass

    def evaluate_step3(
        self,
        predicted: dict[str, Any],
        ground_truth: dict[str, Any],
        meta: dict[str, Any],
    ) -> dict[str, Any]:
        """评估 Step 3（WSI → 微观病理更新）。

        Args:
            predicted: Step 3 模型输出。
            ground_truth: step3_gt.json 内容。
            meta: 患者 meta.json（含 has_lymphnode_wsi）。

        Returns:
            Step 3 评分结果字典。
        """
        pass

    def evaluate_step4(
        self,
        predicted: dict[str, Any],
        ground_truth: dict[str, Any],
        meta: dict[str, Any],
        steps_1_3_outputs: dict[str, Any],
    ) -> dict[str, Any]:
        """评估 Step 4（汇总 + 辅助治疗决策）。

        Step 4 两个子任务：
        - 子任务A（20%）：完整患者画像汇总
        - 子任务B（80%）：辅助治疗决策

        Args:
            predicted: Step 4 模型输出。
            ground_truth: step4_gt.json 内容。
            meta: 患者 meta.json（含 staging_upgrade）。
            steps_1_3_outputs: Steps 1-3 累积输出（AR 模式为模型输出）。

        Returns:
            Step 4 评分结果字典（含子任务A和子任务B）。
        """
        pass

    def evaluate_p16_subtask(
        self,
        p16_inquiry_output: dict[str, Any],
        p16_gt: str,
    ) -> dict[str, Any]:
        """评估 Step 1 口咽癌 p16 附加子任务（独立评分，不计入总分）。

        GT：模型在第一轮问询时必须声明"需要 p16/HPV 检测结果"。

        Args:
            p16_inquiry_output: 口咽癌第一轮问询的模型输出。
            p16_gt: step1_gt.json 中的 p16_subtask_gt 字段。

        Returns:
            {"score": float, "correctly_requested_p16": bool, "reason": str}
        """
        pass
