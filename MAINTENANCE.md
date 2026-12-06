# 维护暖咖的 GitHub 主页

个人资料页读取公开同名仓库 `MrNine-Jiu/MrNine-Jiu` 默认分支的 `README.md`。从最新 `main` 建分支，验收桌面和手机后再发布。[GitHub 主页 README 说明](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)

## 橱窗横幅

静态封面 `assets/cafe-still.webp` 来自项目首版插画。十秒循环使用同一构图，字标从原画轮廓显色，壁灯和台灯各按自己的节奏短暂变暗，花枝绕茎部轻摆，白猫的双耳有错开的动作。重新渲染时，`scripts/art/sign-wall.webp` 提供字标下方的墙面纹理。桌面和手机均使用完整的 3∶1 原图；开启减少动态效果时显示静帧。

## 双语题记与格言

题记使用带透明背景的无损 WebP。每帧只绘制当前前缀，逐字打出、停留、逐字回删，再切换语言。中英文每个字符的打字时间分别为 160 和 125 毫秒，回删分别为 62 和 42 毫秒。明暗主题各有一种字色，静态版本同时显示两种语言。

「关于暖咖」的格言保留普通文字开头，仅将“生存只是底色，并非目的。”逐字写出一次。最后一帧保留完整文字并收起光标。使用减少动态效果时，直接显示完整格言。

在仓库根目录用 Python 3 安装以下依赖并重新导出。题记默认使用 Windows 的微软雅黑粗体与 Consolas 粗体。其他系统可通过 `--chinese-font` 和 `--latin-font` 指向本地粗体字体文件。

```sh
python -m pip install Pillow numpy opencv-python
python scripts/render_cafe.py
python scripts/render_typewriter.py
```

## 空邮折笺

「关于暖咖」和「最近在想」沿用 C 稿的红蓝航空邮纹与邮票插画。章签有桌面和手机图，正文仍是可选取的文字。两节的中文和英文均直接显示。「最近在想」的完整中文在插画上方独占一段，漫画在下一段靠右浮动，英文沿左侧排版，超过图底后恢复整行。底部清除浮动，让下一块内容正常起行。

## 页角漫画

`assets/paper-plane.webp` 是为此主页创作的单格插画，尺寸为 1774 × 887。戴月牙发夹的短发少女目送纸飞机经过。页角构图参考 [lowlighter 的个人主页](https://github.com/lowlighter)。

<details>
<summary>字标底图生成提示词</summary>

Clean plate for animation. Edit the provided exact wide 3:1 WarmCafé illustration. Erase just the large cream italic WarmCafé lettering and its shadow from the dark teal plaster wall on the LEFT. Continue the same painterly dark teal textured wall through the erasure. Keep the EXACT same framing extents, scale, proportions, composition, camera, all lamps with warm light, awning, hydrangeas, cropped right plant and sleeping white cat at the original pixel positions. It will be used for a few ink pixels only under the title. No text, signature, new objects, visual redesign or border. Wide 3:1 landscape opaque output.

</details>

<details>
<summary>插画生成提示词</summary>

Create ONE original Japanese black-and-white manga illustration, a horizontal landscape single panel approximately 2.05:1 for the lower-right corner of a personal journal. Editorial shōjo manga with hand-inked fine varied nib lines, luminous whites and a few confident pools of deep black. A single original anime young woman with a chin-length dancing ink-black bob, one pale crescent-shaped barrette, soft expressive eyes and a subtle, amused smile. Cropped head-and-shoulders three-quarter profile located on the RIGHT of the frame, looking left as a breeze sends one tiny folded paper airplane into the white space on the LEFT. Almost blank white-paper background (one or two short hand-drawn curved motion marks by the plane), tightly composed even at 320 pixels wide. Hair and cuff touched with sparse authentic screentone. Her head is large, eye and expression crystal clear, collar of loose white shirt. Elegant sparse, assured drawing with crisp dark edges. One thin rectangular ink border, a single frame, full bleed page edges. No speech balloons, lettering, panels within panel, stars, scenery, room, furniture, clutter, logos or watermarks. Pure grayscale. Emphasis on her expression, not on props. Request ratio 2:1, e.g. 1792x896.

</details>
