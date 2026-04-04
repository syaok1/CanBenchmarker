# HNC-Benchmark

评测多模态大语言模型（MLLM）在**头颈癌临床推理**能力的公开 Benchmark。

基于 [Hancock 数据集](https://www.cancerimagingarchive.net/collection/hancock/)（763例真实患者，德国Erlangen，2005-2019），完整模拟 NCCN 2026.V1 标准诊疗闭环：临床分期决策 → 初始治疗决策 → 手术大体病理 → WSI 微观病理 → 辅助治疗决策。

---

## 目录

- [项目概述](#项目概述)
- [环境安装](#环境安装)
- [Hancock 数据获取](#hancock-数据获取)
- [脚本运行顺序](#脚本运行顺序)
- [各脚本说明](#各脚本说明)
- [目录结构](#目录结构)
- [配置文件](#配置文件)

---

## 项目概述

**四步顺序推理链**，上下文累积，错误可级联传播：

| 步骤 | 阶段标识 | 输入 | 核心输出 |
|------|---------|------|---------|
| Step 1 | `STAGING_AND_TREATMENT_DECISION` | 基本信息 + cT/cN | NCCN节点 + 治疗方案 |
| Step 2 | `SURGERY_GROSS_PATHOLOGY` | 手术报告 + 病史 | 初步 pT/R/组织型 + evidence |
| Step 3 | `WSI_MICROSCOPIC_CONFIRMATION` | WSI图像（5x/20x/10x） | 完整微观病理 + 精确分期 |
| Step 4 | `ADJUVANT_TREATMENT_DECISION` | Steps 1-3 输出摘要 | 辅助治疗方案 |

**两种评分模式**：
- **AR Score**（级联传播）：使用模型自身前步输出
- **IND Score**（注入GT）：每步使用 GT 作为上下文，独立评分

**覆盖癌种**：口腔癌、口咽癌(p16-)、口咽癌(p16+)、下咽癌、声门喉癌、声门上喉癌

---

## 环境安装

**Python 版本要求**：>= 3.10

```bash
# 1. 克隆项目
git clone https://github.com/syaok1/CanBenchmarker.git
cd CanBenchmarker

# 2. 创建虚拟环境（推荐）
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 3. 安装 Python 依赖
pip install openslide-python Pillow numpy pandas anthropic tqdm openpyxl pyyaml pytest

# 4. 安装系统依赖（Linux，WSI 读取必需）
sudo apt-get install -y openslide-tools

# macOS:
# brew install openslide

# 5. 复制配置文件并填写路径
cp config.example.yaml config.yaml
# 编辑 config.yaml，填写 hancock_root 和 anthropic_api_key
```

**验证安装**（无需 Hancock 数据）：
```bash
# 运行所有单元测试
python -m pytest tests/ -v

# 验证各脚本有 --help
python data_processing/nccn_router.py --help
python data_processing/case_builder.py --help
python evaluation/run_benchmark.py --help
```

---

## Hancock 数据获取

数据集页面：https://www.cancerimagingarchive.net/collection/hancock/

**下载工具**：需要 [IBM Aspera Connect](https://www.ibm.com/aspera/connect/) 插件（浏览器扩展）

**总量约 4.5TB**，建议按需下载：

| 优先级 | 目录 | 大小（估计） | 用途 |
|--------|------|------------|------|
| 🔴 必须 | `StructuredData/` | <10MB | cT/cN/病理GT（Step 1/3/4 GT核心） |
| 🔴 必须 | `TextData/reports_english/` | <500MB | 手术报告（Step 2 输入） |
| 🟡 重要 | `TextData/histories_english/` | <200MB | 病史（Step 1 辅助输入） |
| 🟡 重要 | `WSI_PrimaryTumor_Annotations/` | <100MB | GeoJSON 标注（WSI ROI 提取） |
| 🟢 最后 | `WSI_PrimaryTumor/` | ~3TB | 原发灶 WSI |
| 🟢 最后 | `WSI_LymphNode/` | ~1TB | 淋巴结 WSI |

下载后确保目录结构如下：
```
HANCOCK/
├── StructuredData/
│   ├── clinical_data.json
│   ├── pathological_data.json
│   └── blood_data.json
├── TextData/
│   ├── reports_english/
│   └── histories_english/
├── WSI_PrimaryTumor/{oral_cavity,oropharynx,hypopharynx,larynx}/*.svs
├── WSI_LymphNode/*.svs
└── WSI_PrimaryTumor_Annotations/*.geojson
```

---

## 脚本运行顺序

> **注意**：所有脚本支持 `--dry-run`，开发者无数据时可验证逻辑。
> 数据依赖步骤由**数据运行方**执行。

```
PHASE 0：数据处理（需要 Hancock 数据）
─────────────────────────────────────
Step 1  parse_hancock.py          解析结构化数据，输出字段完整性报告
Step 2  classify_larynx_icd.py    按 ICD codes 区分声门/声门上喉癌
Step 3  detect_data_issues.py     检测矛盾数据案例
Step 4  detect_cTcN_leak.py       检测手术报告/病史中的 cT/cN 泄露
Step 5  clean_surgery_reports.py  标记含辅助治疗建议的段落（人工删除）
Step 6  extract_wsi_patches.py    从 SVS 提取带比例尺的 patch 图像
Step 7  record_ln_wsi_status.py   记录淋巴结 WSI 可用状态
Step 8  case_builder.py           串联以上输出，生成完整 Case 目录
Step 9  generate_expert_review.py 生成专家标注工作表（待人工审核）
Step 10 validate_dataset.py       统计数据集质量，划分评测集

专家标注（人工）：
  expert_review/*.csv 中的 evidence anchors、矛盾数据、ICD 归类等

PHASE 1：评测引擎（不需要数据，可立即开发/测试）
───────────────────────────────────────────────
  evaluation/run_benchmark.py     批量评测主入口
  evaluation/results_aggregator.py 汇总结果，生成排行榜条目

PHASE 2：网站（不需要数据）
──────────────────────────
  website/  参见 website/README_deploy.md
```

### 完整运行示例

```bash
# 1. 解析结构化数据（--dry-run 验证逻辑）
python data_processing/parse_hancock.py \
  --hancock-root /path/to/HANCOCK \
  --output completeness_report.csv \
  --dry-run

# 2. 区分声门/声门上喉癌
python data_processing/classify_larynx_icd.py \
  --input /path/to/HANCOCK/StructuredData/clinical_data.json \
  --output expert_review/icd_larynx_review.csv \
  --dry-run

# 3. 检测数据矛盾
python data_processing/detect_data_issues.py \
  --input /path/to/HANCOCK/StructuredData/pathological_data.json \
         /path/to/HANCOCK/StructuredData/clinical_data.json \
  --output expert_review/data_contradiction_list.csv \
  --dry-run

# 4. 检测 cT/cN 泄露
python data_processing/detect_cTcN_leak.py \
  --text-dir /path/to/HANCOCK/TextData \
  --output expert_review/leak_list.csv \
  --dry-run

# 5. 清洗手术报告（标记待删段落）
python data_processing/clean_surgery_reports.py \
  --text-dir /path/to/HANCOCK/TextData/reports_english \
  --output expert_review/adjuvant_suggestion_list.csv \
  --dry-run

# 6. 提取 WSI patches
python data_processing/extract_wsi_patches.py \
  --wsi-dir /path/to/HANCOCK/WSI_PrimaryTumor \
  --geojson-dir /path/to/HANCOCK/WSI_PrimaryTumor_Annotations \
  --ln-wsi-dir /path/to/HANCOCK/WSI_LymphNode \
  --output-dir ./dataset/cases \
  --dry-run

# 7. 记录淋巴结 WSI 状态
python data_processing/record_ln_wsi_status.py \
  --ln-wsi-dir /path/to/HANCOCK/WSI_LymphNode \
  --pathological-data /path/to/HANCOCK/StructuredData/pathological_data.json \
  --dataset-dir ./dataset/cases \
  --dry-run

# 8. 生成完整 Case（串联主入口，使用 config.yaml）
python data_processing/case_builder.py \
  --config config.yaml \
  --dry-run

# 9. 生成专家审核工作表
python data_processing/generate_expert_review.py \
  --dataset-dir ./dataset/cases \
  --output-dir ./expert_review \
  --dry-run

# 10. 数据集质量验证
python data_processing/validate_dataset.py \
  --dataset-dir ./dataset/cases \
  --output dataset_stats_report.md \
  --dry-run

# 评测（使用 mock 跳过真实 API 调用）
python evaluation/run_benchmark.py \
  --model gpt-4o \
  --dataset-dir ./dataset/cases \
  --case-list ./dataset/benchmark_cases.json \
  --output-dir ./results \
  --mode AR \
  --mock
```

---

## 各脚本说明

### `data_processing/`

| 脚本 | 功能 | 需要数据 |
|------|------|---------|
| `parse_hancock.py` | 解析 clinical/pathological JSON，输出字段完整性报告 | 是 |
| `classify_larynx_icd.py` | 按 ICD C32.x 区分声门/声门上喉癌 | 是 |
| `detect_data_issues.py` | 检测 adjuvant 字段矛盾案例 | 是 |
| `detect_cTcN_leak.py` | 扫描文本中的 cT/cN 明确描述 | 是 |
| `nccn_router.py` | **NCCN路径规则引擎**（纯规则，无需数据） | 否 |
| `adjuvant_router.py` | **辅助治疗决策引擎**（纯规则，无需数据） | 否 |
| `clean_surgery_reports.py` | 标记手术报告中的辅助治疗建议段落 | 是 |
| `extract_wsi_patches.py` | 从 SVS 提取带比例尺的 patch（5x/20x/10x） | 是 |
| `record_ln_wsi_status.py` | 记录淋巴结 WSI 可用状态，写入 meta.json | 是 |
| `case_builder.py` | 串联主入口，生成完整 Case 目录结构 | 是 |
| `generate_expert_review.py` | 生成专家标注工作表（xlsx/csv） | 是 |
| `validate_dataset.py` | 数据集质量统计，划分评测集 | 是 |

### `evaluation/`

| 脚本 | 功能 |
|------|------|
| `prompt_builder.py` | 为每步骤构建标准化 Prompt |
| `model_runner.py` | 统一多模型调用接口（OpenAI/Anthropic/Google/本地） |
| `wsi_image_encoder.py` | WSI patch 转 base64，处理大小限制 |
| `structured_scorer.py` | 结构化字段自动评分（按 context-v5 第8节规则） |
| `llm_judge.py` | LLM-as-Judge 评分（自由文本字段） |
| `safety_checker.py` | 高危错误检测，输出 CSS 分和 flag 列表 |
| `case_evaluator.py` | 单 Case 完整评分（整合三个评分器） |
| `run_benchmark.py` | 批量评测主入口，支持断点续跑 |
| `results_aggregator.py` | 汇总分数，生成排行榜条目 |

---

## 目录结构

```
CanBenchmarker/
├── CLAUDE.md                          # Claude Code 自动读取的项目说明
├── README.md                          # 本文件
├── config.example.yaml                # 配置文件模板
├── hnc-benchmark-context-v5.md        # 项目上下文（详细规则）
├── hnc-benchmark-todo-v3.md           # 开发任务清单
│
├── data_processing/                   # PHASE 0：数据处理
├── evaluation/                        # PHASE 1：评测引擎
├── tests/                             # 单元测试
├── scripts/                           # 辅助脚本（上传/部署）
├── website/                           # PHASE 2：公开网站
│
├── dataset/                           # 生成的数据集（.gitignore 排除大文件）
│   ├── cases/
│   └── benchmark_cases.json
│
└── expert_review/                     # 专家审核文件
```

---

## 配置文件

```bash
cp config.example.yaml config.yaml
```

主要字段说明见 `config.example.yaml` 内注释。`mock_mode: true` 或命令行加 `--dry-run` 可在无数据环境下验证脚本逻辑。
