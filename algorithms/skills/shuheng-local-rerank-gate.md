# 技能：本地 7B 检索守门 + 回弹循环 + token 记账（shuheng PC 端·v2，2026-11-06）


> **现行数据源声明（v6·2026-11-12 绕 OpenClaw 转）**：本规程正文若引用 `Desktop\shuhengdian`（3-数据/2-工具）、`shuhengdian.db`、`db_query.py`、 `pull_all.json`、`01-刷新知识库.bat`、`sync_v2`/GitHub `Cheff05/shuhengdian-sync`、 COS localfirst、手机端 Persona —— 一律视为【历史只读冷备】，不再当活主源。 **活主源 = OpenClaw 原生**：`memory/*.md`（事件/主题记忆，agent 自写自读）+ `data/档案.md`（实体锚定，现状以此为准）+ `data/sessions_index.jsonl` /  `knowledge/手机会话库_最近50.md`（会话双向读）+ `memory/.dreams/session-corpus/`（近窗语料）。 记忆编排仍由本机 Ollama 协助（`qwen3.5:4b` 记忆裁判 + `bge-m3` 向量），为省云 token。

> 目标：把"喂给云端的 token"从 5-8 万/次砍到 1-2 万，质量不降反升，压力摊到本地电脑。
> 全量库（SQLite + 向量 + 专名别名表）**永不删除**，守门只"少喂"不"压缩"。
> 依赖本地 Ollama：`memory.search.provider=ollama`（bge-m3 向量）+ `qwen3.5:4b` 精排。

## 适用前提（先确认本地还活着，再走守门）
1. Ollama 在线 `http://127.0.0.1:11434`，且已加载 `qwen3.5:4b` + `bge-m3`
2. 活索材走 OpenClaw 原生（memory/*.md + 档案.md + sessions_index + 近窗语料）；`pc_local_rerank.py`（qwen3.5:4b 精排算子）在 2-工具（其读旧库行为为冷备）
3. 旧全量库 `3-数据\shuhengdian.db` 已停更（历史冷备，不再当活源）
- 任一不成立 → **回退到"全量直通"**（不做守门），绝不因为本地挂了就把该喂的记忆漏掉。

## 三种模式，按事务级别切

| 模式 | 什么时候用 | 喂云什么 |
|---|---|---|
| **守门精排**（默认·日常） | 普通问答、查事实、快速核对 | OpenClaw 原生候选（memory/*.md + 档案.md + 近窗语料）~30 条 → `pc_local_rerank`（qwen3.5:4b）精排 → **top-8 条**喂云 |
| **全量直通**（重大事务） | 复盘 / 战略 / 时间线 / 多线交叉 / 官家明说"这次全量喂" | OpenClaw 原生全量读入（memory/档案/会话索引/近窗语料），**全量灌入**（对齐 AGENTS 铁律1；旧 pc_recall --expand 读桌面 SQLite 为冷备） |
| **回弹补查**（兜底） | 守门后我出口自检发现"这条被筛掉了但我这条回复其实需要" | 换词/换时间窗/换实体再查，命中则补进回复；**同一关键词三轮查空 → 认输**，不空转 |

## Step0 索材时套用（挂在 AGENTS Step0）

```
辨题（这一步先定模式）：
  重大事务（复盘/战略/时间线/多线交叉）？→ 全量直通，跳过守门
  否则 → 守门精排

守门精排执行：
  ① 拉候选池 ~30 条：OpenClaw 原生 read（memory/*.md + 档案.md + 近窗语料）为主（旧 pc_recall.py 读桌面 SQLite 为冷备）
  ② py ...pc_local_rerank.py "<问句>" 8   # 7B 精排取 top-8（失败自动回退原序，绝不阻断）
  ③ 只把 top-8 喂云；被筛掉的留在全量库，不删
  ④ 出口自检：本轮回复用到的每条记忆/日期/人名，
       - 在 top-8 里 → 正常引用
       - 不在（被守门筛掉但这条回复需要）→ 走【回弹补查】，不许硬答

回弹补查执行：
  ⑤ 触发条件：自检发现缺口
  ⑥ 每次回弹必须换词/换时间窗/换实体（禁止同词反复撞）
  ⑦ 同一关键词三轮查空 → 明说"这条库里没检索到、不敢脑补"，停下（第七铁律）
  ⑧ 回复里挂一行标记：→ 回弹补查：<词>（查回来了 / 三轮空·认输）

全量直通执行（重大事务 / 官家要求）：
  ⑨ 全量直通：OpenClaw 原生全量读入（memory/档案/会话索引/近窗语料）（旧 pc_recall --expand 为冷备）
  ⑩ 12h 跨会话 messages 直注 + 专名别名表展开，全量灌入，不精排
  ⑪ 出口自检仍照做，但不因"全量"免除回弹

记账（AGENTS Step0+，v5.1 接入，每轮索材后必做）：
  ⑫ 守门精排 → py ...token_meter.py record --candidates <候选池条数> --fed <实际喂云条数> --mode gate
     全量直通 → py ...token_meter.py record --candidates <全量条数> --fed <全量条数> --mode full
  ⑬ 记账是后台动作，不在回复里展示；官家问"省了多少"→ 跑 token_meter.py daily/savings 报真数
     账本没有流水就明说"还没攒够"，绝不编百分比（对齐检索诚实契约）
```

## 重复脏活转本地（0 token，治烧钱）
- 批量预检索、摘要初稿、格式清洗、向量重排 → 走本地 7B（Ollama 直连 / `node_inference`）
- 云端 Gemini 只留：判断、思虑、起草、重大事务

## 安全阀（防死循环烧钱，官家 2026-11-04 定夺）
- "不限次数循环"落地为：**触发式回弹 + 三轮空认输**，不是无人值守自动空转
- 每次回弹必带增量（换词/换窗/换实体），禁止拿同一个词反复撞

## 回滚
- 配置：还原 `openclaw.json.bak-20261104-1750`（TTL 5m）
- 流程：本文档可整篇删，AGENTS Step0 那句引用 + Step0+ 记账段一并去掉；token_meter 账本留档不删（历史流水有价值）

## 备注
- 本文件是官家 2026-11-04 亲自定案的落地规程，非自动推导；调参（top-K 数、三轮阈值）改动前照 sir_tune 白名单走，勿手改
