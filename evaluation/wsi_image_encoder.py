"""
wsi_image_encoder.py — WSI patch 图像编码器

功能：
    将 step3_images/ 目录下的 WSI patch 图像编码为 API 要求的 base64 格式，
    并处理各 API 的大小限制。

API 限制：
    Claude API：单图上限 5MB，超出时自动降质量压缩
    Prompt 内最多 20 张图像（本项目每 Case 最多 3 张，不超限）
    OpenAI GPT-4V：单图上限 20MB
    Google Gemini：单图上限 20MB

输入（作为可导入模块）：
    from evaluation.wsi_image_encoder import WSIImageEncoder
    encoder = WSIImageEncoder(max_size_mb=5.0)
    images = encoder.encode_case_images(
        case_dir=Path("./dataset/cases/Case_0001"),
        api_provider="anthropic",
    )
    # 返回：[
    #   {"type": "base64", "media_type": "image/jpeg", "data": "..."},
    #   ...
    # ]
"""

import base64
from pathlib import Path
from typing import Any, Optional


MAX_SIZE_MB = {
    "anthropic": 5.0,
    "openai": 20.0,
    "google": 20.0,
}

IMAGE_FILENAMES = [
    "primary_5x_scalebar.jpg",
    "primary_20x_scalebar.jpg",
    "lymphnode_10x_scalebar.jpg",
]


class WSIImageEncoder:
    """WSI patch 图像编码器。

    Args:
        max_size_mb: 单图大小上限（MB），超出时自动降质量。
    """

    def __init__(self, max_size_mb: float = 5.0) -> None:
        pass

    def encode_case_images(
        self,
        case_dir: Path,
        api_provider: str = "anthropic",
    ) -> list[dict[str, Any]]:
        """编码 Case 目录下所有可用的 WSI patch 图像。

        自动跳过缺失的淋巴结 WSI（has_lymphnode_wsi=False 时）。

        Args:
            case_dir: Case 目录路径（含 step3_images/ 和 meta.json）。
            api_provider: API 提供商（"anthropic"/"openai"/"google"），
                影响大小限制和输出格式。

        Returns:
            图像内容列表，格式符合对应 API 的多模态输入规范：
            Anthropic：[{"type": "base64", "media_type": ..., "data": ...}]
            OpenAI：[{"type": "image_url", "image_url": {"url": "data:..."}}]
        """
        pass

    def encode_single_image(
        self,
        image_path: Path,
        api_provider: str = "anthropic",
        max_size_mb: Optional[float] = None,
    ) -> Optional[dict[str, Any]]:
        """编码单张图像为 API 所需格式。

        Args:
            image_path: 图像文件路径（JPEG）。
            api_provider: API 提供商。
            max_size_mb: 大小上限覆盖（None 时使用 MAX_SIZE_MB[api_provider]）。

        Returns:
            编码后的图像字典，文件不存在时返回 None。
        """
        pass

    def compress_to_limit(
        self,
        image_path: Path,
        max_size_mb: float,
        min_quality: int = 40,
    ) -> bytes:
        """将图像压缩到指定大小限制内。

        迭代降低 JPEG 质量（步长 10）直到满足大小要求。

        Args:
            image_path: 原始图像路径。
            max_size_mb: 目标大小上限（MB）。
            min_quality: 最低允许质量（默认 40，低于此则裁剪图像）。

        Returns:
            压缩后的 JPEG 字节数据。

        Raises:
            ValueError: 即使最低质量也无法满足大小限制时。
        """
        pass
