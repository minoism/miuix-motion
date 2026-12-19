# 美术素材和纹理图集

直接渲染成片时无需安装字体或下载上游项目。`tools/render.py` 会从 `media/*.bin.gz` 解压缺少的图集，校验后交给 Metal。已有的 `.bin` 优先使用。以下命令都在仓库根目录运行。

## 改一张图

四张封面和三块屏幕都随项目提供了可单独替换的 sRGB PNG。保留原尺寸，换图后运行 `python art/atlas.py` 即可重打包 `media/app.bin`。这一步只依赖 NumPy 和 Pillow。

| 文件 | 尺寸（像素） | 用途 |
| --- | --- | --- |
| [0.png](../scene/covers/0.png) | 1400 × 1400 | Blue Hour，三台设备的主封面 |
| [1.png](../scene/covers/1.png) | 1400 × 1400 | Afterglow |
| [2.png](../scene/covers/2.png) | 1400 × 1400 | Canopy |
| [3.png](../scene/covers/3.png) | 1400 × 1400 | Daydream |
| [phone.png](../scene/screens/phone.png) | 1200 × 2592 | 400 × 864，3 倍图 |
| [desktop.png](../scene/screens/desktop.png) | 2480 × 1600 | 1240 × 800，2 倍图 |
| [tablet.png](../scene/screens/tablet.png) | 1520 × 2000 | 760 × 1000，2 倍图 |

屏幕里的封面已经绘入 PNG。若要让新封面同步出现在设备上，在打包前运行下文的 `panels.py`，或直接修改屏幕 PNG。只改唱片镜头时可沿用现有屏幕。

## 从源码生成

原版使用 Python 3.12 和 Apple Clang。完整构建的依赖版本见 [requirements.txt](requirements.txt)。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r art/requirements.txt
```

### 上游图标和字体

- 图标轮廓来自 [Miuix 的固定版本](https://github.com/compose-miuix-ui/miuix/tree/2341e8195b37c3cee988eb4498c01054c737d8f5) 的 `miuix-icons-symbol`，标志来自同一版本的 `docs/public/Icon.webp`。脚本只读取两处源文件。轮廓解码和曲线还原适配了项目中的可变图标实现，参见 [Miuix 的 Apache 2.0 许可](../licenses/Miuix-Apache-2.0.txt)。
- 本片使用 [小米 MiSans](https://hyperos.mi.com/font/zh/download/) 可变字体 `MiSansVF.ttf`，制作版本为 4.009。代码和数字使用 [JetBrains Mono 2.304](https://github.com/JetBrains/JetBrainsMono/releases/tag/v2.304) 的 `JetBrainsMono-Medium.ttf`。字体文件由各自的发布方提供，仓库内只包含排版结果。

可将上游和字体放在仓库外。以下示例把字体放在与项目同级的 `fonts` 目录。已有上游源码时，直接将 `MIUIX_SOURCE` 指向其根目录。

```sh
rev=2341e8195b37c3cee988eb4498c01054c737d8f5
export MIUIX_SOURCE="$(mktemp -d)"
curl -fsSL "https://codeload.github.com/compose-miuix-ui/miuix/tar.gz/$rev" \
  | tar -xz -C "$MIUIX_SOURCE" --strip-components=1
export MISANS_VF="$PWD/../fonts/MiSansVF.ttf"
export JETBRAINS_MONO="$PWD/../fonts/JetBrainsMono-Medium.ttf"
```

### 构建顺序

以下命令会覆盖相应的工作文件。若换过自定义 PNG，可跳过生成这些 PNG 的步骤。

```sh
python scene/covers/render.py
python scene/screens/panels.py
python art/atlas.py
python art/brand.py all
```

| 要修改的部分 | 修改位置 | 最小重建命令 |
| --- | --- | --- |
| 封面造型、灯光 | [forms.h](../scene/covers/forms.h)、[studio.cpp](../scene/covers/studio.cpp)、[render.py](../scene/covers/render.py) 中的 `THEMES` | `python scene/covers/render.py 0` 只生成 Blue Hour。需要 C++17 编译器，可用 `CXX` 指定 |
| 设备内的文案、布局与封面 | [panels.py](../scene/screens/panels.py) | `python scene/screens/panels.py phone desktop`，需要 `MISANS_VF` 和 `MIUIX_SOURCE` |
| 唱片和屏幕图集 | [atlas.py](atlas.py) | 每次改变 PNG 后执行 `python art/atlas.py` |
| 字标、标题、曲名、URL | [brand.py](brand.py) 的 `typography()`，保留每条 `add()` 的第一个参数以匹配 shader | `python art/brand.py text`，需要两份字体 |
| 可变图标和品牌标志 | [brand.py](brand.py) 的 `names` 和 `icons()` | `python art/brand.py icons`，需要 `MIUIX_SOURCE` |

`render.py` 将封面造型和灯光程序编译到临时目录，按 2800 × 2800 采样，再做高光、降采样和固定种子的颗粒。单独重绘封面无需上游项目和字体。改曲名时同时修改唱片标题和屏幕内文案。

手机卡片在 [assembly.metal](../scene/assembly.metal) 中独立运动。逻辑横边界为 16 和 384，四组纵边界为 148–328、344–564、580–708、724–804，圆角半径 22，底色 `#f5f5f6`。改变这些边界时要同步调整 shader 的 `panels`。

## 检查结果

可单独预览受影响的场景。以下命令在 `build/draft` 中生成唱片、组装和三屏的片段。

```sh
python tools/render.py --draft --scene player --scene assembly --scene device
```

原版构建可用 `shasum -a 256 -c media/atlas.sha256` 核对四份解压后的图集。改图、换字、使用其他字体版本或不同光栅化库后，校验值可能变化。恢复原版时，先备份改动，将自定义的 `.bin` 移出 `media`，并恢复与原版匹配的 `shader/type.idx` 和 `shader/icon.idx`，下次渲染会重新解压。

[texture.py](texture.py) 写入的文件以三个小端无符号 32 位整数记录宽、高、通道数，后接逐行紧密排列的 8 位通道数据。`app.bin` 和 `logo.bin` 为 RGBA，`type.bin` 为单通道有符号距离场，`icons.bin` 的四个通道分别保存 150、330、505、700 四档字重的距离场。文字和图标图集分别与各自的 `.idx` 配套使用。
