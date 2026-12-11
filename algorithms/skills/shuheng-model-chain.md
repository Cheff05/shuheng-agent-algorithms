---
name: shuheng-model-chain
description: 枢衡殿模型链沿革与渠道考据（2026-12-12 起按需 read；现行链唯一权威源 = AGENTS 规则 18 + SOUL 第九节）
---

# 模型链沿革与渠道考据

现行链与轮换规则只认两处：`AGENTS.md` 规则 18 + `SOUL.md` 第九节。本文件只放历史与渠道背景，按需阅读，不进每轮上下文。

## 沿革（倒序）

- **2026-12-12**：心跳改 12h 一次、钉 `ikun-gpt/gpt-6.1-terra`（官家拍板，理由：心跳占总消耗 60-80%，12-11 实测每次 37-43k 输入只回 19-138 token 的空话）；工具面 deny `computer`/`github_publish`；长对话 ~148k token 触发自动摘要（`compaction.reserveTokens=900000` 写在 `agents/shuheng/agent/settings.json`）；技能注入 88→33 白名单。
- **2026-12-11**：主力切 `uu/gemini-4-hydrogen`。原因：ikun 号池不稳经常整段无法用 Gemini 系列；uu 稳定、计费贵一两毛可接受。ikun 氢退为替补1。AMD 层由 `Gemma-4-31B-IT` 换 `Qwen4-35B-A3B`；`qianwen/qwen3.8-flash` 因欠费全系统移除。同日完成 uuapi/ikun 双中转审计（证据 `~/.openclaw/work/uuapi-audit/`、`ikun-audit/`）。
- **2026-12-09**：ikun 上游 3.8-flash 下架，主力全面切 ikun 氢；`ikun-r2`（同源别名，仅 3.8 一模型）退役。
- **2026-12-08**：降级2 定案 terra（官家指定 gemma 排 terra 之后）；同日发现 Clash 代理掐 ikun（5 秒 ECONNRESET），proxy 全局开关与渠道直连的取舍持续存在。
- **2026-12-02 ~ 12-07**：降级2 曾为 `aisj/gemini-3.8-flash`（同模型但无扩展思考），后换 grok 三档（可手动选，已退出自动链）。

## 渠道考据

- **uuapi.io**：分组实测 4 模型（hydrogen/carbon/neon/3.5-flash-lite，无 3.8）。后端疑 Claude 家族扮 Gemini（OpenAI 形 tool_call id 带 `toolu_` 前缀）；工具调用余额充足时全通、**低余额时 native 工具声明会被静默丢弃**；缓存计数是分销器记账（恒定 ~70% 折扣，345-token 短 prompt 也报"命中"），**别当省钱依据**；站内无账单接口。直连与 Clash 双通。key 体量小（审计实测一次全量审计 ≈ 32 万 token）。
- **ikun（api.ikuncode.ai）**：真 Gemini 渠道（`call_` id、thoughtSignature、billing_usage 泄漏 gemini_chat）。目录列 carbon 但 404 不可用。号池不稳是主诉。直连可达、**Clash 7897 秒败**——ikun 流量必须绕开 Clash（proxy.proxyUrl 全局配置对它是风险点）。缓存计数同为分销器记账。
- **google 官方**：baseUrl generativelanguage.googleapis.com，需走 Clash（本机直连超时）。Clash 节点状态波动大（见 Clash profile 备注）。
- **amd-gemma**：developer.amd.com.cn（必须 .com.cn），免费、无扩展思考、effort 参数被接受但无效。Qwen4-35B-A3B 实测 1s 响应、工具正常。
- **qianwen**：欠费停用中。provider 其余模型保留未删。

## 计费与缓存事实（2026-12-11 审计）

- 12 天计费输入 1203 万 token / 690 次，输出仅 39.5 万——**输入占 95%+，省钱只能省输入**。
- OpenClaw 的缓存资格正则只认 `gemini-2.5/3` 前缀 → **gemini-4 系永远拿不到网关缓存读与 contextPruning**（源码级缺口，上游待修）。
- 每轮固定成本大头：系统提示（工作区文档 + 技能块 + 工具描述 + 延迟工具目录）+ 未摘要历史。裁技能、deny 工具、摘要提前是仅有的三个安全杠杆。
