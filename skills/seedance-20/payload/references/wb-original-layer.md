# 原创能力层（SeaWork additions）

这一层是本包在通用提示词方法之外新增的四项能力，**不是对既有路由的翻译或改写**。
上游技能回答「怎么写出一支可被模型执行的 prompt」；
原创层回答「中文短剧怎么立钩子、旁白怎么进 TTS、交付前怎么验收、怎么接工程流水线」。

## 四个技能

| 技能 | 解决的问题 | 产出 |
|---|---|---|
| `../skills/wb-short-drama-hook.md` | 前提到镜头三才成立、反转靠台词解释 | 信息差三格 + 四个原创模板 + 四到五镜结构 + 逐字台词 |
| `../skills/wb-narration-lock.md` | 定稿旁白被「顺手润色」、字幕与配音对不上 | 分段表 + 逐字回拼校验 + 停顿参数 |
| `../skills/wb-production-package.md` | prompt 写完无法交给 TTS / 字幕 / 渲染 | 单一 JSON，含 shots、时间轴、visual、source、CTA、qc |
| `../skills/wb-prompt-scorecard.md` | 「能不能交」全凭感觉、重拍无上限 | 七项评分表 + 单变量重拍单 + 预算护栏 |

配套资源：

- `wb-production-package-schema.md`：JSON 字段契约与校验顺序。
- `../assets/wb-production-package-template.json`：空模板，直接复制填写。
- `../scripts/wb_narration_check.py`：可执行的逐字回拼与时间轴校验，退出码 1 即失败。

## 路由表

| 用户说 | 加载 |
|---|---|
| 短剧爆点、反转、打脸、前两镜立前提 | `../skills/wb-short-drama-hook.md` |
| 旁白原文别动、只切分、要字幕 / 配音时间轴 | `../skills/wb-narration-lock.md` + 校验脚本 |
| 要 JSON、给下游用、接 TTS / 渲染、分镜转生产包 | `../skills/wb-production-package.md` + schema + 模板 |
| 能不能交、还差什么、改一处、还能重拍几次、别超预算 | `../skills/wb-prompt-scorecard.md` |
| 从中文想法一路走到可交付工程包 | 按下一节顺序串起来 |

## 组合工作流（一条完整链路）

以「会议室里谁都不肯先开口，倒扣的计时器归零」这支 15 秒中文短剧为例：

1. **钩子**：`wb-short-drama-hook` → 填信息差三格，选 T2 计时器，
   得到 5 镜结构和不超过 12 字的逐字台词，反转由「计时器归零」这一物件动作完成。
2. **镜头表**：`shot-table.md` → 先写文字 floor plan，逐镜补齐 camera / light /
   the one action / others / last frame，再由表格行渲染 prose。
3. **prompt**：`seedance-prompt` → 编译成自然语言 prompt，每镜结尾带 lock line。
4. **验收**：`wb-prompt-scorecard` → 七项打分，取最低分镜头；<12 分就开一张只改一个变量的重拍单。
5. **旁白**：`wb-narration-lock` → 定稿旁白按镜头边界切分，跑校验脚本确认回拼逐字相等、
   段间间隔等于 pause 时长。
6. **生产包**：`wb-production-package` → 把镜头表、旁白分段、评分卡、预算单合成一个 JSON，
   `generation_authorized` 保持 false。
7. **下游**：语音合成读 `text` + `pause`，字幕读 `subtitle` + 时间轴，
   分段渲染读 `visual` / `camera` / `light` / `last_frame`；
   续写下一镜时回到 `seedance-continuation`，用末镜 `last_frame` 作锚点。

第 6 步之前不要谈渲染。任何一步缺输入，显式报出缺哪一项并停下，不用占位值补齐。

## 与上游规则的关系

- 上游的 shot table、direct-for-the-model、moderation pre-screen、续写循环、证据纪律
  全部继续生效，原创层不覆盖它们。
- 原创层新增的是**下游工程契约**与**中文短剧结构**，上游没有对应物。
- 四个模板（凭证反置 / 计时器 / 回声 / 空位）的场景为本包自创，
  与任何既有示例情节不重叠；模板只提供结构，不提供可照抄的成片文案。

## 五条铁律

1. 定稿旁白逐字不可改，回拼不相等就是失败，不自动修复。
2. 评分卡只查结构；满分不等于渲染效果已验证。
3. 重拍一次只改一个变量，且必须有剩余预算与停止条件。
4. 生产包默认不授权生成，费用上限未给就写 `unset`，不猜。
5. 缺字段显式报字段名并停止，禁止 `TODO`、空字符串和硬编码后备值。
