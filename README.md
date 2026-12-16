<p align="center">
  <img src="docs/assets/aigc-lab.svg" width="100%" alt="AIGC Lab · AIT Community 创作实验室">
</p>

<p align="center">
  <a href="#小灰说它罩着你">看作品</a> · <a href="#快速上手">快速上手</a> · <a href="#创作-skills">创作 Skills</a> · <a href="https://github.com/AIT-Community/code-to-video/blob/main/README.zh-CN.md#微信交流群">微信交流群</a>
</p>

<p align="center">用 AI 拍短片、做声音。点开动图，看这场戏的完整提示词。</p>

<p align="center">
  <a href="#小灰说它罩着你"><img src="docs/assets/preview.svg" alt="看预演和成片对照"></a>
  <a href="https://www.bilibili.com/video/BV1apUNzkESk/?t=55"><img src="docs/assets/sound.svg" alt="听 15 秒原声短剧"></a>
  <a href="#创作-skills"><img src="docs/assets/skills.svg" alt="查看 5 个创作 Skills"></a>
</p>

## 小灰说它罩着你

**“这儿我说了算！”** 小灰刚拍完被子，小白就按响了橡皮鸭。第一声，看看小灰躲到哪儿去了。第二声，盯住它搭在小白肩上的那只爪子。

<p align="center">
  <a href="works/kitten-dialogue/prompt.md"><img src="docs/assets/kitten-comparison.gif" width="524" alt="左边是代码预演，右边是生成的双猫短剧。小灰听到鸭叫后躲到小白身后，伸出爪子又缩了回去。"></a><br>
  <sub>Seedance 2.5 Flash · 15 秒原声短剧 · 第 5.3–15 秒同步播放</sub>
</p>

<p align="center">
  <a href="https://www.bilibili.com/video/BV1apUNzkESk/?t=55"><strong>▶ 00:55 看原片</strong></a> · <a href="https://www.bilibili.com/video/BV1apUNzkESk/">从头看 B 站教程</a><br>
  <a href="works/kitten-dialogue/prompt.md">完整提示词</a> · <a href="works/kitten-dialogue/README.md#用两张图复刻">两张参考图</a> · <a href="works/kitten-dialogue/README.md#两声鸭叫怎么安排">分镜与声音</a> · <a href="works/kitten-dialogue/animatic.py">预演源码</a>
</p>

**开声音听听，小灰说了几个“我”？**

> 小白：“你躲啥呀？”<br>
> 小灰：“我、我是在保护你。”

剧本里只写了一个“我”。我在台词下面补了一句“开头迟疑一下，后半句急着辩解”。这次小灰自己结巴了。

左边用代码排了 30 秒的动作，再加速到 15 秒。右边给小白加了句问话。生成时只传了双猫合照和卧室空景，奶音、鸭叫和画面一起生成。

## 快速上手

1. **按顺序放两张图。** 图 1 用[双猫合照](works/kitten-dialogue/assets/cast.png)，图 2 用[卧室空景](works/kitten-dialogue/assets/room.png)。两张都选作参考图。
2. **复制[完整提示词](works/kitten-dialogue/prompt.md)。** 用 Seedance 2.5 Flash，选竖屏 9:16、480p、15 秒，开启声音生成。
3. **只改语气试试。** 保留“我是在保护你”，把“开头迟疑一下”改成“一口气说完，尾音轻到快听不见”。听听哪种更像在嘴硬。

<details>
<summary><strong>Python · 换成自家两只猫，先在本地试写对白</strong></summary>

在仓库根目录运行。只需 Python 3.10 或更新版本，使用标准库，不调用生成服务。

```sh
python -X utf8 skills/cute-animal-shorts/scripts/dialogue_preview.py preview --media-dir works/kitten-dialogue/assets --pair cast.png
```

先看输出的第三段。合照里小白在左、小灰在右，等小灰绕到小白身后，声音还得跟着小灰走。换猫时改[角色卡](skills/cute-animal-shorts/assets/pet-dialogue/cast.json)里的花纹和声线，换故事时改[时间线](skills/cute-animal-shorts/assets/pet-dialogue/story.json)。脚本输出的是试写稿。复刻原片请用[最终提示词](works/kitten-dialogue/prompt.md)。

</details>

<details>
<summary><strong>Python + FFmpeg · 跑一遍两声鸭叫的代码预演</strong></summary>

先准备好带有 libx264 和 AAC 编码器的 FFmpeg。在仓库根目录执行以下命令。

```sh
cd works/kitten-dialogue
python -m pip install -r requirements.txt
python animatic.py
```

用正常速度看 `renders/animatic.mp4`。代码中两声鸭叫在第 11.94 秒和第 27.24 秒，导出后分别在第 5.97 秒和第 13.62 秒。[查看时间安排和导出选项](works/kitten-dialogue/README.md#在本地跑代码样片)。

</details>

## 创作 Skills

| 想解决的问题 | 从这里开始 |
| --- | --- |
| 两只猫一换位置，怎么让声音跟着各自的角色走？ | [双宠对白与角色卡](skills/cute-animal-shorts/SKILL.md) |
| 预演里看得懂的动作，怎么写进提示词？ | [从预演提取动作和时码](skills/animatic-to-shot-prompt/SKILL.md) |
| 角色、场景、台词和镜头分别写在哪儿？ | [AI 分镜导演](skills/ai-storyboard-director/SKILL.md) · [六段式模板](skills/ai-storyboard-director/references/multi-reference-prompt-template.md) |
| 鸭子响了，小灰为什么没躲？ | [按剧本、表演、连续性、声音和笑点复查](skills/short-drama-five-round-review/SKILL.md) |
| 关掉声音，还能看懂笑点吗？ | [静音看第一遍](skills/silent-comedy-review/SKILL.md) |

[全部 Skills 和使用方法](skills/README.md) · [用代码拍短片的更多例子](https://github.com/AIT-Community/code-to-video/blob/main/README.zh-CN.md)

## 参考与致谢

双宠分角色写作和场景分离的做法参考了 [guiji-pet-dialogue](https://github.com/10291124jcjc-dotcom/guiji-pet-dialogue/tree/e376212c51922eb78d76d54d22be68324251897a)。本片把两只猫放进同一张定妆图，左右位置只用来开场认猫，之后按名字写动作和对白。

## 开源协议

本项目采用 [MIT 许可证](LICENSE)。第三方模型、代码和素材遵循各自的许可条款。

---

<p align="center">
  <a href="https://github.com/AIT-Community">AIT Community</a> · <a href="https://github.com/AIT-Community/aigc-lab/issues">反馈建议</a> · <a href="https://space.bilibili.com/499448047">小雨AI验货局 · B 站</a>
</p>
