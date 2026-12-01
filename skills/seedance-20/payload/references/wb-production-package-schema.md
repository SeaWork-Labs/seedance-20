# 生产包 JSON 字段契约（原创）

配套技能：`../skills/wb-production-package.md`。
这是**交付给工程环节的契约**，不是 provider 的 API schema，也不是渲染参数表。
所有字段都是本包自定义，不对应任何厂商接口。

## 顶层字段

| 字段 | 类型 | 必填 | 规则 |
|---|---|---|---|
| `project_id` | string | 是 | 同一项目跨片段保持一致，用于续写回溯 |
| `clip_id` | string | 是 | 片段唯一标识，格式自定但不可复用 |
| `language` | string | 是 | `zh` / `en` / `ja` / `ko` / `es` / `ru` |
| `provider_controlled` | bool | 是 | 时长/画幅由生成端控制台决定时置 true，数值留空 |
| `duration_s` | number \| null | 否 | 仅当 provider 不控制时长时填写 |
| `aspect_ratio` | string \| null | 否 | 同上，不控制才写 |
| `generation_authorized` | bool | 是 | 默认 false；确认 provider/素材/动作/上限后才可置 true |
| `max_cost` | number \| null | 是 | 用户未给必须 null |
| `max_cost_status` | string | 是 | `set` 或 `unset`，不允许猜数值 |
| `narration_original` | string \| null | 是 | 无旁白写 null；有旁白存**未切分整段原文** |
| `total_duration_s` | number | 是 | 等于末镜 `end_s` |
| `shots` | array | 是 | 非空、按 `shot_id` 升序 |
| `continuity` | object | 是 | `anchor`（末帧锚点）+ `locked`（必须逐镜重述的项） |
| `qc` | object | 是 | `scorecard`、`attempt_budget`、`known_risks` |

## shots[] 字段

| 字段 | 类型 | 必填 | 规则 |
|---|---|---|---|
| `shot_id` | string | 是 | 唯一、升序，如 `S01` |
| `start_s` / `end_s` | number | 是 | 第 n 镜 `end_s` 等于第 n+1 镜 `start_s` |
| `camera` | string | 是 | 相对地标 + 高度 + 是否固定 |
| `action` | string | 是 | 只写一个可见动作 |
| `visual` | string | 是 | 画面里实际存在的物件，不写氛围词 |
| `light` | string | 是 | 光源方向 + 质感 |
| `last_frame` | string | 是 | 具体到物件与位置，作下一镜锚点 |
| `narration_segments` | array | 是 | 无旁白时空数组 |
| `source` | array[string] | 是 | 实际路径 / URL / `user_brief`，禁止 `TODO` |
| `cta` | string \| null | 是 | 仅最后一镜可非空，且只有一个 |

### narration_segments[] 字段

| 字段 | 类型 | 规则 |
|---|---|---|
| `text` | string | 原文切片，逐字，不含 pause 标记 |
| `pause` | string | `none` / `breath` / `beat` / `hold` |
| `subtitle` | string | 默认等于 `text`，只在用户要求时内部换行 |

镜头级时间轴不含停顿；段级停顿由 `pause` 表达，段间期望起点 =
前段 `end_s` + 该段 `pause` 时长（0 / 0.2 / 0.5 / 1.0 秒）。
逐字回拼与时间轴校验由 `../scripts/wb_narration_check.py` 执行。

## qc 字段

| 字段 | 类型 | 规则 |
|---|---|---|
| `scorecard` | object \| null | 交付前评分卡结果，见 `../skills/wb-prompt-scorecard.md` |
| `attempt_budget` | object \| null | `planned` / `spent` / `remaining` / `stop_condition` |
| `known_risks` | array[string] | 未渲染、未验证、平台参数待核实等，一律如实写 |

## 校验顺序

1. JSON 可解析（无注释、无尾逗号、无占位字符串）。
2. 必填字段齐全；缺哪个就报哪个字段名并停止。
3. 镜头时间轴连续，`total_duration_s` 与末镜一致。
4. CTA 只在末镜且唯一。
5. 旁白回拼逐字相等、pause 合法、shot_id 不回跳。
6. `generation_authorized` 与 `max_cost_status` 一致。
7. `known_risks` 不得为空数组伪装成「无风险、已验证」。

## 边界

这个对象只描述**要做什么**，不描述模型会输出什么。
不得把生产包通过、评分卡满分或静态校验写成渲染效果已验证；
`qc.known_risks` 里必须保留「未渲染，效果未验证」直到有真实成片。
