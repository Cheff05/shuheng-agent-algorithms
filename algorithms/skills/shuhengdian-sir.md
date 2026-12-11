# shuhengdian-sir — 枢衡殿 · 系统优化 / SIR 全流程


> **现行数据源声明（v6·2026-11-12 绕 OpenClaw 转）**：本规程正文若引用 `Desktop\shuhengdian`（3-数据/2-工具）、`shuhengdian.db`、`db_query.py`、 `pull_all.json`、`01-刷新知识库.bat`、`sync_v2`/GitHub `Cheff05/shuhengdian-sync`、 COS localfirst、手机端 Persona —— 一律视为【历史只读冷备】，不再当活主源。 **活主源 = OpenClaw 原生**：`memory/*.md`（事件/主题记忆，agent 自写自读）+ `data/档案.md`（实体锚定，现状以此为准）+ `data/sessions_index.jsonl` /  `knowledge/手机会话库_最近50.md`（会话双向读）+ `memory/.dreams/session-corpus/`（近窗语料）。 记忆编排仍由本机 Ollama 协助（`qwen3.5:4b` 记忆裁判 + `bge-m3` 向量），为省云 token。

## When
官家说「优化系统」「跑 SIR」「全库维护」「反哺」「调参」「跑诊断」时触发。

## 核心路径
- 工具目录：`C:\Users\Elysia\Desktop\shuhengdian\2-工具\`
- 数据目录：`C:\Users\Elysia\Desktop\shuhengdian\3-数据\`
- OpenClaw 工作区：`C:\Users\Elysia\.openclaw\workspace-shuheng\`

## 可执行命令
> **v6 定位（绕 OpenClaw 转）**：下面 db_maintain / sir_weekly / sir_tune / datasette 维护的是**旧桌面 SQLite 冷备库**（3-数据\shuhengdian.db，已停更），仅作历史维护；**活系统 = OpenClaw 原生记忆**（memory/*.md + 档案.md + sessions_index + 近窗语料），维护活系统走 OpenClaw 自身 + 本地 Ollama。`sync_v2.py push` / `pc_pull_full.py`（GitHub 总线）**已停用**，不再执行。

### 全库维护 + 人格提案（Gemini）
```cmd
py C:\Users\Elysia\Desktop\shuhengdian\2-工具\db_maintain.py
```

### SIR 周循环（7 步全流程，~20 分钟）
```cmd
py C:\Users\Elysia\Desktop\shuhengdian\2-工具\sir_weekly.py
```

### 拉手机诊断信号
```cmd
py C:\Users\Elysia\Desktop\shuhengdian\2-工具\sir_fetch_phone_diag.py
```

### 调参 apply / observe / status
```cmd
py C:\Users\Elysia\Desktop\shuhengdian\2-工具\sir_tune.py apply
py C:\Users\Elysia\Desktop\shuhengdian\2-工具\sir_tune.py observe
py C:\Users\Elysia\Desktop\shuhengdian\2-工具\sir_tune.py status
```

### OpenClaw 会话回流 PC 库
```cmd
py C:\Users\Elysia\Desktop\shuhengdian\2-工具\openclaw_push.py
```

### PC 数据推 GitHub（增量）【已停用·冷备】
```cmd
py C:\Users\Elysia\Desktop\shuhengdian\2-工具\sync_v2.py push
```

### 拉 GitHub → PC 库【已停用·冷备】
```cmd
py C:\Users\Elysia\Desktop\shuhengdian\2-工具\pc_pull_full.py
```

### PC 检索（本地 Ollama qwen3.5:4b 精排；候选池活源已切 OpenClaw 原生，此脚本读旧库为冷备）
```cmd
py C:\Users\Elysia\Desktop\shuhengdian\2-工具\pc_recall.py <关键词> --rerank
```

### 控制台（Datasette + 枢衡殿插件）
```cmd
py -m datasette "C:\Users\Elysia\Desktop\shuhengdian\3-数据\shuhengdian.db" --port 8899
```

### PC 思考日志
```cmd
py C:\Users\Elysia\Desktop\shuhengdian\2-工具\oc_thinklog.py --tail 5
```

## 铁律
- 改调参必须走 `sir_tune.py`（白名单 + 限幅 + 48h 观察 + 恶化自动回滚），绝不手改参数文件
- `db_maintain.py` 产出的提案停在 `maintain_proposals.jsonl`，需官家点头后才写入 SOUL.md / AGENTS.md
- `sync_v2.py push`（已停用·冷备）历史上是增量推（ts>lastPushTs），幂等；现不再走 GitHub 总线
- Ollama 离线时 `pc_recall.py --rerank` 自动 fail-safe 跳过精排（不阻断）

## openclaw_push.py 排障（OpenClaw 转录 schema 变更时必查）

`openclaw_push.py` 从 OpenClaw 本地 `transcript_events` 表拉消息。
OpenClaw 升级后若消息灌入数突然为 0 或大幅减少，**优先怀疑转录事件 JSON 结构变了**（历史上 role/content 曾从顶层移到嵌套 `message` 对象下）。

排障步骤：
1. 直接跑 `py openclaw_push.py`，看输出的「灌 N 条消息」，N 是否合理（应约等于 PC 端全部会话累计消息数）
2. 若 N 异常小，读 `C:\Users\Elysia\.openclaw\agents\shuheng\agent\openclaw-agent.sqlite` 的 `transcript_events` 表一条事件，人工确认 `role`/`content` 到底在 JSON 顶层还是嵌套在 `message` 里
3. 对照 `openclaw_push.py` 里 `read_oc_messages()` 的解析逻辑，必要时按实际结构修补（参考已有修复：`role = j.get('role') or m_obj.get('role')`，`content` 从 `message.content` 读取）
