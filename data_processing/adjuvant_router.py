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
import json
from typing import Optional

# 已知的手术路径节点（可进行辅助治疗决策的节点）
_SURGICAL_NODES = {
    "OR-2", "OR-3",
    "ORPH-2", "ORPH-3", "ORPH-4",
    "ORPHPV-1", "ORPHPV-2", "ORPHPV-3", "ORPHPV-4",
    "HYPO-2", "HYPO-3", "HYPO-5",
    "GLOT-2", "GLOT-3", "GLOT-4", "GLOT-6",
    "SUPRA-2", "SUPRA-3", "SUPRA-5", "SUPRA-6", "SUPRA-8",
}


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
            - recommendation_category (str): "1类"/"2A类"/"2B类"/"—"
            - adjuvant_decision_trigger (list[str]): 触发辅助治疗的特征列表
            - notes (str): 备注（如"患者拒绝治疗标记"等）
        """
        if nccn_node not in _SURGICAL_NODES:
            raise ValueError(
                f"未知或不适用辅助治疗决策的 NCCN 节点: {nccn_node!r}"
            )
        risk_level, triggers = self._classify_risk_level(
            perinodal_invasion, resection_status, closest_margin_cm,
            pT, pN, lvi_L, pni_Pn, n_positive_nodes,
        )
        return self._route_by_node_and_risk(nccn_node, risk_level, triggers, pN)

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
        # ── 高危特征检查（1类推荐）───────────────────────────────────────────
        high_triggers: list[str] = []
        if perinodal_invasion == "yes":
            high_triggers.append("perinodal_invasion")
        if resection_status in ("R1", "R2"):
            high_triggers.append("R1_margin")
        if closest_margin_cm is not None and closest_margin_cm < 0.1:
            high_triggers.append("margin_close")
        if high_triggers:
            return "high_risk", high_triggers

        # ── 其他风险特征（2A类）────────────────────────────────────────────
        T = self._parse_T_stage(pT)
        N = self._parse_N_stage(pN)
        other_triggers: list[str] = []
        if T >= 3:
            other_triggers.append("pT3_or_T4")
        if N >= 2:
            other_triggers.append("pN2_or_N3")
        # 多淋巴结阳性（独立于 pN 分期）
        if n_positive_nodes > 1:
            other_triggers.append("multiple_positive_nodes")
        if lvi_L == "yes":
            other_triggers.append("LVI_positive")
        if pni_Pn == "yes":
            other_triggers.append("Pn_positive")
        # 单淋巴结阳性（无其他风险特征）
        if N == 1 and n_positive_nodes <= 1 and not other_triggers:
            other_triggers.append("single_positive_lymph_node")
        if other_triggers:
            return "other_risk", other_triggers

        return "no_adverse", []

    @staticmethod
    def _parse_T_stage(pT: str) -> int:
        """将 pT 字符串解析为数值（Tis=0, T1=1, T2=2, T3=3, T4a=41, T4b=42）。"""
        s = pT.strip().lower()
        for prefix in ("pt", "ct", "t"):
            if s.startswith(prefix):
                s = s[len(prefix):]
                break
        if s in ("is", "0"):
            return 0
        if s == "1":
            return 1
        if s == "2":
            return 2
        if s == "3":
            return 3
        if s in ("4a", "4"):
            return 41
        if s == "4b":
            return 42
        raise ValueError(f"无法识别的 T 分期格式: {pT!r}")

    @staticmethod
    def _parse_N_stage(pN: str) -> int:
        """将 pN 字符串解析为数值（N0=0, N1=1, N2/2a/2b/2c=2, N3=3）。"""
        s = pN.strip().lower()
        for prefix in ("pn", "cn", "n"):
            if s.startswith(prefix):
                s = s[len(prefix):]
                break
        if s == "0":
            return 0
        if s == "1":
            return 1
        if s in ("2", "2a", "2b", "2c"):
            return 2
        if s == "3":
            return 3
        if s == "+":
            return 1
        raise ValueError(f"无法识别的 N 分期格式: {pN!r}")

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
        pN_num = self._parse_N_stage(pN)

        # ── 高危特征：同步放化疗（1类，ORPHPV-1/2为2B类）────────────────────
        if risk_level == "high_risk":
            if nccn_node in ("ORPHPV-1", "ORPHPV-2"):
                category = "2B类"
            else:
                category = "1类"
            return {
                "guideline_adjuvant_chemoRT": "yes",
                "guideline_adjuvant_RT": "yes",
                "recommendation_category": category,
                "adjuvant_decision_trigger": triggers,
                "notes": "",
            }

        # 是否仅有单淋巴结阳性（决定 pN1-only 节点的路由）
        is_single_node_only = (
            risk_level == "other_risk"
            and len(triggers) == 1
            and triggers[0] == "single_positive_lymph_node"
        )
        base_cat = "2A类" if risk_level == "other_risk" else "—"

        def result(chemoRT: str, RT: str, category: Optional[str] = None) -> dict:
            return {
                "guideline_adjuvant_chemoRT": chemoRT,
                "guideline_adjuvant_RT": RT,
                "recommendation_category": category if category is not None else base_cat,
                "adjuvant_decision_trigger": triggers,
                "notes": "",
            }

        # ── 各节点规则（来自 context-v5 第7节）──────────────────────────────

        if nccn_node == "OR-2":
            # 无阳性LN，无不良 → end；1个阳性LN → 考虑RT；其他风险 → RT
            if risk_level == "no_adverse":
                return result("no", "no", "—")
            if is_single_node_only:
                return result("no", "consider", "—")
            return result("no", "yes")

        if nccn_node == "OR-3":
            # 无不良 → 考虑RT；高危（已处理）；其他 → RT
            if risk_level == "no_adverse":
                return result("no", "consider", "—")
            return result("no", "yes")

        if nccn_node == "ORPH-2":
            # pN0无不良 → end；pN1无其他 → 考虑RT；其他 → RT
            if risk_level == "no_adverse":
                if pN_num == 0:
                    return result("no", "no", "—")
                return result("no", "consider", "—")
            if is_single_node_only:
                return result("no", "consider", "—")
            return result("no", "yes")

        if nccn_node in ("ORPH-3", "ORPH-4"):
            # 无不良 → RT（ORPH-3/4节点本身要求RT）；其他 → RT
            if risk_level == "no_adverse":
                return result("no", "yes", "—")
            return result("no", "yes")

        if nccn_node in ("ORPHPV-1", "ORPHPV-2"):
            # 无不良 → end；其他 → RT（2B类）
            if risk_level == "no_adverse":
                return result("no", "no", "—")
            if is_single_node_only:
                return result("no", "consider", "2B类")
            return result("no", "yes", "2B类")

        if nccn_node in ("ORPHPV-3", "ORPHPV-4"):
            # 无不良 → end；其他 → RT
            if risk_level == "no_adverse":
                return result("no", "no", "—")
            if is_single_node_only:
                return result("no", "consider", "—")
            return result("no", "yes")

        if nccn_node in ("HYPO-2", "HYPO-3"):
            # pN0无不良 → end；pN1无其他 → 考虑RT；其他 → RT
            if risk_level == "no_adverse":
                if pN_num == 0:
                    return result("no", "no", "—")
                return result("no", "consider", "—")
            if is_single_node_only:
                return result("no", "consider", "—")
            return result("no", "yes")

        if nccn_node == "HYPO-5":
            # T4a升期后切入，无end案例；其他 → RT
            if risk_level == "no_adverse":
                return result("no", "yes", "2A类")
            return result("no", "yes")

        if nccn_node in ("GLOT-2", "GLOT-3", "GLOT-6"):
            # 原位癌/pN0无不良 → end/观察；pN1无其他 → 考虑RT；其他 → RT
            if risk_level == "no_adverse":
                if pN_num == 0:
                    return result("no", "no", "—")
                return result("no", "consider", "—")
            if is_single_node_only:
                return result("no", "consider", "—")
            return result("no", "yes")

        if nccn_node == "GLOT-4":
            # 无不良 → end；其他 → RT
            if risk_level == "no_adverse":
                return result("no", "no", "—")
            if is_single_node_only:
                return result("no", "consider", "—")
            return result("no", "yes")

        if nccn_node in ("SUPRA-2", "SUPRA-3"):
            # N0无不良 → end；单LN阳性 → 考虑RT；其他 → RT
            if risk_level == "no_adverse":
                if pN_num == 0:
                    return result("no", "no", "—")
                return result("no", "consider", "—")
            if is_single_node_only:
                return result("no", "consider", "—")
            return result("no", "yes")

        if nccn_node in ("SUPRA-5", "SUPRA-6"):
            # 无不良 → 考虑RT；其他 → RT
            if risk_level in ("no_adverse",) or is_single_node_only:
                return result("no", "consider", "—")
            return result("no", "yes")

        if nccn_node == "SUPRA-8":
            # T4a节点，无end案例；其他 → RT
            if risk_level == "no_adverse":
                return result("no", "yes", "2A类")
            return result("no", "yes")

        # 不应到达此处（_SURGICAL_NODES 已在 route() 中校验）
        raise ValueError(f"节点路由未覆盖: {nccn_node!r}")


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
    args = parse_args()
    router = AdjuvantRouter()
    result = router.route(
        nccn_node=args.nccn_node,
        pT=args.pT,
        pN=args.pN,
        perinodal_invasion=args.perinodal,
        resection_status=args.resection_status,
        closest_margin_cm=args.closest_margin,
        lvi_L=args.lvi,
        pni_Pn=args.pni,
        n_positive_nodes=args.n_positive_nodes,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
