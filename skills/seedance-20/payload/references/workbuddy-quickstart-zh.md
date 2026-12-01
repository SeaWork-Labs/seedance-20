# Seedance 2.0 中文快速入口（SeaWork 适配）

本文件是 `seedance-20` 的中文索引层，不替代根 `SKILL.md` 的 gates 与 Load Map。
先按本文件判断该走哪条路线，再用文件读取工具打开对应的 `skills/*/SKILL.md`
或 `references/*.md` 原文执行。以根 `SKILL.md` 与其引用的原文为准，本文件只做翻译与工具映射。

## 一、这个技能做什么、不做什么

把「一个想法 / 一堆参考素材 / 一段已接受的片段 / 一次失败结果」编译成
**有导演意图、可被模型执行的 Seedance 2.0 视频 prompt**，并附带可核对的镜头表。

不生成视频、不调用付费接口、不登录账号、不上传素材。
`Prompt preparation does not authorize paid generation.`
`Your video provider handles generation and its costs.`
仓库静态检查通过 ≠ 渲染质量结论；首页七个样例 clip 当前均为 `not rendered yet` slate，
不得作为效果证明。

## 二、按手里的东西选工作流

| 手里有什么 | 要补充什么 | 加载 | 交付 |
|---|---|---|---|
| 模糊想法 | 动作、感受、交付格式；可要求几个不同方向 | `skills/seedance-interview.md` 或 `skills/seedance-interview-short.md` | brief + 初稿，或一个阻断性问题 |
| 已经想清楚这场戏 | 想保留的约束 | `skills/seedance-prompt.md` | production-ready prompt + shot table |
| 要短、要狠 | 字数上限 | `skills/seedance-prompt-short.md` | 30–100 词压缩 prompt |
| 长故事 / 系列短片 | 完整结局 | `skills/seedance-sequence.md`、`references/sequence-project-state.md`、`references/prompt-compiler.md` | story spine、continuity bible、sequence map、Clip 01 contract 与 prompt |
| 已有片段要续写 | 生成片段或末帧、观察到的真实结尾、下一个动作 | `skills/seedance-continuation.md`、`references/continuation-handoff.md` | 基于 accepted footage 的 Clip 02 |
| 图片 / 视频 / 音频参考 | 实际文件 + 每个文件该控制什么 | `references/reference-workflow.md`、`references/reference-transfer-contract.md` | role map：每个素材负责什么、什么不许迁移 |
| 首帧 + 尾帧 | 两张端点的锁定信息 | `references/first-last-frame-guide.md` | 带 endpoint locks 的连续转场 |
| 生成结果 80% 对 | 保留点、剩余 revision budget | `references/retake-protocol.md` | triage verdict + one-variable retake |
| 崩了 / 很难看 | 失败要求、原始 prompt | `skills/seedance-troubleshoot.md` | 根因诊断 + 修复后的 prompt |
| 涉及真人、品牌、角色 | 创意上必须保住的功能 | `skills/seedance-copyright.md` / `skills/seedance-filter.md` | 保留戏眼的 safer rewrite |
| 客户 / 广告 / 交付 | 交付对象需要什么 | `references/pro-filmmaking-standards.md` | production object + 适配 prompt |
| API / 价格 / 模型 ID | 使用平台 | `skills/seedance-pipeline.md`、`references/api-workflow.md`、`references/api-status.md` | 带 `last_verified` 的核实清单，并提示实时复核 |
| 中文 / 日 / 韩 / 俄 / 西 | 目标语言 | `references/multilingual-community-examples.md` + 对应 `skills/seedance-vocab-*/SKILL.md` | 原生语言 prompt，标记逐字保留 |

## 三、第一支 prompt（教学样例，未渲染）

用户说法：

```text
用 seedance-20。一个人在工作台前折完一把纸扇。安静，一个固定镜头，不要音乐。只给 prompt。
```

一种可能草稿：

```text
Locked tabletop shot. Two hands
finish the last fold of a paper
fan and let go. The fan settles
on the wood. Hold still for one
beat. Warm desk-lamp light;
dry paper rustle and room tone.
No music.
```

四个必检点：一个可见动作、明确的终点、固定机位、显式的声音选择。
时长与画幅由 provider 控制台决定时，不写进 prompt。

## 四、15 秒短剧骨架

- 镜头二之前必须把前提说清或看清（premise by shot two）。
- 四到五个镜头按 coverage 剪：wide / face / insert / reaction / hold。
- 反应镜头或插入镜头按半个 beat 计；`Stretch` 阈值也因此容易被短打法触发。
- 结构：可辨识的前提 → 反转 → 停在「输的那一方」身上。
- 两人对话时，各自单独占一个说话镜头；不要在同一镜头里塞双人对白。
- 每个 beat 只推进一件事；半拍只承担反应，不承担新信息。

## 五、shot table 先行（多镜头或多人强制）

先写文字 floor plan：空间里有什么地标、人物各站在地标哪一侧、朝向哪边、光从哪来。

再逐镜头一行，字段固定：

| Shot | Camera（相对地标） | In frame / Facing | Eye-line | The one action | Others（其他人的 idle business） | Light | Last frame |
|---|---|---|---|---|---|---|---|
| 01 | 柜台右侧、齐胸高度 | 女主，面向柜台 | 看向店员 | 推门、把湿伞收在身侧 | 店员继续擦柜台、不看她 | 冷白顶光 + 门外雨光 | 她停在柜台前，伞尖滴水 |
| 02 | … | … | … | … | … | … | … |

规则：

- 表格先于 prose，prompt 由表格行「渲染」出来。
- 表格附在 prompt 下方，让付费的人先核对几何关系。
- 任何镜头缺 camera side 或 light 就是空单元格，模型会自己填默认值。
- 把 prompt 写进文件后运行 `python scripts/shot_table_check.py --text path/to/prompt.md`
  做存在性 lint（仅查漏项，不判断创意）。`--text` 收的是文件路径而非文本本身；
  退出码 1 表示有 finding，逐条列出哪个 shot block 缺 camera side 或 light。
- 存在 both-walls 表格，任何规则都不要当绝对律令硬套。

## 六、direct for the model（写成模型能执行的）

- 每个镜头只写一个主动作，其他人物继续过自己的日子（everyone else keeps living）。
- 反应写成「一个情绪 + 一个物理锚点」，不要写一堆内心戏。
- 道具动作写成 hand 做了什么，而不是道具自己动了。
- 每个镜头结尾写一条 lock line，重述光线、人物、站位——模型跨剪辑什么都不会替你记住。
- 别堆 `cinematic / 4k / 电影感 / 高级感`；用机位、光线、表演、声音把意图写出来。
- 交付前跑 `references/moderation-prescreen.md`：分类器拒的是词，不是意图；
   benign 场景里出现武器、伤情、犯罪、未成年人涉险、执法或医疗设定的措辞，
   改成保住戏、去掉触发词，并用一行说明改了什么；违禁内容直接拒绝，不做伪装。

## 七、续写、重拍、参考素材

- 续写绝不靠「把原 prompt 拉长」。Seedance 不一定结束在计划的位置。
- 循环：生成 Clip 01 → 拿回成片或末帧 → 记录**实际发生了什么** → 写 Clip 02 → 重复。
- 项目状态是唯一事实源；clip contract 是当前任务；prompt 只为当前这一镜编译。
- 被拒的片段不进 canon，不能拿来当续写起点；已完成的 beat 不许重播，未来 beat 不许提前漏出。
- 重拍一次只改一个变量，并明确剩余 attempt budget。
- 多个参考素材先做 role map，写明「谁控制身份 / 谁控制运动 / 谁只控制光线」，以及各自不许迁移的东西。
- 精确引用标签跨片段逐字保留，不翻译、不改大小写、不重新编号。

## 八、在 SeaWork 内衔接视频生产（可选，需用户确认）

1. 本技能产出 prompt + shot table，用户确认后再谈渲染。
2. 若改用 SeaWork 内置视频生成工具，须显式说明模型已不是 Seedance 2.0：
   时长、分辨率、参考素材上限、模型 ID 等所有 2.0 数值作废，重新核实。
3. shot table 可直接充当分镜表，供后续 TTS / 字幕 / 合成环节使用；
   每个镜头的 `The one action` 对应一条时间轴条目，`Last frame` 对应下一镜的 continuity 锚点。
4. 需要把片段串成长片时，回到 `skills/seedance-continuation.md`，按真实末帧写下一镜。
5. 任何时候都不要把 slate、教学示例或静态校验结果描述成「已验证的成片效果」。

## 九、常见翻车点

- 把中文需求直接机翻成英文再套模板 → 丢失语气与锁定信息；应直接用目标语言写。
- 多人物场景不给其他人安排 idle business → 模型让人群集体定格或凭空加戏。
- 对白和反转塞进同一镜头 → 前提到镜头三才成立，短剧钩子失效。
- 把 provider 价格、上传限制、模型名当固定事实写进 prompt → 必须先查 `references/api-status.md` 的 `last_verified`，再提示实时复核。
- 未经确认就调用生成、登录或上传 → 越权；先确认 provider、素材、动作、费用上限。

## 十、已知悬空引用

为满足开放平台「解压后 ≤ 3 MB」的限制，31 个上游安装/验证/构建/评测脚本已移除，
`scripts/` 只保留 `shot_table_check.py` 与 `wb_narration_check.py` 两个可运行脚本；
文档与 changelog 里对其他 `scripts/*.py` 的引用一律视为历史记录，不要尝试执行或复原。

全库 1209 处相对链接已核对，悬空的均为上述历史引用或包内本就不存在的文件
（数据示例 `.json` 笔误、未随包提供的设计稿与外部技能包等），
不属于运行时 Load Map；根 `SKILL.md` 的 131 处路由链接全部有效。

## 十一、原创能力层（本包新增）

上面十节是通用方法；这一层是本包自己加的四项能力，负责**中文短剧结构、
交付验收和下游工程交接**，完整说明见 `wb-original-layer.md`。

| 要说的话 | 加载 | 拿到什么 |
|---|---|---|
| 短剧爆点、反转、前两镜立前提 | `../skills/wb-short-drama-hook.md` | 信息差三格、四个原创模板、五镜结构、≤12 字台词 |
| 旁白原文别动、只切分、要字幕 / 配音轴 | `../skills/wb-narration-lock.md` | 分段表 + 逐字回拼校验 |
| 要 JSON、接 TTS / 字幕 / 渲染 | `../skills/wb-production-package.md` | 单一生产包（shots / timing / visual / source / CTA / qc） |
| 能不能交、改一处、还能重拍几次 | `../skills/wb-prompt-scorecard.md` | 七项评分卡 + 单变量重拍单 + 预算护栏 |

配套：`../scripts/wb_narration_check.py`（逐字回拼 + 时间轴校验，退出码 1 即失败）、
`../assets/wb-production-package-template.json`（空模板）、
`wb-production-package-schema.md`（字段契约）。

一条完整链路：钩子模板 → 镜头表 → prompt → 评分卡 → 旁白切分 → 生产包 →
TTS / 字幕 / 分段渲染。第 6 步之前不谈渲染；任何一步缺输入，报出缺哪一项并停下。

五条铁律：旁白逐字不改且回拼必须相等；评分卡只查结构、满分不等于效果已验证；
重拍一次只改一个变量且要有停止条件；生产包默认 `generation_authorized: false`、
费用上限未给写 `unset`；缺字段显式报错，禁止 `TODO` 和硬编码后备。
