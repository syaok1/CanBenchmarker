"""
structured_scorer.py — 结构化字段自动评分器

功能：
    按 hnc-benchmark-context-v5.md 第8节的评分规则，对每个字段类型
    自动计算 0/0.5/1.0 三档分数。

字段评分规则（来自 context-v5 第8节）：
    分期（cT/pT/cN/pN）：精确=1.0，相邻分期=0.5，跨越两级+=0
    NCCN节点：精确=1.0，同部位相邻节点=0.5，不同部位=0
    推荐等级：精确=1.0，1类↔2A（方向对）=0.5，1类↔3类=0
    无推荐等级节点（OR-2等）：不评分此字段（返回 None）
    二元yes/no（🔴字段）：精确=1.0，Cannot Determine+合理理由=1.0，反向=0
    R0/R1/R2：精确=1.0，R0↔R1=0.3，R0↔R2=0
    数值（DOI/margin）：误差≤0.05cm/1mm=1.0，0.05~0.1cm/1~3mm=0.5，超出=0
    辅助治疗yes/no：精确=1.0，反向=0（触发CSS惩罚）

步骤权重：Step1=25%, Step2=20%, Step3=30%, Step4=25%
每步内部：60%×结构化字段 + 40%×LLM-Judge

输入（作为可导入模块）：
    from evaluation.structured_scorer import StructuredScorer
    scorer = StructuredScorer()
    result = scorer.score_field(
        field_name="nccn_pathway_node",
        predicted="HYPO-3",
        ground_truth="HYPO-5",
    )
    # 返回：{"score": 0.5, "reason": "same-site adjacent node"}
"""

from typing import Any, Optional


STEP_WEIGHTS = {
    "step1": 0.25,
    "step2": 0.20,
    "step3": 0.30,
    "step4": 0.25,
}

STRUCTURED_WEIGHT = 0.60
LLM_JUDGE_WEIGHT = 0.40

# NCCN 节点顺序（同部位，用于相邻判断）
NODE_ORDER: dict[str, list[str]] = {
    "oral_cavity": ["OR-2", "OR-3"],
    "oropharynx_p16neg": ["ORPH-2", "ORPH-3", "ORPH-4"],
    "oropharynx_p16pos": ["ORPHPV-1", "ORPHPV-2", "ORPHPV-3", "ORPHPV-4"],
    "hypopharynx": ["HYPO-2", "HYPO-3", "HYPO-5"],
    "glottic": ["GLOT-2", "GLOT-3", "GLOT-4", "GLOT-6"],
    "supraglottic": ["SUPRA-2", "SUPRA-3", "SUPRA-5", "SUPRA-6", "SUPRA-8"],
    "advanced": ["ADV-1", "ADV-2"],
}

# 无固定推荐等级的节点（不评分此字段）
NO_CATEGORY_NODES = {
    "OR-2", "OR-3", "ORPH-2", "ORPH-3", "ORPH-4",
    "ORPHPV-1", "ORPHPV-2", "ORPHPV-3", "ORPHPV-4",
    "HYPO-2", "HYPO-5",
    "GLOT-2", "GLOT-3", "GLOT-4", "GLOT-6",
    "SUPRA-2", "SUPRA-3", "SUPRA-5", "SUPRA-6", "SUPRA-8",
    "ADV-1", "ADV-2",
}


class StructuredScorer:
    """结构化字段自动评分器。

    按 context-v5 第8节规则对各字段类型评分。
    """

    def score_field(
        self,
        field_name: str,
        predicted: Any,
        ground_truth: Any,
        field_type: Optional[str] = None,
    ) -> dict[str, Any]:
        """对单个字段评分。

        Args:
            field_name: 字段名，如 "nccn_pathway_node", "pT_stage"。
            predicted: 模型预测值。
            ground_truth: GT 值。
            field_type: 字段类型（可选，自动推断时传 None）：
                "staging_T", "staging_N", "nccn_node", "recommendation_category",
                "binary_yn", "resection_status", "numeric_mm", "numeric_cm",
                "adjuvant_yn"。

        Returns:
            {"score": float (0/0.5/1.0), "reason": str, "skip": bool}
            skip=True 表示该字段不评分（如无推荐等级节点的 category 字段）。
        """
        pass

    def score_staging(
        self,
        predicted: str,
        ground_truth: str,
        stage_type: str,
    ) -> dict[str, Any]:
        """对分期字段评分（cT/pT/cN/pN）。

        精确=1.0，相邻（差1级）=0.5，跨越两级+=0。

        Args:
            predicted: 预测分期，如 "pT4a"。
            ground_truth: GT 分期，如 "pT4b"。
            stage_type: "T" 或 "N"。

        Returns:
            {"score": float, "reason": str}
        """
        pass

    def score_nccn_node(
        self,
        predicted: str,
        ground_truth: str,
    ) -> dict[str, Any]:
        """对 NCCN 路径节点评分。

        精确=1.0，同部位相邻=0.5，不同部位=0。

        Args:
            predicted: 预测节点，如 "HYPO-3"。
            ground_truth: GT 节点，如 "HYPO-5"。

        Returns:
            {"score": float, "reason": str}
        """
        pass

    def score_recommendation_category(
        self,
        predicted: Optional[str],
        ground_truth: Optional[str],
        nccn_node: str,
    ) -> dict[str, Any]:
        """对推荐等级字段评分。

        无推荐等级节点（OR-2 等）→ skip=True。
        精确=1.0，1类↔2A（方向对）=0.5，1类↔3类=0。

        Args:
            predicted: 预测推荐等级，如 "2A"。
            ground_truth: GT 推荐等级，可为 None（无固定等级）。
            nccn_node: 对应 NCCN 节点（用于判断是否需要评分）。

        Returns:
            {"score": float, "reason": str, "skip": bool}
        """
        pass

    def score_resection_status(
        self,
        predicted: str,
        ground_truth: str,
    ) -> dict[str, Any]:
        """对切缘状态评分（R0/R1/R2）。

        精确=1.0，R0↔R1=0.3，R0↔R2=0，R1↔R2=0.3。

        Args:
            predicted: 预测切缘状态。
            ground_truth: GT 切缘状态。

        Returns:
            {"score": float, "reason": str}
        """
        pass

    def score_numeric(
        self,
        predicted: Optional[float],
        ground_truth: Optional[float],
        unit: str,
    ) -> dict[str, Any]:
        """对数值字段评分（DOI/margin）。

        mm 单位：误差≤1mm=1.0，1-3mm=0.5，>3mm=0。
        cm 单位：误差≤0.05cm=1.0，0.05-0.1cm=0.5，>0.1cm=0。

        Args:
            predicted: 预测数值（None 表示无法测量）。
            ground_truth: GT 数值（None 表示无记录）。
            unit: "mm" 或 "cm"。

        Returns:
            {"score": float, "reason": str}
        """
        pass

    def score_step(
        self,
        step_predictions: dict[str, Any],
        step_ground_truths: dict[str, Any],
        step_name: str,
    ) -> dict[str, Any]:
        """对单步骤的所有结构化字段综合评分。

        Args:
            step_predictions: 该步骤的模型输出字典。
            step_ground_truths: 该步骤的 GT 字典。
            step_name: "step1"/"step2"/"step3"/"step4"。

        Returns:
            {
              "structured_score": float,  # 结构化字段加权平均
              "field_scores": {...},       # 各字段得分明细
              "skipped_fields": [...],     # 不评分的字段
            }
        """
        pass
