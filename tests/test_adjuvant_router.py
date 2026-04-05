"""
test_adjuvant_router.py — AdjuvantRouter 单元测试

测试覆盖：
    - 高危特征（perinodal invasion, R1, margin<0.1cm）→ 1类同步放化疗
    - 其他风险特征（pT3/T4, pN2/N3, LVI+, Pn+）→ 2A类放疗
    - 无不良特征 → 观察或考虑 RT
    - 各癌种节点（OR-2, HYPO-3, GLOT-2 等）
    - 触发列表（adjuvant_decision_trigger）正确性
    - 不包含帕博利珠单抗

运行方式：
    pytest tests/test_adjuvant_router.py -v
    pytest tests/test_adjuvant_router.py -v -k "high_risk"

不需要任何数据文件，纯逻辑测试。
"""

import pytest

from data_processing.adjuvant_router import AdjuvantRouter


@pytest.fixture
def router() -> AdjuvantRouter:
    """创建 AdjuvantRouter 实例。"""
    return AdjuvantRouter()


# ── 高危特征测试 ──────────────────────────────────────────────────────────────

class TestHighRiskFeatures:
    """高危特征（1类推荐）测试。"""

    def test_perinodal_yes_triggers_chemoRT(self, router: AdjuvantRouter) -> None:
        """perinodal_invasion=yes → 同步放化疗（1类）。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN1",
            perinodal_invasion="yes", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "yes"

    def test_R1_resection_triggers_chemoRT(self, router: AdjuvantRouter) -> None:
        """R1 切缘 → 同步放化疗（1类）。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN0",
            perinodal_invasion="no", resection_status="R1",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "yes"

    def test_margin_less_than_01cm_triggers_chemoRT(self, router: AdjuvantRouter) -> None:
        """closest_margin_cm=0.08 → 同步放化疗（1类）。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.08, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "yes"

    def test_perinodal_and_R1_both_in_triggers(self, router: AdjuvantRouter) -> None:
        """perinodal + R1 同时存在时，两者均应出现在 trigger 列表中。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN1",
            perinodal_invasion="yes", resection_status="R1",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
        )
        triggers = result["adjuvant_decision_trigger"]
        assert "perinodal_invasion" in triggers
        assert "R1_margin" in triggers

    def test_high_risk_recommendation_category_is_1lei(self, router: AdjuvantRouter) -> None:
        """高危特征 → recommendation_category = '1类'。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN1",
            perinodal_invasion="yes", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
        )
        assert result["recommendation_category"] == "1类"

    def test_high_risk_chemoRT_is_yes(self, router: AdjuvantRouter) -> None:
        """高危特征 → guideline_adjuvant_chemoRT = 'yes'。"""
        result = router.route(
            nccn_node="OR-3", pT="pT3", pN="pN1",
            perinodal_invasion="yes", resection_status="R0",
            closest_margin_cm=0.5, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "yes"

    def test_high_risk_RT_is_yes(self, router: AdjuvantRouter) -> None:
        """高危特征 → guideline_adjuvant_RT = 'yes'。"""
        result = router.route(
            nccn_node="GLOT-3", pT="pT3", pN="pN1",
            perinodal_invasion="yes", resection_status="R0",
            closest_margin_cm=0.5, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_RT"] == "yes"


# ── 其他风险特征测试 ──────────────────────────────────────────────────────────

class TestOtherRiskFeatures:
    """其他风险特征（2A类推荐）测试。"""

    def test_pT3_no_other_risk_recommends_RT(self, router: AdjuvantRouter) -> None:
        """pT3 无其他高危特征 → 放疗（2A类）。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT3", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_RT"] == "yes"
        assert result["guideline_adjuvant_chemoRT"] != "yes"

    def test_pN2_recommends_RT(self, router: AdjuvantRouter) -> None:
        """pN2 → 放疗或考虑放化疗。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN2b",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_RT"] == "yes"

    def test_LVI_positive_recommends_RT(self, router: AdjuvantRouter) -> None:
        """LVI+ → 放疗或考虑放化疗。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="yes", pni_Pn="no",
        )
        assert result["guideline_adjuvant_RT"] == "yes"

    def test_Pn_positive_recommends_RT(self, router: AdjuvantRouter) -> None:
        """Pn+ → 放疗或考虑放化疗。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="yes",
        )
        assert result["guideline_adjuvant_RT"] == "yes"

    def test_single_positive_lymph_node_no_other_risk(self, router: AdjuvantRouter) -> None:
        """单个阳性淋巴结无其他特征 → 考虑 RT（不是强制 chemoRT）。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN1",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
            n_positive_nodes=1,
        )
        assert result["guideline_adjuvant_chemoRT"] != "yes"
        assert result["guideline_adjuvant_RT"] in ("yes", "consider")


# ── 无不良特征测试 ────────────────────────────────────────────────────────────

class TestNoAdverseFeatures:
    """无不良特征测试。"""

    def test_pN0_no_adverse_observation(self, router: AdjuvantRouter) -> None:
        """pN0 无不良特征 → 观察（部分节点）。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "no"
        assert result["guideline_adjuvant_RT"] == "no"

    def test_chemoRT_is_no_when_no_high_risk(self, router: AdjuvantRouter) -> None:
        """无高危特征 → guideline_adjuvant_chemoRT = 'no'。"""
        result = router.route(
            nccn_node="OR-2", pT="pT1", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.5, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "no"

    def test_trigger_list_empty_when_no_adverse(self, router: AdjuvantRouter) -> None:
        """无不良特征时 adjuvant_decision_trigger 应为空列表。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT1", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.5, lvi_L="no", pni_Pn="no",
        )
        assert result["adjuvant_decision_trigger"] == []


# ── 各癌种节点测试 ────────────────────────────────────────────────────────────

class TestCancerTypeNodes:
    """各癌种节点辅助治疗决策测试。"""

    def test_OR2_node_pN0_no_adverse_end(self, router: AdjuvantRouter) -> None:
        """OR-2 pN0 无不良特征 → end（观察）。"""
        result = router.route(
            nccn_node="OR-2", pT="pT1", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.5, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "no"
        assert result["guideline_adjuvant_RT"] == "no"

    def test_OR3_no_adverse_consider_RT(self, router: AdjuvantRouter) -> None:
        """OR-3 无不良特征 → 考虑 RT。"""
        result = router.route(
            nccn_node="OR-3", pT="pT2", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.5, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_RT"] == "consider"
        assert result["guideline_adjuvant_chemoRT"] == "no"

    def test_HYPO3_pN0_no_adverse_end(self, router: AdjuvantRouter) -> None:
        """HYPO-3 pN0 无不良特征 → end。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "no"
        assert result["guideline_adjuvant_RT"] == "no"

    def test_HYPO5_perinodal_chemoRT(self, router: AdjuvantRouter) -> None:
        """HYPO-5（升期后切入）+ perinodal → 1类放化疗。"""
        result = router.route(
            nccn_node="HYPO-5", pT="pT4a", pN="pN2b",
            perinodal_invasion="yes", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "yes"
        assert result["recommendation_category"] == "1类"

    def test_GLOT2_carcinoma_in_situ_end(self, router: AdjuvantRouter) -> None:
        """GLOT-2 原位癌（pTis, pN0）→ end（观察）。"""
        result = router.route(
            nccn_node="GLOT-2", pT="pTis", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.5, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "no"
        assert result["guideline_adjuvant_RT"] == "no"

    def test_SUPRA5_no_adverse_consider_RT(self, router: AdjuvantRouter) -> None:
        """SUPRA-5 无不良特征 → 考虑 RT。"""
        result = router.route(
            nccn_node="SUPRA-5", pT="pT2", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.5, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_RT"] == "consider"
        assert result["guideline_adjuvant_chemoRT"] == "no"

    def test_ORPHPV1_p16pos_no_adverse_end(self, router: AdjuvantRouter) -> None:
        """ORPHPV-1（p16+）无不良特征 → end（观察）。"""
        result = router.route(
            nccn_node="ORPHPV-1", pT="pT1", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.5, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "no"
        assert result["guideline_adjuvant_RT"] == "no"


# ── 边界案例测试 ──────────────────────────────────────────────────────────────

class TestEdgeCases:
    """边界案例测试。"""

    def test_margin_exactly_01cm_not_high_risk(self, router: AdjuvantRouter) -> None:
        """closest_margin_cm=0.10 不触发高危（边界值，<0.1cm 才触发）。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.10, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] != "yes"

    def test_margin_0099cm_triggers_high_risk(self, router: AdjuvantRouter) -> None:
        """closest_margin_cm=0.099 → 触发高危。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN0",
            perinodal_invasion="no", resection_status="R0",
            closest_margin_cm=0.099, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] == "yes"
        assert "margin_close" in result["adjuvant_decision_trigger"]

    def test_cannot_determine_perinodal_not_flagged(self, router: AdjuvantRouter) -> None:
        """perinodal='Cannot Determine' 不应触发高危 flag。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT2", pN="pN0",
            perinodal_invasion="Cannot Determine", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
        )
        assert result["guideline_adjuvant_chemoRT"] != "yes"
        assert "perinodal_invasion" not in result["adjuvant_decision_trigger"]

    def test_output_contains_no_pembrolizumab(self, router: AdjuvantRouter) -> None:
        """所有输出中不得包含帕博利珠单抗（pembrolizumab）。"""
        result = router.route(
            nccn_node="HYPO-3", pT="pT3", pN="pN2b",
            perinodal_invasion="yes", resection_status="R0",
            closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
        )
        output_str = str(result).lower()
        assert "pembrolizumab" not in output_str
        assert "帕博利珠单抗" not in str(result)

    def test_unknown_nccn_node_raises(self, router: AdjuvantRouter) -> None:
        """未知 NCCN 节点应抛出 KeyError 或 ValueError。"""
        with pytest.raises((KeyError, ValueError)):
            router.route(
                nccn_node="UNKNOWN-99", pT="pT2", pN="pN0",
                perinodal_invasion="no", resection_status="R0",
                closest_margin_cm=0.3, lvi_L="no", pni_Pn="no",
            )
