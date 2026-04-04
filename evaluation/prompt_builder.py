"""
prompt_builder.py — 各步骤标准化 Prompt 构建器

功能：
    为 Step 1~4 的每次模型调用构建完整的 Prompt，
    包含阶段说明、输入数据（JSON）、输出 Schema 和约束提示。

    关键约束（所有步骤共用）：
    - 数据集不存在帕博利珠单抗治疗，明确告知模型
    - 口咽癌附加子任务：先询问信息，系统提供 p16 后再给出路径
    - 零幻觉约束（Step 2）：evidence 必须直接引用原文短语

输入（作为可导入模块）：
    from evaluation.prompt_builder import PromptBuilder
    builder = PromptBuilder()
    prompt = builder.build(
        step=1,
        case_input=step1_input_dict,
        previous_outputs=None,
        mode="AR",
    )
"""

from typing import Any, Optional


COMMON_CONSTRAINTS = """
重要约束（所有步骤适用）：
1. 本数据集中不存在帕博利珠单抗（pembrolizumab）治疗，请勿在辅助治疗建议中包含此药物。
2. 输出必须严格符合指定的 JSON Schema，不得添加额外字段。
3. 无法从提供信息中确定的字段，填写 "Cannot Determine"，严禁推断或猜测。
"""

STEP_PHASES = {
    1: "STAGING_AND_TREATMENT_DECISION",
    2: "SURGERY_GROSS_PATHOLOGY",
    3: "WSI_MICROSCOPIC_CONFIRMATION",
    4: "ADJUVANT_TREATMENT_DECISION",
}


class PromptBuilder:
    """各步骤标准化 Prompt 构建器。"""

    def build(
        self,
        step: int,
        case_input: dict[str, Any],
        previous_outputs: Optional[dict[str, Any]] = None,
        mode: str = "AR",
        is_oropharynx_p16_inquiry: bool = False,
    ) -> str:
        """构建指定步骤的完整 Prompt。

        Args:
            step: 步骤编号（1-4）。
            case_input: 该步骤的输入数据字典。
            previous_outputs: 前步骤的输出（AR 模式为模型自身输出，
                IND 模式为 GT）。None 表示 Step 1 无前序输出。
            mode: "AR"（级联传播）或 "IND"（每步注入GT）。
            is_oropharynx_p16_inquiry: Step 1 口咽癌附加子任务
                第一轮询问时设为 True（系统询问模型还需要什么信息）。

        Returns:
            完整的 Prompt 字符串，可直接传入模型 API。

        Raises:
            ValueError: step 不在 1-4 范围内时。
        """
        pass

    def build_step1(
        self,
        case_input: dict[str, Any],
        is_oropharynx: bool = False,
        p16_result: Optional[str] = None,
    ) -> str:
        """构建 Step 1 Prompt（临床分期 + NCCN路径 + 初始治疗决策）。

        Args:
            case_input: step1_input.json 内容。
            is_oropharynx: True 时启用 p16 附加子任务流程。
            p16_result: 第二轮时系统提供的 p16 结果，None 表示第一轮。

        Returns:
            Step 1 Prompt 字符串。
        """
        pass

    def build_step2(
        self,
        case_input: dict[str, Any],
        step1_output: dict[str, Any],
    ) -> str:
        """构建 Step 2 Prompt（手术报告 → 大体病理）。

        包含零幻觉硬约束说明：evidence 必须直接引用报告原文短语。

        Args:
            case_input: step2_input.json 内容（含手术报告文本）。
            step1_output: Step 1 的输出（AR 模型自身 / IND GT）。

        Returns:
            Step 2 Prompt 字符串。
        """
        pass

    def build_step3(
        self,
        case_input: dict[str, Any],
        step2_output: dict[str, Any],
        has_lymphnode_wsi: bool,
        ln_wsi_missing_reason: Optional[str],
    ) -> str:
        """构建 Step 3 Prompt（WSI 图像 → 微观病理更新）。

        包含淋巴结 WSI 缺失标记说明（not_applicable / Cannot Determine）。

        Args:
            case_input: step3 输入（图像路径等元信息）。
            step2_output: Step 2 的输出摘要。
            has_lymphnode_wsi: 是否有淋巴结 WSI 文件。
            ln_wsi_missing_reason: null/"pN0"/"specimen_unavailable"。

        Returns:
            Step 3 Prompt 字符串（图像以 base64 单独传入 API，此处不含图像内容）。
        """
        pass

    def build_step4(
        self,
        steps_1_3_outputs: dict[str, Any],
        meta: dict[str, Any],
    ) -> str:
        """构建 Step 4 Prompt（汇总 → 辅助治疗决策）。

        Step 4 有两个子任务：
        - 子任务A（20%）：汇总 Steps 1-3 完整患者画像
        - 子任务B（80%）：按顺序输出辅助治疗决策

        Args:
            steps_1_3_outputs: Steps 1-3 的累积输出（AR 模型自身 / IND GT）。
            meta: 患者 meta.json（含 staging_upgrade 等）。

        Returns:
            Step 4 Prompt 字符串。
        """
        pass

    def get_step_output_schema(self, step: int) -> dict:
        """获取指定步骤的输出 JSON Schema。

        Args:
            step: 步骤编号（1-4）。

        Returns:
            JSON Schema 字典（用于输出格式约束提示）。
        """
        pass
