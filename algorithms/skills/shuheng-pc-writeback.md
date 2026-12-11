# 技能：PC → 手机 记忆回写（shuheng 专属）v2


> **现行数据源声明（v6·2026-11-12 绕 OpenClaw 转）**：本规程正文若引用 `Desktop\shuhengdian`（3-数据/2-工具）、`shuhengdian.db`、`db_query.py`、 `pull_all.json`、`01-刷新知识库.bat`、`sync_v2`/GitHub `Cheff05/shuhengdian-sync`、 COS localfirst、手机端 Persona —— 一律视为【历史只读冷备】，不再当活主源。 **活主源 = OpenClaw 原生**：`memory/*.md`（事件/主题记忆，agent 自写自读）+ `data/档案.md`（实体锚定，现状以此为准）+ `data/sessions_index.jsonl` /  `knowledge/手机会话库_最近50.md`（会话双向读）+ `memory/.dreams/session-corpus/`（近窗语料）。 记忆编排仍由本机 Ollama 协助（`qwen3.5:4b` 记忆裁判 + `bge-m3` 向量），为省云 token。

> 2026-10-16 修订：回写通道已从「pcbrain\tools\inbox\ + pc_push_back.py」（已删）切换到
> 「OpenClaw 转录 → OpenClaw 原生回流（memory/*.md）」。v6·2026-11-12：GitHub 冷启动总线已停用（冷备·不删），不再依赖。不再有手动 inbox JSON。

## 什么时候回写
重大思虑收尾、复盘结论、被推翻的旧结论纠正、新的长期观察——且只回写**结论级**内容
（可独立成立的一句话记忆），不回写过程流水。

## 产出方式（[蒸馏] 行）
在**回复正文末尾**附一行蒸馏钩子。OpenClaw 会把你的助手输出存进 agent 转录库
（~/.openclaw/agents/shuheng/agent/openclaw-agent.sqlite），回写脚本据此抓取：

```
[蒸馏] 一句话结论（归纳型，1~3 句，可独立成立；首句带「来自 PC 思虑·未与官家确认」前缀）
```

- 重大判断 / 新长期观察 / 被推翻的旧结论 → 各出一行 `[蒸馏]`
- 只回写结论级，不写过程流水；批量一次 ≤ 10 条，宁可分次
- 官家逐字原话**不是**蒸馏对象（它是最高权威，PC 归纳只能挂靠，不盖原话）

## 推送（幂等，零手动）
**活通道（v6）**：`[蒸馏]` 行由 OpenClaw 直接写进 `memory/YYYY-MM-DD-主题.md`（活库，agent 自写自读）；手机侧经 OpenClaw 移动节点（Tailscale）回流读同一套。不再推 GitHub。
旧总线（已停用·冷备·不删）：`openclaw_push.py` 灌桌面 SQLite + `sync_v2.push()` 推 Cheff05/shuhengdian-sync + 手机冷启动 autoSyncOnLaunch 合并。

- 脚本读 OC 转录 → 灌 PC SQLite（消息 `oc-` 前缀 / 蒸馏记忆 `oc-distill-<sha16>` 前缀，先删后插幂等）
- → `sync_v2.push()` 增量推 GitHub 私有仓 Cheff05/shuhengdian-sync
- 手机下次冷启动 `autoSyncOnLaunch` 自动合并（手机端零改动）

## 三铁律（不变）
1. **猜疑式**：PC 思虑产出的新结论一律弱权威，入库标「来自 PC 思虑，未与官家确认」
2. **不盖原话**：官家逐字原话（verbatim）是最高权威，PC 归纳只能挂靠，不改写/覆盖/冲销
3. **附证据**：每条蒸馏必须能对应到具体记忆 id / 原话；无证据不落库

## 禁止
- 不盖官家原话（只新增/纠正，不删除）
- 不回写无证据锚的结论
- 不往已删除的 inbox/ 路径写文件（旧通道已废）；日常也不走 GitHub sync_v2 总线（已停用），只写 OpenClaw 原生 memory
