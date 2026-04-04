"""
adjuvant_router.py — 辅助治疗决策规则引擎

功能：
    根据 NCCN 路径节点和术后病理特征，按 NCCN 2026.V1 决策树
    输出辅助治疗指南建议。纯规则实现，完全不依赖外部数据或 API。

    规则严格来自 hnc-benchmark-context-v5.md 第7节，禁止自行修改。

不良病理特征分级（context-v5 第7节）：
    🔴 高危（1类推荐）：
        - perinodal_invasion = "yes"（淋巴结外侵犯）
        - resection_status = "R1" 或 closest_margin_cm < 0.1
    🟡 其他风险（2A类）：
        - pT3/T4、pN2/N3、多淋巴结阳性、LVI+、Pn+、单淋巴结阳性无其他特征
    🟢 无不良特征：观察或考虑 RT

    注：数据集不存在帕博利珠单抗治疗，不得在输出中包含帕博利珠单抗。

输入（作为可导入模块使用）：
    from data_processing.adjuvant_router import AdjuvantRouter
    router = AdjuvantRouter()
    result = router.route(
        nccn_node="HYPO-3",
        pT="pT4a", pN="pN2b",
        perinodal_invasion="yes",
        resection_status="R0",
        closest_margin_cm=0.08,
        lvi_L="yes",
        pni_Pn="no",
    )
    # 返回：
    # {
    #   "guideline_adjuvant_chemoRT": "yes",
    #   "guideline_adjuvant_RT": "yes",
    #   "recommendation_category": "1类",
    #   "adjuvant_decision_trigger": ["perinodal_invasion", "margin<0.1cm"]
    # }

也可作为脚本独立运行：
    python data_processing/adjuvant_router.py --help
"""

import argparse
from typing import Optional


class AdjuvantRouter:
    """辅助治疗决策规则引擎。

    按 NCCN 2026.V1 第7节各癌种术后辅助治疗决策流实现。
    """

    def route(
        self,
        nccn_node: str,
        pT: str,
        pN: str,
        perinodal_invasion: str,
        resection_status: str,
        closest_margin_cm: Optional[float],
        lvi_L: str,
        pni_Pn: str,
        n_positive_nodes: int = 0,
    ) -> dict:
        """根据病理特征输出辅助治疗指南建议。

        Args:
            nccn_node: Step 1 确定的 NCCN 路径节点，如 "HYPO-3"。
            pT: 术后 T 分期，如 "pT4a"。
            pN: 术后 N 分期，如 "pN2b"。
            perinodal_invasion: 淋巴结外侵犯，"yes"/"no"/"Cannot Determine"。
            resection_status: 切缘状态，"R0"/"R1"/"R2"。
            closest_margin_cm: 最近切缘距离（cm），可为 None（无法测量）。
            lvi_L: 淋巴血管侵犯，"yes"/"no"/"Cannot Determine"。
            pni_Pn: 神经侵犯，"yes"/"no"/"Cannot Determine"。
            n_positive_nodes: 阳性淋巴结数量（默认 0）。

        Returns:
            包含以下字段的字典：
            - guideline_adjuvant_chemoRT (str): "yes"/"no"/"consider"
            - guideline_adjuvant_RT (str): "yes"/"no"/"consider"
            - recommendation_category (str): "1类"/"2A类"/"—"
            - adjuvant_decision_trigger (list[str]): 触发辅助治疗的特征列表
            - notes (str): 备注（如"患者拒绝治疗标记"等）
        """
        pass

    def _classify_risk_level(
        self,
        perinodal_invasion: str,
        resection_status: str,
        closest_margin_cm: Optional[float],
        pT: str,
        pN: str,
        lvi_L: str,
        pni_Pn: str,
        n_positive_nodes: int,
    ) -> tuple[str, list[str]]:
        """将病理特征分类为高危/其他风险/无不良特征。

        Args:
            perinodal_invasion: 淋巴结外侵犯状态。
            resection_status: 切缘状态（R0/R1/R2）。
            closest_margin_cm: 最近切缘距离（cm），None 表示无法测量。
            pT: 术后 T 分期。
            pN: 术后 N 分期。
            lvi_L: 淋巴血管侵犯。
            pni_Pn: 神经侵犯。
            n_positive_nodes: 阳性淋巴结数量。

        Returns:
            (risk_level, triggers)：
            risk_level 为 "high_risk"/"other_risk"/"no_adverse"。
            triggers 为触发各级别的特征名列表。
        """
        pass

    def _route_by_node_and_risk(
        self,
        nccn_node: str,
        risk_level: str,
        triggers: list[str],
        pN: str,
    ) -> dict:
        """按节点和风险级别输出具体建议。

        规则来自 context-v5 第7节各癌种决策树。

        Args:
            nccn_node: NCCN 路径节点。
            risk_level: "high_risk"/"other_risk"/"no_adverse"。
            triggers: 触发特征列表。
            pN: 术后 N 分期（部分节点需要区分 pN0 vs pN1）。

        Returns:
            辅助治疗建议字典。
        """
        pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数（调试用）。"""
    parser = argparse.ArgumentParser(
        description="辅助治疗决策规则引擎（NCCN 2026.V1 第7节）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python data_processing/adjuvant_router.py \\
      --nccn-node HYPO-3 \\
      --pT pT4a --pN pN2b \\
      --perinodal yes \\
      --resection-status R0 \\
      --closest-margin 0.08 \\
      --lvi yes --pni no
        """,
    )
    parser.add_argument("--nccn-node", required=True, help="NCCN 路径节点，如 HYPO-3")
    parser.add_argument("--pT", required=True, help="术后 T 分期，如 pT4a")
    parser.add_argument("--pN", required=True, help="术后 N 分期，如 pN2b")
    parser.add_argument(
        "--perinodal",
        choices=["yes", "no", "Cannot Determine"],
        required=True,
        help="淋巴结外侵犯",
    )
    parser.add_argument(
        "--resection-status",
        choices=["R0", "R1", "R2"],
        required=True,
        help="切缘状态",
    )
    parser.add_argument(
        "--closest-margin",
        type=float,
        help="最近切缘距离（cm），不提供则视为无法测量",
    )
    parser.add_argument(
        "--lvi",
        choices=["yes", "no", "Cannot Determine"],
        required=True,
        help="淋巴血管侵犯",
    )
    parser.add_argument(
        "--pni",
        choices=["yes", "no", "Cannot Determine"],
        required=True,
        help="神经侵犯",
    )
    parser.add_argument(
        "--n-positive-nodes",
        type=int,
        default=0,
        help="阳性淋巴结数量（默认 0）",
    )
    return parser.parse_args()


def main() -> None:
    """命令行调试入口。"""
    parse_args()  # ensures --help works; business logic not yet implemented
    pass


if __name__ == "__main__":
    main()
