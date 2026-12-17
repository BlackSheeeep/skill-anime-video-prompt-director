# anime-video-prompt-director

AI 视频提示词导演总控 Skill（深度融合 **2D 手绘剧场版动漫实战**、**《导演助理》空间连续性台账与接触点审计**，以及 **MiniMax-H3《文武双全 v2》工程参数法则**）。

## 核心心法
1. **镜头感第一**：先想清脑中这一秒的机位、景别、运镜、表演与动作，再翻译成模型可执行的可见画面，拒绝空泛形容词。
2. **高密度一致性 + 零逻辑冲突**：空间站位、地标背景、角色特征与道具绑定尽可能详细，同时通过五维逻辑与机械审计消除空间、时间、一致性上的自相矛盾。
3. **Grill-Me 主动导演追问**：彻底告别“让人自己硬想提示词”的痛苦——AI 主动排查草稿漏洞，用带推荐画面方案的 1–4 道选择题引导用户轻松拍板。
4. **100% 纯正向描写**：彻底剔除否定词与违禁词污染，只描述画面里“有什么”。

## 目录结构
- `SKILL.md` — 总控心法、五条铁律与四步创作自检工作流
- `references/prompt-audit-rubric.md` — AI 五维机械与逻辑自检清单（禁词/空间/时间/一致性/镜头感）
- `references/spatial-continuity-checklist.md` — 世界平面图、三套方向、切点交接、接触点审计、武器实体锁与四大视觉档位隔离
- `references/anime-2d-combat-directing.md` — 2D 剧场版动漫去 Live2D 化、漫画草稿张力、高速打击与视角速查库
- `references/production-workflow-h3-happywan.md` — HappyWan 与 MiniMax-H3《文武双全 v2》工程参数、0ms 偏移精剪配音与本地 1080P 超分流水线
- `scripts/lint_video_prompt.py` — 提示词提交前机械预检脚本（自动排查违禁词、否定词反向激活、图号错配、缺失特征锚与空洞词）

## 快速预检示例
```bash
python scripts/lint_video_prompt.py your_prompt.txt --tier 2d --refs 3 --duration 3 --anchors "白紫双龙翼,双弯白龙角"
```
