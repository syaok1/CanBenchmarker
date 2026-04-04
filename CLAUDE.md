# CLAUDE.md — HNC-Benchmark 项目说明（供 Claude Code 自动读取）

## 必读文件（每次新会话开始时请先读取）

1. `hnc-benchmark-context-v5.md` — 完整项目上下文（数据集、四步流程、评分规则、NCCN映射表）
2. `hnc-benchmark-todo-v3.md` — 开发任务清单和目录结构规范

## 项目角色分工

| 角色 | 负责内容 |
|------|---------|
| **开发者（你/我）** | 搭建框架、编写所有脚本和程序逻辑 |
| **数据运行方** | 下载 Hancock 数据、运行脚本、生成数据集、专家标注 |

**关键约束**：
- 所有脚本数据路径通过 `--config config.yaml` 或命令行参数传入，**禁止硬编码路径**
- 所有脚本必须支持 `--dry-run`（使用内置 mock 数据，不读取真实文件）
- 每个脚本有清晰的 `--help` 说明

## 项目简介

**目标**：构建评测多模态大语言模型（MLLM）在头颈癌临床推理能力的公开 Benchmark。

**数据集**：Hancock（763例，德国Erlangen，2005-2019）
- 原发灶 WSI（709张 SVS）+ 淋巴结 WSI（396张）
- 手术报告（英译 .txt）+ 结构化病理/临床数据（JSON）
- GeoJSON 肿瘤标注

**四步诊疗推理链**：
```
Step1: 临床分期 + NCCN路径 → 初始治疗决策（STAGING_AND_TREATMENT_DECISION）
Step2: 手术报告 → 大体病理（SURGERY_GROSS_PATHOLOGY）
Step3: WSI图像 → 微观病理更新（WSI_MICROSCOPIC_CONFIRMATION）
Step4: 汇总 → 辅助治疗决策（ADJUVANT_TREATMENT_DECISION）
```

**两种评分模式**：
- **AR Score**（级联传播）：Step N 使用模型自身的 Step N-1 输出
- **IND Score**（注入GT）：每步使用 GT 作为上下文，独立评分

## 目录结构速查

```
CanBenchmarker/
├── data_processing/   # PHASE 0：数据处理脚本（不依赖 Hancock 也可验证逻辑）
├── evaluation/        # PHASE 1：评测引擎（完全不需要数据）
├── tests/             # 单元测试（pytest，完全不需要数据）
├── scripts/           # 辅助脚本（上传/部署）
├── website/           # PHASE 2：公开网站（Next.js + FastAPI）
├── dataset/           # 生成的评测数据（由他人运行后产生，gitignored）
└── expert_review/     # 待专家审核文件（由他人运行后产生，gitignored）
```

## 关键规则（编写代码时必须遵守）

### NCCN 路径（`data_processing/nccn_router.py`）
- 规则严格来自 `hnc-benchmark-context-v5.md` 第6节，禁止自行修改
- 无推荐等级的节点（OR-2、OR-3、ORPHPV-1等）`recommendation_category` 返回 `null`

### 辅助治疗决策（`data_processing/adjuvant_router.py`）
- 规则严格来自 `hnc-benchmark-context-v5.md` 第7节
- 高危特征：perinodal_invasion=yes 或 R1/margin<0.1cm → 1类同步放化疗

### 评分体系（`evaluation/structured_scorer.py`）
- 权重：Step1=25%, Step2=20%, Step3=30%, Step4=25%
- 每步：60%×结构化字段 + 40%×LLM-Judge
- 安全惩罚（CSS）独立报告，见 `evaluation/safety_checker.py`

### 特殊患者处理
- **531号患者**：口咽癌但 p16 未测试，建议剔除（`config.yaml: skip_patient_531: true`）
- **淋巴结 WSI 缺失**：pN0 → `not_applicable`；pN+ 缺失 → `Cannot Determine`
- **非手术患者**（`is_non_surgical: true`）：Step1 后直接跳 Step4

## 开发优先级

```
立即可开始（无需数据）：
  data_processing/nccn_router.py         + tests/test_nccn_router.py
  data_processing/adjuvant_router.py     + tests/test_adjuvant_router.py
  evaluation/（全部）                    + tests/test_structured_scorer.py
  data_processing/parse_hancock.py（mock模式）

需等数据（他人运行）：
  真实 Hancock 数据解析和 WSI 提取
  Case JSON 生成和专家标注
```

## 当前进展

- [x] 项目骨架搭建（目录结构 + 所有文件签名）
- [ ] NCCN 路径规则引擎实现
- [ ] 辅助治疗决策引擎实现
- [ ] 评测引擎实现
- [ ] 网站开发
