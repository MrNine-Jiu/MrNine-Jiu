# 维护暖咖的 GitHub 主页

GitHub 会把公开同名仓库 `MrNine-Jiu/MrNine-Jiu` 默认分支根目录的 `README.md` 展示在个人资料页。正文、项目顺序和作品链接在该文件维护。修改前从最新的 `main` 建分支，先看宽屏和手机预览，再将已验收的版本合入 `main`。[GitHub 的主页 README 说明](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)

## 图像与作品

- `assets/warmcafe.webp` 是为暖咖生成的原创咖啡工作台横幅。公开身份沿用账号上的 WarmCafé / 暖咖与 MrNine-Jiu。
- `assets/harunocho.webp` 是从春野町公开实机主片选取的十秒无声循环。六段镜头起于原片约 8.6、16.2、32.0、49.4、85.3、111.0 秒。`assets/harunocho-still.jpg` 是同构图的首帧，供系统偏好减少动效时显示。两者由本仓库托管，点图进入作品仓库。[春野町原片目录](https://github.com/MrNine-Jiu/harunocho/tree/main/docs/media)
- 新增作品时使用已公开的仓库名、可访问的链接和真实作品画面。配图按正文宽度等比缩放；保留替代文字，并用手机宽度检查标题、链接和静态替代图。

## 更新贡献街景

`scripts/windows.py` 只使用 Python 3 标准库，从 GitHub 的公开个人贡献日历读取日期与活动等级。每列从周日开始，显示最近十二个自然周，当前周尚未到来的日子用较暗的窗格表示。「有活动」按非零贡献等级计天数。确认 GitHub 返回连续的历史日期后，脚本才重绘两张图。

```sh
python scripts/windows.py
```

- `assets/windows.svg` 是桌面版，`assets/windows-mobile.svg` 是窄屏版。两者使用同一组数据；系统要求减少动效时，猫尾动画停下。
- Actions 工作流 `Refresh the contribution street` 每天按 UTC 20:23 调度，也可在 Actions 页手动运行。只有图像内容变化时才提交。网络错误、缺失日期或 GitHub 页面格式变化会使任务失败，已发布的图片仍可显示。
- 工作流使用仓库自带的 `GITHUB_TOKEN`，写权限限于仓库内容。首次发布或调整脚本后，检查 Actions 里的运行结果。若 GitHub 因仓库长期无活动而暂停定时任务，可在 Actions 中重新启用。[GitHub 定时工作流说明](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

## 设计参考

作品介绍借鉴 XiaoCow666 围绕代表项目组织个人经历的做法；统一的横幅与贡献动效参考 ZephyrZ、Daniel Savior 的整页配色，以及 Abdulhamid 和 lowlighter 的贡献可视化。Tim Burgan 的社区棋局是另一种需要读者参与的主页形态。本版的插图、文案与街窗图形均按暖咖的作品另行设计。[XiaoCow666](https://github.com/XiaoCow666) · [ZephyrZ](https://github.com/zyh3699) · [Daniel Savior](https://github.com/lord-saviord1) · [Abdulhamid](https://github.com/abozanona) · [lowlighter](https://github.com/lowlighter) · [Tim Burgan](https://github.com/timburgan)
