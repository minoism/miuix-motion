# Miuix Motion

[观看或下载成片](https://github.com/minoism/miuix-motion/releases/latest/download/Miuix-Motion-1080p60.mp4) · [发布页](https://github.com/minoism/miuix-motion/releases/latest) · [Miuix 组件库](https://github.com/compose-miuix-ui/miuix)

一颗开关亮起，变成字标里的圆点。播放图标穿过一组玻璃圆角，落在播放器上。唱片的进度条旋转成均衡器，最后展开为三块屏幕。

[![Miuix Motion 的六个镜头](docs/frames.jpg)](https://github.com/minoism/miuix-motion/releases/latest)

全片 42 秒，共 2,520 帧。使用 Metal 生成镜头，以 1920 × 1080、60 fps、Rec.709 输出。配乐与机械触点以 48 kHz 双声道混合。

## 渲染

在支持 Metal 的 Mac 上准备 Xcode 命令行工具、Python 3.10 或更高版本，以及包含 `libx264` 的 FFmpeg 和 ffprobe。仓库包含预制纹理和无损混音，渲染主片只用到 Python 标准库。

```sh
git clone https://github.com/minoism/miuix-motion.git
cd miuix-motion
python3 tools/render.py --audio media/Motion.flac
```

成片保存在 `build/1080p/Miuix.mp4`。加入 `--draft` 可在 `build/draft` 快速预览 640 × 360 版本。省略 `--audio` 可输出无声版本。

修改局部时，保留其他已渲染的镜头。以下命令只重算玻璃和唱片，然后重新合片。

```sh
python3 tools/render.py --scene glass --scene player
python3 tools/render.py --mux-only --audio media/Motion.flac
```

## 工程导览

[时间表](tools/timing.py) 用每个镜头的控制点把成片时间映射到场景时间。镜头按连续时间取样，调速后仍会重新计算光线、景深和运动模糊。

| 时间（秒） | 场景 | 画面 |
| --- | --- | --- |
| 0 – 5.50 | [pulse](scene/pulse.metal) | 微距开关、阵列、字标 |
| 5.50 – 11.25 | [symbol](scene/symbol.metal) | Kotlin、可变图标 |
| 11.25 – 15.50 | [curve](scene/curve.metal) | 连续圆角、玻璃堆栈 |
| 15.50 – 21.25 | [glass](scene/glass.metal) | 折射、播放键和控件 |
| 21.25 – 25.50 | [player](scene/player.metal) | 唱片、封面、动态色 |
| 25.50 – 29.50 | [assembly](scene/assembly.metal) | 均衡器、手机装配 |
| 29.50 – 34.50 | [device](scene/device.metal) | 三屏展开、平台字样 |
| 34.50 – 42 | [finale](scene/finale.metal) | 多层标志、片尾 |

- [渲染器](tools/film.mm) 在运行时编译 Metal 场景。[公共着色器](shader/) 处理取样与后期。
- [美术制作](art/README.md) 包含重绘封面、替换屏幕、修改排版和生成图集的步骤。
- [配乐工程](current/README.md) 包含 120 BPM 的主混音、采样清单和来源。其余配乐与拟音见[声音设计](sound/README.md)。

## 素材与署名

Miuix 标志、图标与组件设计来自 [compose-miuix-ui/miuix](https://github.com/compose-miuix-ui/miuix/tree/2341e8195b37c3cee988eb4498c01054c737d8f5)。本片对图标和标志进行了栅格化、材质与动画处理，相关上游内容遵循 [Apache 2.0](licenses/Miuix-Apache-2.0.txt)。排版、鼓组、即兴人声及其他录音的来源分别列在[美术说明](art/README.md)和[配乐说明](current/README.md)中。原始字体文件与采样包不随仓库分发。
