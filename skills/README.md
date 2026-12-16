# 创作 Skills

[《小灰说它罩着你》](../works/kitten-dialogue/)用代码排动作，用两张参考图和一份[完整提示词](../works/kitten-dialogue/prompt.md)生成有声成片。下面按制作步骤列出本片用到的技能。每个技能只在这里维护一份，作品页通过相对链接引用。

| 想解决的问题 | 技能 | 可以直接用的文件 |
| --- | --- | --- |
| 两只猫换位以后，怎样让台词还跟着原来的猫？ | [可爱动物短剧](cute-animal-shorts/SKILL.md) | [角色卡](cute-animal-shorts/assets/pet-dialogue/cast.json) · [时间线](cute-animal-shorts/assets/pet-dialogue/story.json) · [对白脚本](cute-animal-shorts/scripts/dialogue_preview.py) |
| 排演的动作怎么换算成最终秒点？ | [预演转提示词](animatic-to-shot-prompt/SKILL.md) | [本片代码样片的源码](../works/kitten-dialogue/animatic.py) |
| 两张图各管什么，镜头什么时候推近？ | [AI 分镜导演](ai-storyboard-director/SKILL.md) | [六段提示词模板](ai-storyboard-director/references/multi-reference-prompt-template.md) |
| 如何分别核对剧本、动作、连续性、声音和反转？ | [短剧五轮审核](short-drama-five-round-review/SKILL.md) | [清单模板](short-drama-five-round-review/assets/review.template.json) · [核查脚本](short-drama-five-round-review/scripts/check_rounds.py) |
| 关掉声音，还能看懂小灰为什么往后躲吗？ | [无对白喜剧审核](silent-comedy-review/SKILL.md) | [首看与逐拍复查方法](silent-comedy-review/SKILL.md) |

## 使用方法

- **直接阅读**　从上表进入对应的 `SKILL.md`。这里保留了本片实际用到的章节、模板和配套脚本，移除了本机路径及其他项目的专用流程。
- **在支持 Skills 的工具里使用**　将需要的技能目录整体复制到工具的技能目录，保留各自的子目录。使用五轮审核时，将 `animatic-to-shot-prompt` 和 `silent-comedy-review` 一并放在同级。审核脚本只检查记录，实际观看和听审仍由审阅者完成。
- **换一集试写**　先读[双宠创作单](cute-animal-shorts/references/pet-dialogue.md)。改一份角色卡和时间线副本，用 `--cast`、`--story` 指向它们。两个技能脚本只需 Python 3.10 或更新版本和标准库，均可离线执行。代码动画另需[作品依赖](../works/kitten-dialogue/requirements.txt)及 FFmpeg。

可以把这段需求交给支持 Skills 的助手。

```text
用 $cute-animal-shorts 设计一条 15 秒双宠短剧。小灰嘴上说要保护小白，
听到橡皮鸭响却先躲起来。保持四足和圆爪，两只猫说话时不要串声。
用 $ai-storyboard-director 按双猫合照、卧室空景的顺序写完整提示词。
按时间写清两次吱声前后谁先动、谁在看和每句对白的起止时间。
先输出角色卡、时间线和可复制的正文。
```
