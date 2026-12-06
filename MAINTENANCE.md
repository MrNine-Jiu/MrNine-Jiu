# 维护暖咖的 GitHub 主页

个人资料页读取公开同名仓库 `MrNine-Jiu/MrNine-Jiu` 默认分支的 `README.md`。从最新 `main` 建分支，验收桌面和手机后再发布。[GitHub 主页 README 说明](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)

## 横幅和题记

`scripts/draw_header.py` 使用 Python 3 标准库绘制横幅与双语题记。横幅按屏幕宽度切换构图，保留暖咖的格言原文。题记以 12 秒为一个循环，先打出中文，停留后快速回删，再以同样的方式显示英文。光标与文字共用逐字步进的时间线。系统开启减少动态效果时，两个位置均选用静态 SVG。修改文字时同步更新 README 中的图片替代文字。在仓库根目录重新生成并提交对应的 SVG 文件。

```sh
python scripts/draw_header.py
```

## 双语正文

「关于暖咖」记录生活理念，「最近在想」记录正在酝酿的想法。两节都以中文起笔，英文另起一段，可直接选取、搜索和翻译。版面节奏参考[小靠的个人主页](https://github.com/XiaoCow666)。

## 页脚漫画

`assets/paper-plane.webp` 是为此主页创作的单格插画，尺寸为 1774 × 887。它位于 README 最末一段，靠右排版。桌面显示宽度为正文的 64%，手机目标宽度为 256 像素，始终按原图比例缩放。黑白画面以戴月牙发夹的短发少女为主，纸飞机与发丝构成交代风向的两处细节。页角留白的处理参考 [lowlighter 的个人主页](https://github.com/lowlighter)。

<details>
<summary>插画生成提示词</summary>

Create ONE original Japanese black-and-white manga illustration, a horizontal landscape single panel approximately 2.05:1 for the lower-right corner of a personal journal. Editorial shōjo manga with hand-inked fine varied nib lines, luminous whites and a few confident pools of deep black. A single original anime young woman with a chin-length dancing ink-black bob, one pale crescent-shaped barrette, soft expressive eyes and a subtle, amused smile. Cropped head-and-shoulders three-quarter profile located on the RIGHT of the frame, looking left as a breeze sends one tiny folded paper airplane into the white space on the LEFT. Almost blank white-paper background (one or two short hand-drawn curved motion marks by the plane), tightly composed even at 320 pixels wide. Hair and cuff touched with sparse authentic screentone. Her head is large, eye and expression crystal clear, collar of loose white shirt. Elegant sparse, assured drawing with crisp dark edges. One thin rectangular ink border, a single frame, full bleed page edges. No speech balloons, lettering, panels within panel, stars, scenery, room, furniture, clutter, logos or watermarks. Pure grayscale. Emphasis on her expression, not on props. Request ratio 2:1, e.g. 1792x896.

</details>
