# HNC-Benchmark 网站部署指南

本文档说明如何在本地或服务器上部署 HNC-Benchmark 公开网站。

## 技术栈

- 前端：Next.js + Tailwind CSS（支持静态导出，可本地部署）
- 后端：FastAPI（Python）
- 数据库：SQLite（排行榜和结果存储）
- 容器：Docker + docker-compose（一键部署）

## 一键本地部署

```bash
cd website
docker-compose up -d
```

访问 http://localhost:3000 查看网站。

## 页面结构

| 路径 | 说明 |
|------|------|
| `/` | 主页：项目介绍、方法论、论文链接 |
| `/leaderboard` | 排行榜：模型名\|总分\|Step1~4\|CSS\|AR/IND\|日期 |
| `/dataset` | 数据集介绍：统计信息、字段说明、访问申请 |
| `/docs` | 评测方法：四步流程、评分规则、JSON Schema |
| `/submit` | 提交评测请求 |

## 开发说明

待实现（PHASE 2）。
