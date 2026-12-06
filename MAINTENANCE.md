# 维护暖咖的 GitHub 主页

个人资料页读取公开同名仓库 `MrNine-Jiu/MrNine-Jiu` 默认分支的 `README.md`。生活理念、想做的事和桌边谜题均在该文件维护。正文用第一人称，保留暖咖亲自选定的格言原文。修改从最新 `main` 建分支，验收桌面和手机后发布。[GitHub 主页 README 说明](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)

## 横幅

`scripts/draw_header.py` 用 Python 3 标准库绘制月牙、山脊等高线和通向峰顶的金色小径。开场的字标先描边再显色，格言分两行逐字显示。修改后从仓库根目录运行以下命令，并同时提交 `assets/profile-header*.svg`。

```sh
python scripts/draw_header.py
```

README 使用 `picture` 挑选桌面与手机构图。减少动效时优先选择对应宽度的静态 SVG，直接显示完整格言。动图和静图均随仓库托管。

## 四格漫画与谜题

《借一轮月亮》是为此主页编排的虚构无声短篇，角色并非作者肖像。两张黑白插画使用内置图像生成工具创作。生成后以 WebP 格式保存在 `assets/moon-coffee-1.webp` 和 `assets/moon-coffee-2.webp`。第二页参考第一页以保持角色连贯。更新图片时同步修改 README 的替代文字。

漫画翻页、谜题提示与解法各用 GitHub 原生的 `details` 与 `summary` 实现。验收时检查鼠标、触屏及键盘均能展开和收起，初次打开时保留悬念。

开场的动效节奏参考 XiaoCow666 的主页。将漫画放在个人陈述之后的编排借鉴 lowlighter 主页的视觉小品。[XiaoCow666](https://github.com/XiaoCow666) · [lowlighter](https://github.com/lowlighter)

<details>
<summary>漫画生成提示词 · 第一页</summary>

An original Japanese BLACK-AND-WHITE ANIME CHARACTER MANGA opening page for a silent four-panel story "借一轮月亮" / Borrowing the Moon. Wide double-panel strip around 2.15:1, exactly TWO adjoining framed panels left to right. The protagonist is the unmistakable star of both shots: a charismatic, androgynous young adult anime illustrator with tousled jet-black bob, a small white four-point star hair clip on their left fringe, big expressive manga eyes, loose light jacket over a dark ribbed sweater, canvas satchel with sketch pencils. Stylized Japanese 2D character design, strong expressive eyebrows, lively outlines, deft variable nibs, brush blacks, lush yet clean screentones and authentic printed seinen/slice-of-life manga textures. Left panel: waist-up three-quarter portrait at a café table beside a night window where there is a crescent moon; illustrator looks out at the distant mountain silhouettes, cheek resting on hand, white coffee cup sitting partly on their open sketchbook, warm thoughtful smile. Face large and clearly visible, no tiny background-only figure. Right panel: dynamic close-up on the protagonist's bright surprised eyes and face in upper half, in foreground they lift their white mug, revealing a large imperfect C-shaped coffee-ring stain on the blank sketchbook, and with their other hand pick up a black drawing pen. Their expression changes, a tiny idea is forming. Draw their face, hair clip, hands, notebook and ring clearly at phone sizes. Use an exciting change of angle between frames. Keep the SAME character and proportions, hair and clothing identical. Masterful black/white composition with white gutter, no text whatsoever, no speech bubbles or SFX, no logos or numerals. No resemblance to an existing manga character or actual person; all characters original. Do not reveal what their drawing becomes. Opaque paper background.

</details>

<details>
<summary>漫画生成提示词 · 第二页</summary>

Create the FINAL two panels of the original manga whose opening two panels are in the supplied image. Preserve the exact attractive 2D anime character design: same black bob, star clip, eyes and face, light overshirt over ribbed dark sweater, sketch bag, pen, white mug, spiral sketchbook; match the traditional black ink/screentone art. Two adjoining bordered panels, left to right, landscape approx 2.15:1, same portrait scale and gutter as the opening. Both frames must show the expressive anime protagonist clearly, and not just their hands. LEFT panel: profile of the focused artist leaning in, brow creased, their pen adding a fine crescent outline inside the C-shaped coffee stain, several stars and a mountain ridge on the sketchbook. Quarter view with the drawn crescent quite visible in the foreground; the white mug has been set aside. RIGHT large payoff panel: imaginative double exposure / match cut. The mountains in the drawing have opened into a vast mountain landscape at night, the same character, now a traveler with that same star hair clip, turns in a three-quarter view smiling wide with wind stirring the hair, the satchel and sketchbook held to their chest; a delicate stippled coffee-stain crescent moon hangs clearly in the expansive ink-black sky. At the bottom edge, a curl of sketchbook paper and hint of spiral binding quietly reveal that this journey came out of the drawing. Ecstatic but intimate, asymmetrical composition with real spatial depth. Keep the face readable and beautiful on mobile; no extraneous people. New panels only. No title, no lettering or caption, no numbers, no emoji, no speech balloons, no watermark. Original high-quality monochrome anime, no buildings and no town.

</details>
