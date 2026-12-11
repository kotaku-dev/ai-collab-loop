# AGENTS.md

## 这个仓库是什么

三个**流程技能**（Agent Skills 格式），给长期和 AI 协作的人用。
不是提示词模板，是"动手前 / 下结论前 / 交出去之前"的检查约束。

## 结构

```
skills/<name>/SKILL.md     # 每个技能一个文件夹，frontmatter 有 name + description
sanitize_check.py          # 发布前脱敏闸，改动后必跑
docs/why.md                # 每条判据对应的真实踩坑（脱敏）
```

## 改动的规矩

1. **改判据要说明"哪次失败导致的"**——不接受"这样更好"这种理由。
2. **新增技能前先问：能不能并进现有四个？** 技能数量一多就没人读。
   **正文总量红线 1,500 行**（`skills/` + `docs/` + `examples/` 的 .md）。超了先删再加——
   这条是二值的，能直接 `wc -l` 量；「价值在短」不是二值的，量不了就不会被执行。
3. **改动后跑 `python sanitize_check.py`**，命中即不许提交。
4. **`description` 写成触发条件**（"当……时使用"），不是功能描述——Agent 按描述匹配。

## 不要做的事

- 不要加 CI、不要加自动化流水线。周更手动的成本比维护流水线低。
- 不要把业务数字写进示例。反例一律抽象化（"某店铺"而不是真实店名）。
- 不要为了"看起来完整"加章节。**这几份的价值在短**——「短」要能量得出来才守得住，见上面第 2 条的 1,500 行红线。

## 仓库定位（改描述/标签前先读这里）

这一段是**检索设计的唯一出处**。改 GitHub 上的 Description 或 Topics 之前，先看这里，别随手改关键词。

**仓库名**：`ai-collab-loop`（2026-12-11 由 `agent-workflow-discipline` 改来——原名讲「纪律」，
> 而它现在讲的是「一条回路」。旧 URL 由 GitHub 永久重定向，不会断）。
> ⚠ **仓库首页的标题是仓库名，不是 README 的第一个 H1**——GitHub 会把 README 的首个 H1 吃掉、
> 用仓库名顶替。2026-12-11 实测：改了 README 的 H1 想换标题，刷新后首页纹丝不动。
> **要改首页标题，只能改仓库名**（改名会改 URL，GitHub 自动重定向，原有链接不会断）。

**Description（GitHub 仓库描述，2026-11-16 定）**

> 一套长期和 AI 协作的回路：开局 → 闸门 → 执行 → 复核 → 落库 → 收工。一间样板间——四段有现成技能，两段故意留空（和工具链绑死）。附「我们放弃过什么」。Agent Skills: pre-action gate / second opinion / context handoff / script guardrails.

**Topics**

```
claude-skills, agent-skills, ai-skills, llm-tools, agents-md,
workflow, methodology, human-in-the-loop, context-management,
knowledge-management, agent-workflow, decision-making
```
> 2026-12-11 实际写进 GitHub 的是上面 12 个（补 3 个：knowledge-management / agent-workflow / decision-making）。
> **这一段和线上不一致就是漂移**——改完两边都要对一遍，别只改这里。

**为什么这么定**
- 前 12 个字说清**给谁**（长期和 AI 协作的人），不是"给所有人"
- 三个动作**具体**（四问 / 复核 / 交接），不用"提升协作效率"这类空话
- 末句是**结果**（少返工、少丢状态）——这是搜索的人真正的痛点
- 补英文关键词，因为 **Agent 检索几乎全用英文**，而 GitHub 对英文词权重更高

**一致性要求**：仓库名 / Description / Topics 三处要落在同一组关键词上。
搜 `pre-action gate` 或 `agent-skills` 都应落到这里——**一致性本身就是检索信号**。
