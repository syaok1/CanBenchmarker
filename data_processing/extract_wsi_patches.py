"""
extract_wsi_patches.py — 从 SVS 格式 WSI 中提取带比例尺的 patch 图像

功能：
    读取原发灶和淋巴结 WSI（SVS 格式），结合 GeoJSON 肿瘤标注，
    提取三个分辨率的 patch 并绘制比例尺，保存为 JPEG。

    Tier1（有 GeoJSON 标注）：
        读取多边形坐标 → 计算外接矩形 + 10% 边距 → openslide read_region()
    Tier2（无标注时 fallback）：
        缩略图检测组织区域 → 从高密度区采样 6 个 tile → 选最佳

输出格式：
    primary_5x_scalebar.jpg    target_mpp=2.0µm/px，比例尺 100µm
    primary_20x_scalebar.jpg   target_mpp=0.5µm/px，比例尺 50µm
    lymphnode_10x_scalebar.jpg target_mpp=1.0µm/px，比例尺 100µm（pN+ 时）

比例尺绘制：
    bar_px = int(scalebar_um / target_mpp)
    右下角绘制白色矩形 + "100µm" 黑色文字

注：Claude API 单图上限 5MB，提取后超出时自动降质量压缩。

输入：
    - --wsi-dir: WSI_PrimaryTumor/ 目录
    - --geojson-dir: WSI_PrimaryTumor_Annotations/ 目录
    - --ln-wsi-dir: WSI_LymphNode/ 目录
    - --output-dir: 输出 Case 目录
    - --patient-ids: 指定处理的患者 ID 列表（不指定则处理全部）
    - --dry-run: 跳过 openslide 调用，只验证目录结构和参数

运行示例：
    python data_processing/extract_wsi_patches.py \\
        --wsi-dir /path/to/HANCOCK/WSI_PrimaryTumor \\
        --geojson-dir /path/to/HANCOCK/WSI_PrimaryTumor_Annotations \\
        --ln-wsi-dir /path/to/HANCOCK/WSI_LymphNode \\
        --output-dir ./dataset/cases \\
        --patient-ids 0001 0002 0003 \\
        --dry-run
"""

import argparse
from pathlib import Path
from typing import Optional


# 目标分辨率配置（µm/px）
WSI_TARGET_MPP = {
    "primary_5x": 2.0,
    "primary_20x": 0.5,
    "lymphnode_10x": 1.0,
}

# 比例尺长度（µm）
SCALEBAR_UM = {
    "primary_5x": 100,
    "primary_20x": 50,
    "lymphnode_10x": 100,
}


def load_geojson_annotation(
    geojson_path: Path,
) -> Optional[list[list[float]]]:
    """从 GeoJSON 文件读取肿瘤标注多边形坐标。

    Args:
        geojson_path: GeoJSON 文件路径（QuPath 格式）。

    Returns:
        多边形坐标列表 [[x1, y1], [x2, y2], ...]，
        无标注时返回 None。
    """
    pass


def compute_roi_from_polygon(
    polygon: list[list[float]],
    margin_ratio: float = 0.10,
) -> tuple[int, int, int, int]:
    """计算多边形的外接矩形 ROI（含边距）。

    Args:
        polygon: 多边形坐标列表。
        margin_ratio: 边距比例（默认 10%）。

    Returns:
        (x, y, width, height)：ROI 在 level-0 坐标系中的位置和尺寸。
    """
    pass


def extract_patch_tier1(
    wsi_path: Path,
    polygon: list[list[float]],
    target_mpp: float,
    scalebar_um: int,
    output_path: Path,
    jpeg_quality: int = 85,
) -> None:
    """Tier1：使用 GeoJSON 标注提取 patch（有标注时优先使用）。

    Args:
        wsi_path: SVS 文件路径。
        polygon: 肿瘤标注多边形坐标。
        target_mpp: 目标分辨率（µm/px）。
        scalebar_um: 比例尺长度（µm）。
        output_path: 输出 JPEG 路径。
        jpeg_quality: JPEG 压缩质量（1-95）。
    """
    pass


def extract_patch_tier2(
    wsi_path: Path,
    target_mpp: float,
    scalebar_um: int,
    output_path: Path,
    jpeg_quality: int = 85,
) -> None:
    """Tier2：无标注时 fallback，从缩略图检测组织区域提取。

    策略：
        1. 获取 level-3 或 level-4 缩略图
        2. 转灰度，Otsu 阈值分割前景（组织）
        3. 从高密度前景区采样 6 个 tile
        4. 选择前景占比最高的 tile 作为 patch

    Args:
        wsi_path: SVS 文件路径。
        target_mpp: 目标分辨率（µm/px）。
        scalebar_um: 比例尺长度（µm）。
        output_path: 输出 JPEG 路径。
        jpeg_quality: JPEG 压缩质量（1-95）。
    """
    pass


def draw_scalebar(
    image,
    target_mpp: float,
    scalebar_um: int,
) -> None:
    """在图像右下角绘制比例尺（原地修改）。

    Args:
        image: PIL Image 对象（RGB 模式）。
        target_mpp: 当前图像的分辨率（µm/px），用于计算比例尺像素长度。
        scalebar_um: 比例尺代表的物理长度（µm）。
    """
    pass


def process_patient(
    patient_id: str,
    wsi_dir: Path,
    geojson_dir: Path,
    ln_wsi_dir: Path,
    output_dir: Path,
    jpeg_quality: int = 85,
    dry_run: bool = False,
) -> dict:
    """处理单个患者的 WSI 提取。

    Args:
        patient_id: 患者 ID，如 "0001"。
        wsi_dir: WSI_PrimaryTumor/ 目录（含癌种子目录）。
        geojson_dir: WSI_PrimaryTumor_Annotations/ 目录。
        ln_wsi_dir: WSI_LymphNode/ 目录。
        output_dir: Case 数据集输出目录。
        jpeg_quality: JPEG 压缩质量。
        dry_run: True 时跳过实际 openslide 调用。

    Returns:
        处理结果字典：
        {patient_id, primary_5x: "ok"/"failed"/"skipped",
         primary_20x: ..., lymphnode_10x: ..., tier_used: "1"/"2"}
    """
    pass


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="从 SVS 格式 WSI 中提取带比例尺的 patch 图像",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # dry-run（验证参数和目录结构）
  python data_processing/extract_wsi_patches.py \\
      --wsi-dir /path/to/HANCOCK/WSI_PrimaryTumor \\
      --geojson-dir /path/to/HANCOCK/WSI_PrimaryTumor_Annotations \\
      --ln-wsi-dir /path/to/HANCOCK/WSI_LymphNode \\
      --output-dir ./dataset/cases \\
      --dry-run

  # 处理指定患者
  python data_processing/extract_wsi_patches.py \\
      --wsi-dir /path/to/HANCOCK/WSI_PrimaryTumor \\
      --geojson-dir /path/to/HANCOCK/WSI_PrimaryTumor_Annotations \\
      --ln-wsi-dir /path/to/HANCOCK/WSI_LymphNode \\
      --output-dir ./dataset/cases \\
      --patient-ids 0001 0002 0003
        """,
    )
    parser.add_argument(
        "--wsi-dir",
        type=Path,
        required=True,
        help="WSI_PrimaryTumor/ 目录",
    )
    parser.add_argument(
        "--geojson-dir",
        type=Path,
        required=True,
        help="WSI_PrimaryTumor_Annotations/ 目录",
    )
    parser.add_argument(
        "--ln-wsi-dir",
        type=Path,
        required=True,
        help="WSI_LymphNode/ 目录",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("./dataset/cases"),
        help="Case 数据集输出目录（默认 ./dataset/cases）",
    )
    parser.add_argument(
        "--patient-ids",
        nargs="+",
        help="指定处理的患者 ID 列表（不指定则处理全部）",
    )
    parser.add_argument(
        "--jpeg-quality",
        type=int,
        default=85,
        help="JPEG 压缩质量，1-95（默认 85）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="跳过 openslide 调用，仅验证目录结构和参数",
    )
    return parser.parse_args()


def main() -> None:
    """脚本主入口。"""
    parse_args()  # ensures --help works; business logic not yet implemented
    pass


if __name__ == "__main__":
    main()
