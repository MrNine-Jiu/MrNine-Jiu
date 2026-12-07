# 维护暖咖的 GitHub 主页

个人资料页读取公开同名仓库 `MrNine-Jiu/MrNine-Jiu` 默认分支的 `README.md`。从最新 `main` 建分支，验收桌面和手机后再发布。[GitHub 主页 README 说明](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)

## 橱窗横幅

首页横幅使用作者提供的 1920 × 640 高清橱窗镜头，每秒 30 帧。支持动态 AVIF 的浏览器播放原分辨率的 `assets/cafe-window-sign.avif`，其他浏览器可播放同一高清片源导出的 1440 × 480 动态 WebP（`assets/cafe-window-sign.webp`）。播放到最近处后倒放返回，两端各经过一次，保留全部源帧，以每秒 24 帧播放，一轮约 7.58 秒。字标取自首版插画 `assets/cafe-still.webp`，通过跟踪墙面特征点随镜头移动。推近时从左到右先描边再填色，拉远时整行逐渐淡出。字标上方的小杯与热气、下方的菱纹分隔线共用墙面跟踪，暖金色线条随字标淡入淡出。开启减少动态效果时显示带完整字标的近景 `assets/cafe-window-sign-still.webp`。

生成环境需要 Pillow、NumPy 和 opencv-python，缺少 AVIF 编码器的 Pillow 版本还需安装 `pillow-avif-plugin`。取得原始高清正播 MP4 后，从仓库根目录运行 `python scripts/render_cafe_camera.py "path/to/cafe.mp4"`，可导出两种动图与高清静帧。

## 双语题记与格言

横幅和题记之间的徽章展示开发工具和关注方向。第一排是 3D、游戏与前端开发，第二排是后端框架、持久层与构建工具，第三排是数据库、缓存、消息队列与事件流。桌面三排居中，宽度逐层递减。第二排四枚徽章各宽 127 像素、高 20 像素，由色块内边距补齐宽度。视口不足 360 像素时使用紧凑版，以便并排显示。每枚徽章链接到相应官网或主题页。题记下方是作者的公开仓库与 Stars 收藏入口。徽章使用 Shields.io 的 flat-square 样式，SVG 存在 `assets/profile-badges/`，手机按正文宽度自然换行。

题记沿用最初的墨绿色 `#28534e`，深色主题使用浅薄荷绿 `#c3e2d6`。透明无损 WebP 逐字打出中文、回删，再逐字打出英文并回删。中英文打字时间分别为每字 160 和 125 毫秒，回删分别为 62 和 42 毫秒。开启减少动态效果时同时显示完整的中英文。

「关于暖咖」的整句格言从左侧逐字写出，每字 145 毫秒。完整句停留约 1.6 秒，随后每字 52 毫秒回删，清空后重新开始。深浅两套 WebP 均无限循环。开启减少动态效果时显示完整静态格言。

在仓库根目录用 Python 3 安装以下依赖并重新导出。题记默认使用 Windows 的微软雅黑粗体与 Consolas 粗体。其他系统可通过 `--chinese-font` 和 `--latin-font` 指向本地粗体字体文件。

```sh
python -m pip install Pillow numpy opencv-python
python scripts/render_typewriter.py
```

## 空邮折笺

两枚章签使用 assets 里的 airmail SVG，各有桌面和手机构图。顶边的砖红与灰绿斜纹每 2.7 秒向右移动一个重复单元。邮票与圆形邮戳每 3.6 秒轻摆一次，其中约 1.5 秒用于摆动。标题固定，系统开启减少动态效果时整枚章签静止。

## 页角漫画

`assets/paper-plane.webp` 是为此主页创作的单格插画，尺寸为 1774 × 887。戴月牙发夹的短发少女目送纸飞机经过。中文独占一段。两个栏目的英文正文均为可选择的斜体文字。所有环绕位置共用作者提供的 Live2D 成片。主页播放用的 `assets/paper-plane-live2d-framed.webp` 为 960 × 480，按原速每秒 30 帧播放，126 帧共 4.2 秒，播完自动从头循环。动图每帧和静帧的四边均内嵌 3 像素细黑框。开启减少动态效果时，使用同一成片的首帧 `assets/paper-plane-live2d-framed-still.webp`。用 `<picture>` 按窗口宽度选择它从哪一句开始靠右浮动。宽屏从第一句开始环绕，空间越少，越多前文占满整行。最窄时先读完英文，再看右下角的漫画。未选中的位置使用零宽透明图。断点兼顾 GitHub 在 768 像素开始显示的个人资料侧栏。更改英文或图片比例后，应在各断点两侧检查中文在图上方、英文末行不低于图底、漫画贴齐右边缘。页角构图参考 [lowlighter 的个人主页](https://github.com/lowlighter)。

### 早期手绘风动与眨眼

可编辑的分层原稿在 `scripts/art/manga-hair.ora`，可用 Krita 或 GIMP 打开。13 层透明发丝分别覆盖头顶、后脑、颈后发梢、迎风碎发、扇形发束、手边的卷发、远侧鬓角、三组刘海、贴脸细发、侧发和耳前碎发。人物与纸面共用固定底层，月牙发夹单独叠在头发上方。隐藏的手和耳遮罩负责前后遮挡。

`scripts/manga_hair.py` 的 `LOCKS` 为每组发束指定发根、发梢、水平摆幅、抬升幅度和延迟。发根与眉线、耳廓、手指、颈线的交接处有固定约束。改风力时可以先调某一束，放大看发梢扫过皮肤时轮廓是否连贯。左右眼沿用 `scripts/art/manga-closed-eyes.webp` 的闭眼原稿和同一条眨眼时间线，合眼停约 0.3 秒后睁开。

安装 Pillow、NumPy 和 opencv-python 后，从仓库根目录运行 `python scripts/render_manga.py` 即可重新生成 `assets/paper-plane-strands.webp`。它以 960 × 480、每秒 20 帧循环 8 秒。运行 `python scripts/check_manga.py` 可逐帧核对颈线、手和脸部的固定轮廓、眨眼、发束位移和首尾衔接。这套脚本与原画保留作早期版本的制作参考。

<details>
<summary>闭眼关键帧生成提示词</summary>

内置 imagegen 以原漫画眼部裁切为输入生成闭眼关键帧。以下是使用的提示词。

Edit the attached manga eye closeup as a professional Japanese animator's matching closed-eye keyframe. Keep the exact same tight 2:1 crop, coordinates, gaze direction of head, face identity, eyebrows, nose, unmoving bangs and cheek screentone. Change only the two open eyes: both now gently and COMPLETELY closed in a natural quiet blink. Draw each closed eyelid as a single fine tapered bowed ink lash resting close to the LOWER edge of its original eye opening, with a few small tapered lash spikes. The eyelid skin above is clean light manga paper with a delicate crease, no visible iris or whites, no dark eyeshadow, no blush change. Same mouth out of frame, no new objects, no text. Identical line weight, black ink, orientation and perspective; match original eye corners precisely. Output just the edited closeup panel, no before-after, no layout changes.

</details>

<details>
<summary>字标底图生成提示词</summary>

Clean plate for animation. Edit the provided exact wide 3:1 WarmCafé illustration. Erase just the large cream italic WarmCafé lettering and its shadow from the dark teal plaster wall on the LEFT. Continue the same painterly dark teal textured wall through the erasure. Keep the EXACT same framing extents, scale, proportions, composition, camera, all lamps with warm light, awning, hydrangeas, cropped right plant and sleeping white cat at the original pixel positions. It will be used for a few ink pixels only under the title. No text, signature, new objects, visual redesign or border. Wide 3:1 landscape opaque output.

</details>

<details>
<summary>插画生成提示词</summary>

Create ONE original Japanese black-and-white manga illustration, a horizontal landscape single panel approximately 2.05:1 for the lower-right corner of a personal journal. Editorial shōjo manga with hand-inked fine varied nib lines, luminous whites and a few confident pools of deep black. A single original anime young woman with a chin-length dancing ink-black bob, one pale crescent-shaped barrette, soft expressive eyes and a subtle, amused smile. Cropped head-and-shoulders three-quarter profile located on the RIGHT of the frame, looking left as a breeze sends one tiny folded paper airplane into the white space on the LEFT. Almost blank white-paper background (one or two short hand-drawn curved motion marks by the plane), tightly composed even at 320 pixels wide. Hair and cuff touched with sparse authentic screentone. Her head is large, eye and expression crystal clear, collar of loose white shirt. Elegant sparse, assured drawing with crisp dark edges. One thin rectangular ink border, a single frame, full bleed page edges. No speech balloons, lettering, panels within panel, stars, scenery, room, furniture, clutter, logos or watermarks. Pure grayscale. Emphasis on her expression, not on props. Request ratio 2:1, e.g. 1792x896.

</details>
