# 小灰说它罩着你

**小灰张嘴说要保护小白时，身子还藏在小白背后。** 这一拍，得让观众同时看见小灰的脸、伸出来的爪子和床上的橡皮鸭。

<p align="center">
  <a href="prompt.md"><img src="preview.gif" width="236" alt="小灰从小白背后探出一只爪子，听见第二声鸭叫又缩了回去"></a><br>
  <sub>15 秒原片 · 第 5.3 秒至结尾 · 动图另加对白字幕</sub>
</p>

<p align="center">
  <a href="https://www.bilibili.com/video/BV1apUNzkESk/?t=55"><strong>▶ 00:55 听原声</strong></a> · <a href="https://www.bilibili.com/video/BV1apUNzkESk/">从头看教程</a><br>
  <a href="prompt.md">完整提示词</a> · <a href="../../docs/assets/kitten-comparison.gif">对照代码预演</a> · <a href="#在本地跑代码样片">运行样片</a> · <a href="../../skills/README.md">相关 Skills</a>
</p>

## 用两张图复刻

<table>
  <tr>
    <th>图 1 · 双猫合照</th>
    <th>图 2 · 卧室空景</th>
  </tr>
  <tr>
    <td align="center"><a href="assets/cast.png"><img src="assets/cast.png" alt="左边的小白与右边的小灰，双猫身份参考" width="360"></a></td>
    <td align="center"><a href="assets/room.png"><img src="assets/room.png" alt="暖灯、粉色针织被和奶黄色小毯子" width="152"></a></td>
  </tr>
  <tr>
    <td>左边是小白，右边是小灰。换位以后按名字和花纹认猫。</td>
    <td>沿用床沿视角、右后方的灯光和被面的织纹。</td>
  </tr>
</table>

1. 点击上图取原图。按表格顺序上传，两张都选参考图。橡皮鸭藏在毯角下，出场时机写在剧本里。
2. 选择 **Seedance 2.5 Flash**，竖屏 **9:16**、**15 秒**、**480p**，开启声音生成。粘贴[实际提交的完整提示词](prompt.md)，整段生成一次。
3. 开声音听两只猫接话。小灰压低起音、鼻音重，小白问话轻、尾音往上走。对白、鸭叫和被面摩擦声均随画面生成。此次只上传两张图，未上传预演视频或配音。

本次使用的模型标识为 `doubao-seedance-2-5-flash-261115`，原片为 480 × 854、24 fps。B 站投稿前 55 秒讲做法，后面是完整原片。

## 两声鸭叫怎么安排

| 15 秒成片的设计时段 | 画面里要看见什么 | 声音怎么接 |
| --- | --- | --- |
| 0–3 秒 | 小灰挺胸按住毯角，小白盯着露出的鸭嘴 | “这儿我说了算！”重读“我” |
| 3–6 秒 | 小白掀开毯子，爪子往下按 | 鸭背受压才响第一声 |
| 6–10 秒 | 小灰往后弹，绕到小白身后 | 等它躲好，小白才问“你躲啥呀？” |
| 10–13 秒 | 小灰伸出爪子，身体还藏着 | “我是在保护你。”开头迟疑，后半句说快一点 |
| 13–15 秒 | 同一只鸭子再响，小灰立刻缩回去 | 留最后一拍给偷看的眼神 |

第一次让观众知道小灰怕什么。第二次先等它把话说完，再让同一只鸭子叫。要是镜头推得太近，观众只看见它缩头，就不知道它又被什么吓到了。

## 小灰的奶音怎么写

把台词和说法分两行，让模型知道哪些字要念出来。

```text
台词：小灰｜10.6–12.6秒｜“我是在保护你。”
表达情绪：小声心虚，开头迟疑一下，后半句急着辩解。
```

原片里小灰说成了“我、我是在保护你”。这是这一次的表演。换一次生成，迟疑可能只是一小段停顿。要复用这种反差，保留小灰的鼻音和咬字习惯，只改开头的底气、停顿和句尾的轻重。

## 在本地跑代码样片

[预演源码](animatic.py)将原来分开的卧室、幼猫和动作绘制代码合在一个文件里。先排 30 秒，再以两倍速导出 15 秒。两次吱声在排演里落在 11.94 秒和 27.24 秒，换算后约为 5.97 秒和 13.62 秒。

在本作品目录运行。使用 Python 3.10 或更新版本，系统需能从命令行运行带有 libx264 和 AAC 编码器的 FFmpeg。

```shell
python -m pip install -r requirements.txt
python animatic.py
```

- `renders/blocking.mp4` 为 30 秒排演，`renders/animatic.mp4` 为 15 秒样片。以正常速度看后者即可。重跑时可用 `--out renders-v2` 指定新目录。
- 字幕需要中文字体，找不到时用 `--font` 指定字体文件。加 `--clean` 可导出无字幕、无声的动作版。
- 代码样片保留初版小灰的两句字幕、拍被声和鸭叫。小白的问句是在双猫对白阶段加入的。完整奶音在 [B 站原片](https://www.bilibili.com/video/BV1apUNzkESk/?t=55) 中。

## 换成自己的宠物

先改[角色卡](../../skills/cute-animal-shorts/assets/pet-dialogue/cast.json)的花纹、左右开场位置和声线，再改[故事时间线](../../skills/cute-animal-shorts/assets/pet-dialogue/story.json)。两只角色换位后，原来右边的小灰仍由 `R` 发言。

从本作品目录执行以下命令，可用原图检查两张参考图的顺序并输出一份文字草稿。试写时间窗与最终提示词略有不同。照原片复刻时直接复制[定稿](prompt.md)。

```shell
python -X utf8 ../../skills/cute-animal-shorts/scripts/dialogue_preview.py preview --media-dir assets --pair cast.png
```

---

双宠分角色写作和场景分离的做法参考了 [guiji-pet-dialogue](https://github.com/10291124jcjc-dotcom/guiji-pet-dialogue/tree/e376212c51922eb78d76d54d22be68324251897a)。

[返回作品集](../../README.md)
