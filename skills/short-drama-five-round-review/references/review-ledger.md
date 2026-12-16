# 审核清单格式

用单独的 `review.json` 管一段可播放候选或一集成片。候选发生变更时，另存返修文件，切换当前文件指针并保留 `reviews` 历史。普通结论可写在文字审阅记录里，清单记实际观察、证据和交接。

- `scope` 写受审范围。`phase` 用 `preview` 或 `film`，`seconds` 写本次播放文件的实际时长。局部审剧本时用 `script_range` 登记起止行号，例如 `[29,37]`。整篇可省略或填 `null`。
- `files` 中 `script`、`board`、`playable` 必填。可加样片依赖、音轨或变更单。路径须相对于清单目录，实际文件也须位于目录内。多处文件可用共同的本集目录设清单，临时验证可原样复制到同一目录。用播放器或 `ffprobe` 核对时长和音轨。
- `locks` 写这次审核的用户原定约束，`makers` 写参与当前候选制作的人或代理。
- `audio_scope` 用 `silent`、`internal` 或 `user`，对应无声样片、内部听审、约定由用户试听。选择来自本次已知范围。

在技能目录执行 `python -B -X utf8 scripts/check_rounds.py status <review.json>`。读取返回的 `snapshot`、`next_round`、`previous`。首轮的 `previous` 指向版本指纹，后续指向上一轮通过记录。完成一轮后追加一条真实记录，再读取状态。待补后同一轮可以追加新证据。退回以后修成新版本，再按影响范围复核和逐轮记录。

## 一条通过记录

```json
{
  "round": "director",
  "reviewer": "director-reviewer",
  "snapshot": "status 返回的 snapshot",
  "previous": "status 返回的 previous",
  "decision": "pass",
  "method": "frames",
  "evidence": {
    "performance": {"time": [2.15, 2.90], "observation": "竹盘碰碗后，英短先张嘴，再伸爪护碗。"},
    "blocking": {"time": [3.35, 5.10], "observation": "盘一端落到台沿，英短压住竹盘再挪碗。"},
    "framing": {"time": [2.10, 5.10], "observation": "景别同时保留盘沿、两爪和碗。"}
  },
  "handoff": "场记复核盘、碗和擀面杖的切点状态。"
}
```

编剧证据以 `line` 替换 `time`，行号指向锁定的 `files.script`。调度、切点、节奏和包袱的形成用跨帧时段。每项 `observation` 写实片或剧本中这一项对应的具体观察，`handoff` 写下一轮接什么或者通过后的状态。

| `round` | 通过方式 `method` | 必填证据 |
| --- | --- | --- |
| `writer` | `script` | `goal` 目标、`cause` 因果、`payoff` 铺垫回收 |
| `director` | `frames` 或 `playback` | `performance` 表演、`blocking` 调度、`framing` 镜头 |
| `continuity` | `frames` 或 `playback` | `state` 道具和人物状态、`cut` 切点两侧 |
| `editor` | `playback` | `pacing` 节奏、`sound` 声音，另填 `audio_check` |
| `comedy` | `blind_playback` | `comic_setup` 预期、`comic_turn` 触发与反差、`comic_reaction` 角色反应、`comic_payoff` 包袱时段与实际喜剧强度 |

`playback` 表示审阅者实际按 1× 看过。播放脚本跑完、抽帧和音轨存在分别作为技术证据。第 4 轮 `audio_check` 随已定范围填 `silence_verified`、`listened` 或 `user_pending`。`user_pending` 对应已约定的用户试听，状态单列。五轮各设一名独立审阅者。第 5 轮的 `blind_playback` 表示独立笑点审阅者只拿当前播放文件，静音按 1× 完整首看，自由记录第一反应，再揭示创作目标、回看标时码。判断依据见[无对白喜剧审核](../../silent-comedy-review/SKILL.md)。仅有抽帧时登记待补。旧 `audience` 记录归入历史，同版本前四轮的有效交接可接续到 `comedy`。

待补用 `decision: "pending"`，写 `reason`。退回用 `decision: "reject"`，写 `reason`、`return_to` 和问题对应的 `evidence`。退回证据可以只给有问题的一项。记录同样需要 `round`、`reviewer`、`snapshot` 和 `previous`。

交付前执行 `python -B -X utf8 scripts/check_rounds.py check <review.json>`。可以加 `--through director` 等轮次只检查这一轮及前序。`check` 返回 0 为指定范围通过，2 为待补、退回或结构错误。`status` 输出当前阶段、下一轮和版本交接字段。检查器对文件与记录只读，用户批准另行从真实回复记录。
