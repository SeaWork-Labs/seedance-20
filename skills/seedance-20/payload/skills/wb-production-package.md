---
name: wb-production-package
description: 把定稿 prompt 与镜头表编译成可交给 TTS、字幕和渲染环节的结构化 JSON 生产包。当用户要分镜 JSON、时间轴、shots/timing/visual/source/CTA 字段、或要把视频提示词接入合成流水线时使用。产出单一可解析 JSON，不生成视频。
version: 1.0.0
parent: seedance-20
---

# 提示词 → 结构化生产包

上游技能负责「怎么写 prompt」，这个技能负责「写完以后怎么交给工程」。
产出物是一个 JSON 文件，直接供语音合成、字幕落轴和分段渲染消费；
它**不触发任何生成、不登录、不上传**。

字段契约见 `../references/wb-production-package-schema.md`，
空模板在 `../assets/wb-production-package-template.json`。

## 何时用

- 用户说「要 JSON」「给下游用」「分镜表转生产包」「接 TTS / 字幕 / 渲染」。
- 已有定稿 prompt + 镜头表 + 定稿旁白，需要把它们挂到同一条时间轴上。
- 多人协作：策划、配音、剪辑各自只消费自己那几个字段。

## 输入契约（缺一就问，不猜）

| 输入 | 来源 | 缺失时 |
|---|---|---|
| 定稿 prompt | `../seedance-prompt/SKILL.md` | 阻断，先编译 prompt |
| 镜头表（含 last frame） | `../references/shot-table.md` | 阻断，多镜头必须先有表 |
| 定稿旁白（若有旁白） | 用户原文 + `../wb-narration-lock/SKILL.md` 的切分结果 | 无旁白则 `narration_original: null` |
| 交付目标 | 用户说明（TTS / 字幕 / 渲染 / 评审归档） | 阻断，写明消费方 |

## 八条硬约束

1. **旁白原文只切分不改写**。`narration_original` 存整段原文，
   `shots[].narration_segments` 存切分结果，回拼必须逐字相等。
2. **时间轴连续**。第 n 镜 `end_s` 等于第 n+1 镜 `start_s`，无缺口、无重叠；
   总时长等于各镜之和。
3. **provider 拥有的参数不写死**。时长、画幅、分辨率若由生成端控制台决定，
   写 `provider_controlled: true` 并把数值留空，不把 2.0 的数字搬过来。
4. **每镜必须有 `last_frame`**，它同时是下一镜的 continuity 锚点。
5. **`source` 可追溯**。每条素材写实际路径、URL 或 `user_brief`；
   不得编造出处，不得填 `TODO`。
6. **CTA 只在最后一镜，且只能有一个**；中间镜出现 CTA 判失败。
7. **未确认前不授权生成**：`generation_authorized` 默认 `false`，
   `max_cost` 用户没给就写 `null` 并标 `unset`，绝不猜一个数。
8. **JSON 必须可解析**：无注释、无尾逗号、无占位字符串。
   任何必填字段缺失，显式报出字段名并停止，不用空字符串糊弄。

## 输出前自检

- [ ] 用 `python -c "import json;json.load(open(...))"` 能解析。
- [ ] `shots` 非空，每个 shot 的 `shot_id` 唯一且按序。
- [ ] 时间轴连续，`total_duration_s` 与末镜 `end_s` 一致。
- [ ] 每个 `last_frame` 非空，且与下一镜 `visual` 不冲突。
- [ ] 旁白回拼校验通过（`scripts/wb_narration_check.py`）。
- [ ] `generation_authorized: false`，除非用户已明确给出 provider、素材、动作、费用上限。
- [ ] 交付前评分卡已跑过，见 `../wb-prompt-scorecard/SKILL.md`。

## 下游映射

| 消费方 | 读哪些字段 |
|---|---|
| 语音合成 | `shots[].narration_segments[].text` 与 `pause` |
| 字幕 | `shots[].narration_segments[].subtitle` + `start_s`/`end_s` |
| 分段渲染 | `shots[].visual`、`camera`、`light`、`action`、`duration_s` |
| 续写下一镜 | 末镜 `last_frame` + `continuity`，再回到 `../seedance-continuation/SKILL.md` |
| 复盘 | `qc.scorecard`、`qc.attempt_budget`、`qc.known_risks` |

## 最小示例（两镜，中文，原创场景）

```json
{
  "project_id": "prj-timer-001",
  "clip_id": "clip-01",
  "language": "zh",
  "provider_controlled": true,
  "generation_authorized": false,
  "max_cost": null,
  "max_cost_status": "unset",
  "narration_original": "章在手里。她没递过去。",
  "total_duration_s": 15.0,
  "shots": [
    {
      "shot_id": "S01", "start_s": 0.0, "end_s": 7.0,
      "camera": "清点台右侧，齐胸，固定", "action": "把旧印章放在清点单上",
      "visual": "湿手、旧印章、木质清点台", "light": "侧窗冷光",
      "last_frame": "印章停在纸面，手已收回",
      "narration_segments": [{"text": "章在手里。", "pause": "beat", "subtitle": "章在手里。"}],
      "source": ["user_brief"], "cta": null
    },
    {
      "shot_id": "S02", "start_s": 7.0, "end_s": 15.0,
      "camera": "柜台内侧，反打，固定", "action": "把清点单推回去",
      "visual": "柜台、两份合同、倒扣的计时器", "light": "同一侧窗冷光",
      "last_frame": "她的手离开纸面，对面人没动",
      "narration_segments": [{"text": "她没递过去。", "pause": "none", "subtitle": "她没递过去。"}],
      "source": ["user_brief"], "cta": null
    }
  ],
  "continuity": {"anchor": "印章停在清点单右上角", "locked": ["光线", "两人站位"]},
  "qc": {"scorecard": null, "attempt_budget": null, "known_risks": ["未渲染，效果未验证"]}
}
```

不渲染、不打分的效果声明一律写进 `qc.known_risks`，不许写成已验证结论。
