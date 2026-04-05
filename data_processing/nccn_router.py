"""
nccn_router.py — NCCN 路径节点规则引擎

功能：
    根据癌症部位、临床分期（cT/cN/M）和 p16 状态，按 NCCN 2026.V1 规则
    自动确定 NCCN 路径节点。纯规则实现，完全不依赖外部数据或 API。

    规则严格来自 hnc-benchmark-context-v5.md 第6节，禁止自行修改规则表。

支持癌种：
    - Oral Cavity（口腔癌）
    - Oropharynx p16-（口咽癌 HPV 阴性）
    - Oropharynx p16+（口咽癌 HPV 阳性）
    - Hypopharynx（下咽癌）
    - Glottic（声门喉癌）
    - Supraglottic（声门上喉癌）

无推荐等级的节点（OR-2, OR-3, GLOT-2~4, SUPRA-2~8, ORPHPV-1 等）
    recommendation_category 返回 None，不得自行填充。

输入（作为可导入模块使用）：
    from data_processing.nccn_router import NCCNRouter
    router = NCCNRouter()
    result = router.route(
        tumor_site="Hypopharynx",
        cT="cT3", cN="cN2b", M="M0",
        p16_status=None,
        larynx_surgery_type=None,  # "larynx_sparing" | "total_laryngectomy"
    )

也可作为脚本独立运行（用于调试和 --help 查看说明）：
    python data_processing/nccn_router.py --help
    python data_processing/nccn_router.py \\
        --tumor-site Hypopharynx \\
        --cT cT3 --cN cN2b --M M0

输出（route() 返回值）：
    {
        "nccn_pathway_node": "HYPO-3",
        "recommendation_category": "2A",  # None 表示该节点无固定等级
        "recommended_treatment_options": [...],
        "surgery_detail": "...",
    }
"""

import argparse
import json
from typing import Optional


# ── 常量：各节点的推荐等级（None 表示 NCCN 未给出固定等级）────────────────
NODE_RECOMMENDATION_CATEGORY: dict[str, Optional[str]] = {
    "OR-2": None, "OR-3": None,
    "ORPH-2": None, "ORPH-3": None, "ORPH-4": None,
    "ORPHPV-1": None, "ORPHPV-2": None, "ORPHPV-3": None, "ORPHPV-4": None,
    "HYPO-2": None, "HYPO-3": "2A", "HYPO-5": None,
    "GLOT-2": None, "GLOT-3": None, "GLOT-4": None, "GLOT-6": None,
    "SUPRA-2": None, "SUPRA-3": None, "SUPRA-5": None,
    "SUPRA-6": None, "SUPRA-8": None,
    "ADV-1": None, "ADV-2": None,
}

# ── 各节点推荐治疗方案与手术细节（来自 context-v5 第6节）──────────────────
_NODE_DETAILS: dict[str, dict] = {
    "OR-2": {
        "recommended_treatment_options": [
            "手术（首选）",
            "根治性放疗 RT",
        ],
        "surgery_detail": "原发灶切除±颈清 或 原发灶切除+SLN活检",
    },
    "OR-3": {
        "recommended_treatment_options": [
            "手术（首选）",
            "转ADV（拒绝手术时）",
        ],
        "surgery_detail": "原发灶切除+/-同侧或双侧颈清",
    },
    "ORPH-2": {
        "recommended_treatment_options": [
            "手术",
            "根治性放疗 RT",
            "同步全身治疗/放疗（T1-2,N1，2B类）",
            "临床试验",
        ],
        "surgery_detail": "原发灶切除+同侧或双侧颈清",
    },
    "ORPH-3": {
        "recommended_treatment_options": [
            "同步全身治疗/放疗",
            "手术",
            "诱导化疗（3类）随后放疗或全身治疗/放疗",
            "临床试验",
        ],
        "surgery_detail": "原发灶切除+同侧或双侧颈清",
    },
    "ORPH-4": {
        "recommended_treatment_options": [
            "同步全身治疗/放疗",
            "手术",
            "诱导化疗（3类）随后放疗或全身治疗/放疗",
            "临床试验",
        ],
        "surgery_detail": "原发灶切除+同侧或双侧颈清",
    },
    "ORPHPV-1": {
        "recommended_treatment_options": [
            "手术",
            "根治性放疗 RT",
            "临床试验",
        ],
        "surgery_detail": "原发灶切除+同侧或双侧选择性颈清",
    },
    "ORPHPV-2": {
        "recommended_treatment_options": [
            "手术",
            "根治性放疗 RT",
            "同步放化疗（2B类）",
            "临床试验",
        ],
        "surgery_detail": "原发灶切除+同侧或双侧颈清",
    },
    "ORPHPV-3": {
        "recommended_treatment_options": [
            "同步全身治疗/放疗",
            "手术",
            "诱导化疗（3类）随后放疗或全身治疗/放疗",
            "临床试验",
        ],
        "surgery_detail": "原发灶切除+同侧或双侧颈清",
    },
    "ORPHPV-4": {
        "recommended_treatment_options": [
            "同步全身治疗/放疗（首选）",
            "手术",
            "诱导化疗（3类）随后放疗或同步全身治疗/放疗",
            "临床试验",
        ],
        "surgery_detail": "原发灶切除+同侧或双侧颈清",
    },
    "HYPO-2": {
        "recommended_treatment_options": [
            "根治性放疗 RT",
            "手术",
            "临床试验",
        ],
        "surgery_detail": (
            "部分喉下咽切除（开放/内镜）+同侧或双侧颈清"
            "±甲状腺切除+气管前和同侧气管旁淋巴结清扫"
        ),
    },
    "HYPO-3": {
        "recommended_treatment_options": [
            "放疗或同步全身治疗/放疗",
            "手术",
            "诱导化疗",
            "临床试验",
        ],
        "surgery_detail": (
            "部分或全喉下咽切除+同侧或双侧颈清"
            "±甲状腺切除+气管前和同侧气管旁淋巴结清扫"
        ),
    },
    "HYPO-5": {
        "recommended_treatment_options": [
            "手术",
            "诱导化疗（3类）",
            "同步全身治疗/放疗（3类）",
            "临床试验",
        ],
        "surgery_detail": (
            "全喉下咽切除+同侧或双侧颈清"
            "±甲状腺切除+气管前和同侧气管旁淋巴结清扫"
        ),
    },
    "GLOT-2": {
        "recommended_treatment_options": [
            "内镜切除术（原位癌首选）",
            "放疗",
            "手术",
        ],
        "surgery_detail": "根据指征行部分喉切除术 / 内镜或开放性切除术+颈清",
    },
    "GLOT-3": {
        "recommended_treatment_options": [
            "同步全身治疗/放疗（不适合全身治疗时单纯RT）",
            "手术",
            "诱导化疗",
            "临床试验",
        ],
        "surgery_detail": "同侧或双侧颈清+考虑甲状腺切除以清除中央区淋巴结",
    },
    "GLOT-4": {
        "recommended_treatment_options": [
            "同步全身治疗/放疗",
            "手术",
            "诱导化疗",
            "临床试验",
        ],
        "surgery_detail": (
            "根据指征行喉切除联合甲状腺切除+同侧或双侧颈清"
            "+气管前和同侧气管旁淋巴结清扫"
        ),
    },
    "GLOT-6": {
        "recommended_treatment_options": [
            "手术（首选，T4a,N0-3）",
            "放化疗（拒绝手术或部分T4a）",
            "临床试验",
            "诱导化疗",
        ],
        "surgery_detail": (
            "同侧或双侧颈淋巴结清扫"
            "+为清除中央区淋巴结而进行的甲状腺切除术"
        ),
    },
    "SUPRA-2": {
        "recommended_treatment_options": [
            "手术（适合保留喉功能者）",
            "RT",
        ],
        "surgery_detail": "内镜或开放部分喉切除+颈清",
    },
    "SUPRA-3": {
        "recommended_treatment_options": [
            "同步全身治疗/放疗或单纯RT",
            "手术",
            "诱导化疗",
            "临床试验",
        ],
        "surgery_detail": "喉切除术+甲状腺切除术+同侧、中央组或双侧颈清扫术",
    },
    "SUPRA-5": {
        "recommended_treatment_options": [
            "同步放化疗或RT或根治性放疗",
            "手术",
            "诱导化疗",
            "临床试验",
        ],
        "surgery_detail": "内镜或开放部分喉切除+颈清",
    },
    "SUPRA-6": {
        "recommended_treatment_options": [
            "同步全身治疗/放疗",
            "手术",
            "诱导化疗",
            "临床试验",
        ],
        "surgery_detail": "喉切除+同侧甲状腺切除+颈清",
    },
    "SUPRA-8": {
        "recommended_treatment_options": [
            "手术（T4a,N0-N3首选）",
            "放化疗（拒绝或考虑）",
            "临床试验",
            "诱导化疗",
        ],
        "surgery_detail": "内镜或开放部分喉切除+颈部淋巴结清扫术",
    },
    "ADV-1": {
        "recommended_treatment_options": [
            "同步全身治疗/放疗",
            "诱导化疗",
            "姑息治疗/最佳支持治疗",
            "临床试验",
        ],
        "surgery_detail": "不适合手术切除（T4b或无法切除淋巴结）",
    },
    "ADV-2": {
        "recommended_treatment_options": [
            "姑息性全身治疗",
            "姑息性放疗",
            "最佳支持治疗",
            "临床试验",
        ],
        "surgery_detail": "远处转移（M1），不适合根治性手术",
    },
}


class NCCNRouter:
    """NCCN 路径节点规则引擎。

    按 NCCN 2026.V1 规则，根据癌症部位和临床分期确定路径节点。
    规则严格来自 hnc-benchmark-context-v5.md 第6节。
    """

    def route(
        self,
        tumor_site: str,
        cT: str,
        cN: str,
        M: str = "M0",
        p16_status: Optional[str] = None,
        larynx_surgery_type: Optional[str] = None,
    ) -> dict:
        """根据分期和癌种确定 NCCN 路径节点。

        Args:
            tumor_site: 癌症部位，支持以下值（不区分大小写）：
                "Oral Cavity", "Oropharynx", "Hypopharynx",
                "Glottic", "Supraglottic"。
            cT: 临床 T 分期，如 "cT1", "cT2", "cT3", "cT4a", "cT4b",
                "Tis"（原位癌）。
            cN: 临床 N 分期，如 "cN0", "cN1", "cN2a", "cN2b", "cN2c", "cN3"。
            M: 远处转移，"M0"（默认）或 "M1"。
            p16_status: 仅口咽癌需要，"positive"/"negative"/None。
                None 时如为口咽癌则抛出 ValueError。
            larynx_surgery_type: 仅声门/声门上喉癌部分节点区分用，
                "larynx_sparing"（保留喉功能手术）或
                "total_laryngectomy"（全喉切除）。

        Returns:
            包含以下字段的字典：
            - nccn_pathway_node (str): 节点编号，如 "HYPO-3"
            - recommendation_category (Optional[str]): 推荐等级，
              如 "2A"，None 表示该节点无固定等级
            - recommended_treatment_options (list[str]): 治疗方案列表
            - surgery_detail (str): 手术方式详细描述

        Raises:
            ValueError: tumor_site 不支持时；口咽癌未提供 p16_status 时。
        """
        site = tumor_site.lower().strip()

        if site == "oral cavity":
            node = self._route_oral_cavity(cT, cN, M)
        elif site == "oropharynx":
            if p16_status is None:
                raise ValueError(
                    "口咽癌必须提供 p16_status ('positive' 或 'negative')"
                )
            p16 = p16_status.lower()
            if p16 == "positive":
                node = self._route_oropharynx_p16pos(cT, cN, M)
            elif p16 == "negative":
                node = self._route_oropharynx_p16neg(cT, cN, M)
            else:
                raise ValueError(f"p16_status 无效值: {p16_status!r}")
        elif site == "hypopharynx":
            node = self._route_hypopharynx(cT, cN, M, larynx_surgery_type)
        elif site in ("glottic", "glottic larynx"):
            node = self._route_glottic(cT, cN, M, larynx_surgery_type)
        elif site in ("supraglottic", "supraglottic larynx"):
            node = self._route_supraglottic(cT, cN, M, larynx_surgery_type)
        else:
            raise ValueError(f"不支持的癌症部位: {tumor_site!r}")

        details = self.get_node_details(node)
        return {
            "nccn_pathway_node": node,
            "recommendation_category": NODE_RECOMMENDATION_CATEGORY[node],
            **details,
        }

    def _route_oral_cavity(self, cT: str, cN: str, M: str) -> str:
        """口腔癌路径节点规则。

        规则（来自 context-v5 第6节）：
            T1-2, N0 → OR-2
            T3,N0 / T1-3,N1-3 / T4a,N0-3 → OR-3
            T4b,N0-3 / 无法切除淋巴结 → ADV-1
            M1 → ADV-2

        Args:
            cT: 临床 T 分期。
            cN: 临床 N 分期。
            M: 远处转移状态。

        Returns:
            NCCN 节点编号字符串。
        """
        if M.upper() == "M1":
            return "ADV-2"
        T = self._parse_T_numeric(cT)
        N = self._parse_N_numeric(cN)
        if T == 42:  # T4b
            return "ADV-1"
        if T <= 2 and N == 0:
            return "OR-2"
        return "OR-3"  # T3N0 / T1-3N+ / T4aN0-3

    def _route_oropharynx_p16neg(self, cT: str, cN: str, M: str) -> str:
        """口咽癌 p16 阴性路径节点规则。

        规则（来自 context-v5 第6节）：
            T1-2, N0-1 → ORPH-2
            T3-4a, N0-1 → ORPH-3
            T1-4a, N2-3 → ORPH-4
            T4b,N0-3 / 无法切除 → ADV-1
            M1 → ADV-2

        Args:
            cT: 临床 T 分期。
            cN: 临床 N 分期。
            M: 远处转移状态。

        Returns:
            NCCN 节点编号字符串。
        """
        if M.upper() == "M1":
            return "ADV-2"
        T = self._parse_T_numeric(cT)
        N = self._parse_N_numeric(cN)
        if T == 42:  # T4b
            return "ADV-1"
        if N >= 2:
            return "ORPH-4"
        if T <= 2:  # T1-2, N0-1
            return "ORPH-2"
        return "ORPH-3"  # T3-4a, N0-1

    def _route_oropharynx_p16pos(self, cT: str, cN: str, M: str) -> str:
        """口咽癌 p16 阳性（HPV+）路径节点规则。

        规则（来自 context-v5 第6节）：
            M1 → ADV-2
            T4b → ADV-1
            T1-2, N0 → ORPHPV-1
            T0-2, N1（单节点≤3cm，简化默认）→ ORPHPV-2
            T0-2,N2 / T3,N0-2 → ORPHPV-3
            T0-3,N3 / T4a,N0-3 → ORPHPV-4

        注：N1 节点大小简化处理，统一路由 ORPHPV-2，需专家确认。

        Args:
            cT: 临床 T 分期。
            cN: 临床 N 分期。
            M: 远处转移状态。

        Returns:
            NCCN 节点编号字符串。
        """
        if M.upper() == "M1":
            return "ADV-2"
        T = self._parse_T_numeric(cT)
        N = self._parse_N_numeric(cN)
        if T == 42:  # T4b
            return "ADV-1"
        if N >= 3:
            return "ORPHPV-4"
        if T >= 41:  # T4a / T4
            return "ORPHPV-4"
        if T == 3:
            return "ORPHPV-3"
        # T0-2
        if N == 0:
            return "ORPHPV-1"
        if N == 1:
            return "ORPHPV-2"  # 简化：单节点≤3cm，专家需确认
        return "ORPHPV-3"  # N == 2

    def _route_hypopharynx(
        self,
        cT: str,
        cN: str,
        M: str,
        larynx_surgery_type: Optional[str],
    ) -> str:
        """下咽癌路径节点规则。

        规则（来自 context-v5 第6节）：
            适合喉保留手术（多数T1N0，部分T2N0）→ HYPO-2
            T1-3, N0-3（需全切）→ HYPO-3
            T4a, N0-3 → HYPO-5
            T4b / 无法切除 / 不适合手术 → ADV-1
            M1 → ADV-2

        Args:
            cT: 临床 T 分期。
            cN: 临床 N 分期。
            M: 远处转移状态。
            larynx_surgery_type: "larynx_sparing" 时 T1-2N0 → HYPO-2，
                否则 T1-3 → HYPO-3。

        Returns:
            NCCN 节点编号字符串。
        """
        if M.upper() == "M1":
            return "ADV-2"
        T = self._parse_T_numeric(cT)
        N = self._parse_N_numeric(cN)
        if T == 42:  # T4b
            return "ADV-1"
        if T >= 41:  # T4a
            return "HYPO-5"
        # 喉保留手术：多数T1N0，部分T2N0
        if larynx_surgery_type == "larynx_sparing" and T <= 2 and N == 0:
            return "HYPO-2"
        return "HYPO-3"  # 需全喉切除 T1-3, N0-3

    def _route_glottic(
        self,
        cT: str,
        cN: str,
        M: str,
        larynx_surgery_type: Optional[str],
    ) -> str:
        """声门喉癌路径节点规则。

        规则（来自 context-v5 第6节）：
            原位癌/适合保留(T1-2N0,选定T3N0) → GLOT-2
            T3需全喉N0-1 → GLOT-3
            T3需全喉N2-3 → GLOT-4
            T4a → GLOT-6
            T4b → ADV-1
            M1 → ADV-2

        Args:
            cT: 临床 T 分期（"Tis" 表示原位癌）。
            cN: 临床 N 分期。
            M: 远处转移状态。
            larynx_surgery_type: "larynx_sparing" 或 "total_laryngectomy"。

        Returns:
            NCCN 节点编号字符串。
        """
        if M.upper() == "M1":
            return "ADV-2"
        T = self._parse_T_numeric(cT)
        N = self._parse_N_numeric(cN)
        if T == 42:  # T4b
            return "ADV-1"
        if T >= 41:  # T4a
            return "GLOT-6"
        if T == 0:  # Tis（原位癌）
            return "GLOT-2"
        if T <= 2 and N == 0:
            return "GLOT-2"
        if T == 3:
            if larynx_surgery_type == "larynx_sparing":
                return "GLOT-2"  # 选定T3N0适合保留喉
            if N <= 1:
                return "GLOT-3"
            return "GLOT-4"
        # T1-2 with N+ fallback
        return "GLOT-3"

    def _route_supraglottic(
        self,
        cT: str,
        cN: str,
        M: str,
        larynx_surgery_type: Optional[str],
    ) -> str:
        """声门上喉癌路径节点规则。

        规则（来自 context-v5 第6节）：
            适合保留(多T1-2N0,部分T3) → SUPRA-2
            T3N0全喉 → SUPRA-3
            T4aN0 → SUPRA-8
            N+ → SUPRA-4 分流：
                T1-2N+/部分T3N1 → SUPRA-5
                多数T3N1-3 → SUPRA-6
                T4aN1-3 → SUPRA-8
            T4b → ADV-1
            M1 → ADV-2

        Args:
            cT: 临床 T 分期。
            cN: 临床 N 分期。
            M: 远处转移状态。
            larynx_surgery_type: "larynx_sparing" 或 "total_laryngectomy"。

        Returns:
            NCCN 节点编号字符串。
        """
        if M.upper() == "M1":
            return "ADV-2"
        T = self._parse_T_numeric(cT)
        N = self._parse_N_numeric(cN)
        if T == 42:  # T4b
            return "ADV-1"
        if T >= 41:  # T4a（N0 或 N+ 均→SUPRA-8）
            return "SUPRA-8"
        # N+ → SUPRA-4 分流
        if N >= 1:
            if T <= 2:
                return "SUPRA-5"
            # T3, N+
            if N == 1 and larynx_surgery_type == "larynx_sparing":
                return "SUPRA-5"  # 部分T3,N1适合保留喉
            return "SUPRA-6"  # 大多数T3,N1-3
        # N0 分支
        if T <= 2:
            return "SUPRA-2"  # 大多T1-2,N0适合保留喉
        # T3, N0
        if larynx_surgery_type == "total_laryngectomy":
            return "SUPRA-3"
        return "SUPRA-2"  # 部分T3可保留喉（未指定则默认SUPRA-2）

    @staticmethod
    def _parse_T_numeric(cT: str) -> int:
        """将 cT 字符串解析为数值用于比较（Tis=0, T1=1, T2=2, T3=3, T4a=41, T4b=42）。

        Args:
            cT: 如 "cT3", "cT4a", "Tis"。

        Returns:
            整数表示，便于大小比较。

        Raises:
            ValueError: 无法识别的 cT 格式。
        """
        s = cT.strip().lower()
        for prefix in ("ct", "pt", "t"):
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
            return 41  # T4a，或未标注a/b的T4按T4a处理
        if s == "4b":
            return 42
        raise ValueError(f"无法识别的 T 分期格式: {cT!r}")

    @staticmethod
    def _parse_N_numeric(cN: str) -> int:
        """将 cN 字符串解析为数值（N0=0, N1=1, N2/2a/2b/2c=2, N3=3）。

        Args:
            cN: 如 "cN0", "cN2b", "cN3"。

        Returns:
            整数表示，便于大小比较。

        Raises:
            ValueError: 无法识别的 cN 格式。
        """
        s = cN.strip().lower()
        for prefix in ("cn", "pn", "n"):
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
            return 1  # pN+：至少一个阳性节点
        raise ValueError(f"无法识别的 N 分期格式: {cN!r}")

    def get_node_details(self, node: str) -> dict:
        """获取节点的推荐治疗方案和手术细节文本。

        Args:
            node: NCCN 节点编号，如 "HYPO-3"。

        Returns:
            包含 recommended_treatment_options 和 surgery_detail 的字典。

        Raises:
            KeyError: 未知节点编号。
        """
        if node not in _NODE_DETAILS:
            raise KeyError(f"未知 NCCN 节点编号: {node!r}")
        return dict(_NODE_DETAILS[node])


def parse_args() -> argparse.Namespace:
    """解析命令行参数（调试用）。"""
    parser = argparse.ArgumentParser(
        description="NCCN 路径节点规则引擎（NCCN 2026.V1）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python data_processing/nccn_router.py \\
      --tumor-site Hypopharynx \\
      --cT cT3 --cN cN2b --M M0

  python data_processing/nccn_router.py \\
      --tumor-site Oropharynx \\
      --cT cT2 --cN cN1 --M M0 \\
      --p16 positive

癌种可选值：
  "Oral Cavity", "Oropharynx", "Hypopharynx", "Glottic", "Supraglottic"
        """,
    )
    parser.add_argument("--tumor-site", required=True, help="癌症部位")
    parser.add_argument("--cT", required=True, help="临床 T 分期，如 cT3")
    parser.add_argument("--cN", required=True, help="临床 N 分期，如 cN2b")
    parser.add_argument("--M", default="M0", help="远处转移，M0 或 M1（默认 M0）")
    parser.add_argument(
        "--p16",
        choices=["positive", "negative"],
        help="p16/HPV 状态（仅口咽癌需要）",
    )
    parser.add_argument(
        "--larynx-surgery",
        choices=["larynx_sparing", "total_laryngectomy"],
        help="喉癌手术类型（影响部分节点分流）",
    )
    return parser.parse_args()


def main() -> None:
    """命令行调试入口（不作为正式数据处理流程使用）。"""
    args = parse_args()
    router = NCCNRouter()
    result = router.route(
        tumor_site=args.tumor_site,
        cT=args.cT,
        cN=args.cN,
        M=args.M,
        p16_status=args.p16,
        larynx_surgery_type=args.larynx_surgery,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
