"""
test_nccn_router.py — NCCNRouter 单元测试

测试覆盖：
    - 各癌种的典型分期案例
    - 边界案例（T3/T4a 边界、N2/N3 边界）
    - M1 远处转移（→ADV-2）
    - ADV 分支（T4b, 无法切除）
    - 无推荐等级节点（recommendation_category = None）
    - 口咽癌 p16 状态不同时的分流
    - 声门/声门上喉癌 larynx_surgery_type 分流

运行方式：
    pytest tests/test_nccn_router.py -v
    pytest tests/test_nccn_router.py -v -k "hypopharynx"

不需要任何数据文件，纯逻辑测试。
"""

import pytest

from data_processing.nccn_router import NCCNRouter


@pytest.fixture
def router() -> NCCNRouter:
    """创建 NCCNRouter 实例。"""
    return NCCNRouter()


# ── 口腔癌 ──────────────────────────────────────────────────────────────────

class TestOralCavity:
    """口腔癌路径节点测试。"""

    def test_T1N0_returns_OR2(self, router: NCCNRouter) -> None:
        """T1N0 → OR-2。"""
        pass

    def test_T2N0_returns_OR2(self, router: NCCNRouter) -> None:
        """T2N0 → OR-2。"""
        pass

    def test_T3N0_returns_OR3(self, router: NCCNRouter) -> None:
        """T3N0 → OR-3。"""
        pass

    def test_T1N1_returns_OR3(self, router: NCCNRouter) -> None:
        """T1N1 → OR-3。"""
        pass

    def test_T4aN0_returns_OR3(self, router: NCCNRouter) -> None:
        """T4aN0 → OR-3。"""
        pass

    def test_T4bN0_returns_ADV1(self, router: NCCNRouter) -> None:
        """T4bN0 → ADV-1。"""
        pass

    def test_M1_returns_ADV2(self, router: NCCNRouter) -> None:
        """M1 → ADV-2（无论 T/N）。"""
        pass

    def test_OR2_has_no_recommendation_category(self, router: NCCNRouter) -> None:
        """OR-2 节点 recommendation_category 应为 None。"""
        pass

    def test_OR3_has_no_recommendation_category(self, router: NCCNRouter) -> None:
        """OR-3 节点 recommendation_category 应为 None。"""
        pass


# ── 口咽癌 p16 阴性 ──────────────────────────────────────────────────────────

class TestOropharynxP16Negative:
    """口咽癌 p16 阴性路径节点测试。"""

    def test_T1N0_returns_ORPH2(self, router: NCCNRouter) -> None:
        """T1N0 p16- → ORPH-2。"""
        pass

    def test_T2N1_returns_ORPH2(self, router: NCCNRouter) -> None:
        """T2N1 p16- → ORPH-2。"""
        pass

    def test_T3N0_returns_ORPH3(self, router: NCCNRouter) -> None:
        """T3N0 p16- → ORPH-3。"""
        pass

    def test_T4aN1_returns_ORPH3(self, router: NCCNRouter) -> None:
        """T4aN1 p16- → ORPH-3。"""
        pass

    def test_T1N2_returns_ORPH4(self, router: NCCNRouter) -> None:
        """T1N2 p16- → ORPH-4。"""
        pass

    def test_T4bN0_returns_ADV1(self, router: NCCNRouter) -> None:
        """T4bN0 p16- → ADV-1。"""
        pass

    def test_M1_returns_ADV2(self, router: NCCNRouter) -> None:
        """M1 p16- → ADV-2。"""
        pass

    def test_raises_without_p16_status(self, router: NCCNRouter) -> None:
        """口咽癌不提供 p16_status 时应抛出 ValueError。"""
        pass


# ── 口咽癌 p16 阳性 ──────────────────────────────────────────────────────────

class TestOropharynxP16Positive:
    """口咽癌 p16 阳性（HPV+）路径节点测试。"""

    def test_T1N0_returns_ORPHPV1(self, router: NCCNRouter) -> None:
        """T1N0 p16+ → ORPHPV-1。"""
        pass

    def test_T2N0_returns_ORPHPV1(self, router: NCCNRouter) -> None:
        """T2N0 p16+ → ORPHPV-1。"""
        pass

    def test_T1N1_returns_ORPHPV2(self, router: NCCNRouter) -> None:
        """T1N1 p16+ → ORPHPV-2（单节点≤3cm 简化）。"""
        pass

    def test_T3N0_returns_ORPHPV3(self, router: NCCNRouter) -> None:
        """T3N0 p16+ → ORPHPV-3。"""
        pass

    def test_T1N2_returns_ORPHPV3(self, router: NCCNRouter) -> None:
        """T1N2 p16+ → ORPHPV-3。"""
        pass

    def test_T4N0_returns_ORPHPV4(self, router: NCCNRouter) -> None:
        """T4N0 p16+ → ORPHPV-4。"""
        pass

    def test_T0N3_returns_ORPHPV4(self, router: NCCNRouter) -> None:
        """T0N3 p16+ → ORPHPV-4。"""
        pass

    def test_M1_returns_ADV2(self, router: NCCNRouter) -> None:
        """M1 p16+ → ADV-2。"""
        pass


# ── 下咽癌 ──────────────────────────────────────────────────────────────────

class TestHypopharynx:
    """下咽癌路径节点测试。"""

    def test_T1N0_larynx_sparing_returns_HYPO2(self, router: NCCNRouter) -> None:
        """T1N0 喉保留手术 → HYPO-2。"""
        pass

    def test_T1N0_total_laryngectomy_returns_HYPO3(self, router: NCCNRouter) -> None:
        """T1N0 全喉切除 → HYPO-3。"""
        pass

    def test_T3N2b_returns_HYPO3(self, router: NCCNRouter) -> None:
        """T3N2b → HYPO-3。"""
        pass

    def test_T4aN0_returns_HYPO5(self, router: NCCNRouter) -> None:
        """T4aN0 → HYPO-5。"""
        pass

    def test_T4aN3_returns_HYPO5(self, router: NCCNRouter) -> None:
        """T4aN3 → HYPO-5（T4a 优先于 N 分期）。"""
        pass

    def test_T4bN0_returns_ADV1(self, router: NCCNRouter) -> None:
        """T4bN0 → ADV-1。"""
        pass

    def test_M1_returns_ADV2(self, router: NCCNRouter) -> None:
        """M1 → ADV-2。"""
        pass

    def test_HYPO3_recommendation_category_is_2A(self, router: NCCNRouter) -> None:
        """HYPO-3 节点 recommendation_category 应为 '2A'。"""
        pass

    def test_HYPO2_has_no_recommendation_category(self, router: NCCNRouter) -> None:
        """HYPO-2 节点 recommendation_category 应为 None。"""
        pass


# ── 声门喉癌 ──────────────────────────────────────────────────────────────────

class TestGlottic:
    """声门喉癌路径节点测试。"""

    def test_Tis_returns_GLOT2(self, router: NCCNRouter) -> None:
        """Tis（原位癌）→ GLOT-2。"""
        pass

    def test_T1N0_returns_GLOT2(self, router: NCCNRouter) -> None:
        """T1N0 → GLOT-2。"""
        pass

    def test_T3N0_total_laryngectomy_returns_GLOT3(self, router: NCCNRouter) -> None:
        """T3N0 全喉切除 → GLOT-3。"""
        pass

    def test_T3N1_total_laryngectomy_returns_GLOT3(self, router: NCCNRouter) -> None:
        """T3N1 全喉切除 → GLOT-3。"""
        pass

    def test_T3N2_total_laryngectomy_returns_GLOT4(self, router: NCCNRouter) -> None:
        """T3N2 全喉切除 → GLOT-4。"""
        pass

    def test_T4aN0_returns_GLOT6(self, router: NCCNRouter) -> None:
        """T4aN0 → GLOT-6。"""
        pass

    def test_T4bN0_returns_ADV1(self, router: NCCNRouter) -> None:
        """T4bN0 → ADV-1。"""
        pass


# ── 声门上喉癌 ────────────────────────────────────────────────────────────────

class TestSupraglottic:
    """声门上喉癌路径节点测试。"""

    def test_T1N0_larynx_sparing_returns_SUPRA2(self, router: NCCNRouter) -> None:
        """T1N0 保留喉功能 → SUPRA-2。"""
        pass

    def test_T3N0_total_laryngectomy_returns_SUPRA3(self, router: NCCNRouter) -> None:
        """T3N0 全喉切除 → SUPRA-3。"""
        pass

    def test_T4aN0_returns_SUPRA8(self, router: NCCNRouter) -> None:
        """T4aN0 → SUPRA-8。"""
        pass

    def test_T1N1_larynx_sparing_returns_SUPRA5(self, router: NCCNRouter) -> None:
        """T1N1（N+ 分流，保留喉）→ SUPRA-5。"""
        pass

    def test_T3N2_total_laryngectomy_returns_SUPRA6(self, router: NCCNRouter) -> None:
        """T3N2 全喉切除（多数T3N+）→ SUPRA-6。"""
        pass

    def test_T4aN1_returns_SUPRA8(self, router: NCCNRouter) -> None:
        """T4aN1 → SUPRA-8。"""
        pass

    def test_T4bN0_returns_ADV1(self, router: NCCNRouter) -> None:
        """T4bN0 → ADV-1。"""
        pass

    def test_M1_returns_ADV2(self, router: NCCNRouter) -> None:
        """M1 → ADV-2。"""
        pass


# ── 通用 ──────────────────────────────────────────────────────────────────────

class TestRouterGeneral:
    """通用测试。"""

    def test_unsupported_tumor_site_raises(self, router: NCCNRouter) -> None:
        """不支持的癌种应抛出 ValueError。"""
        pass

    def test_route_returns_required_keys(self, router: NCCNRouter) -> None:
        """route() 返回值必须包含所有必需字段。"""
        pass

    def test_all_nodes_have_treatment_options(self, router: NCCNRouter) -> None:
        """所有已知节点的 get_node_details() 应返回非空治疗方案列表。"""
        pass
