# GEMINI_NEXT.md：第三轮，回填同步项 + G5 绿宝石城取证（执行者：gemini-neon）

> **如果你是新会话、不记得之前的工作**：请依次读：
> 1. `work/research/GEMINI_MEMORY.md`（你自己的记忆文件）
> 2. `work/docs/gemini_tasks/01_G1-G4.md`（第一轮任务书，**第 0 节铁律继续有效**：可写目录、禁改目录、不编造、不生成图片）
> 3. `work/docs/gemini_tasks/02_R1-G4.md`（第二轮任务书，**G4 的 5 条额外要求继续有效**）
> 4. `work/research/GEMINI_REPORT.md`（你的交付报告）
> 5. `SPEC.md` 第 0–2 节和第 10 节，最后读本文件。
>
> **第二轮审核结论：R1 五项修正 + G4 闪光平原取证包全部通过，零越界。** 审核方特别肯定了 R1-4：你用 4 倍像素比对推翻了审核方自己对 `c/2036` 的判断，诚实地降为“低置信近邻”。**请保持这种做法：证据优先，不迎合任何人的判断。**

---

## S 同步项（先做，量很小）

| # | 文件 | 要做什么 |
|---|---|---|
| S1 | `work/research/闪光镇/asset_match/missing.tsv` 第 6 行、`candidates.tsv` | G4 发现原包 `work/assets/csys/mm2.dat.png` 就是 `引导员.清青` 的半身立绘。把这一条从 missing 移进 candidates（附对比图 `compare/引导员_清青_立绘.png`，置信度按你自己复核的结果填） |
| S2 | `work/research/闪光镇/` 下的 `npc_roster.tsv`、`H3_待核清单.md`（H3-09）、`candidates.tsv`/`missing.tsv`、`dialogue.tsv` 等所有出现 `□师.罗伯特` 的地方 | 改成 `牧师.罗伯特`，注明依据（闪光平原的帧路径），H3-09 标为“已闭环” |
| S3 | `work/research/GEMINI_REPORT.md` 第 1 节总表 | 更新成最新数字（例如闪光镇对话 173/173 已确认），旧数字不要留在总表里 |
| S4 | `work/research/闪光平原/dialogue.tsv` 第 348 行 | `桃子........` 原帧是 8 个句点，TSV 里写成了 12 个。改正，并全文件检查一遍省略号和句点的个数是否照原帧记录 |

---

## G5 绿宝石城取证包（S 项做完后开始）

- 输入：`视频/诺基亚JAVA网游口袋精灵之英雄大陆（主线任务绿宝石城篇） [BV1oD4y1U7Q5].mp4`，对照 `视频解析笔记/视频分析_主线任务绿宝石城篇_BV1oD4y1U7Q5.md`（只读）。
- 产出：放在 `work/research/绿宝石城/`。**文件结构与闪光平原完全一致**（G2 的 9 个文件 + `asset_match/` + `diff_vs_existing_note.md`）。
- 要求：
  1. 第二轮 G4 的 5 条额外要求全部照做：代表帧必须能看到所引用的内容；头顶标记放大 4 倍判读；看不清的字用 `□` 占位；地图边缘竖排地标单独记录；G3 部分先逐个排查全部 205 个精灵再判缺失。
  2. **跨篇章复用**：已经在闪光镇、闪光平原出现过的 NPC、地图、素材，在 roster 和 candidates 里加一列 `首次出现`，填上首次出现的篇章和文件行号，不用重复做对比图。
  3. **跨篇章回填**：如果在绿宝石城发现了能闭环前两篇【待核】项或缺失素材的证据，写进 `diff_vs_existing_note.md` 的“跨篇章回填”一节，并直接修正前两篇对应的文件（每一处修改都要写依据帧）。
  4. 视频长约 698MB，比前两段都长。**额度不够时可以分段交付**：先完成前半段（以视频分析笔记的章节为界），在报告里写清楚做到哪个时间点，下一轮接着做。分段交付是允许的，凑数或省略不允许。
- 自检：随机抽 10 条台词、10 个 NPC 头顶标记回原帧复核，结果写在对应文件末尾。

---

## 交付

1. 在 `work/research/GEMINI_REPORT.md` 新增“第三轮”一节：S1–S4 逐条说明改了哪些文件；写明 G5 的产物路径、数量统计，以及跨篇章回填清单。
2. 更新 `work/research/GEMINI_MEMORY.md`。
3. 不要改 `PROGRESS.md`、`CODEX_NEXT.md`、`SPEC.md`、`CLAUDE_MEMORY.md`、`AUDITOR_MEMORY.md`，也不要碰 `work/server/`、`work/build/`、`work/data/` 等 Codex 的目录。
4. 做完后停下，等待审核。
