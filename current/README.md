# Motion 配乐

主混音位于 [media/Motion.flac](../media/Motion.flac)。它是已经完成的 42 秒立体声配乐，含机械触点，使用 48 kHz、24 位 PCM。直接渲染视频时无需重建音乐。

## 重做混音

下面的命令从仓库根目录开始，参考环境为 CPython 3.12。首次运行采样脚本会从 MusicRadar 下载三份原始 ZIP，并按 [samples.json](samples.json) 中的 SHA-256 提取本曲使用的 24 个录音。可先将官方原包放入 `current/packs/`，文件名保持不变。脚本只读取匹配的 WAV。原始录音只保留在本地。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r current/requirements.txt
(cd sound && python render_core.py && python export_foley.py)
(cd current && python get_samples.py && python score.py)
python tools/render.py --audio current/Motion.wav
```

如果场景都已渲染，可以在最后一条命令增加 `--mux-only`，直接替换音轨。已经准备好的采样可用 `(cd current && python get_samples.py --verify-only)` 离线检查。

## 编曲入口

- [rise.py](rise.py) 定义鼓、低音、和弦和切片人声。速度为 120 BPM，音高中心为 F♯。人声主句从 3、11、19、27 和 35 秒进入。
- [motion.py](motion.py) 混合音乐和机械触点，控制声场、动态和片尾延音。画面运动曲线独立写在 [timing.py](../tools/timing.py)。
- [score.py](score.py) 重建音乐。原先强调切镜的 On Beat 编曲保留在 [accents.py](accents.py)、[contour.py](contour.py) 和 [onbeat.py](onbeat.py)，使用较早的画面时间表。要单独导出这份混音，准备好前述依赖与采样后执行以下两步。

```sh
(cd chamber && python fetch_samples.py --current)
(cd current && python score.py --on-beat)
```

这会生成 `current/OnBeat.wav`。另外两份配乐和机械触点合成过程见 [sound/README.md](../sound/README.md)。

## 采样来源

- Florian Gouëllo 在 White Bat Recorders 和 Studio CBE 录制的[鼓组演奏](https://www.musicradar.com/music-tech/samples/sampleradar-50-free-retro-inspired-drum-loops-thatll-take-you-back-to-the-70s)
- SampleRadar 的 [Breakbeat 鼓组](https://www.musicradar.com/news/sampleradar-free-breakbeat-samples-1)和[即兴人声](https://www.musicradar.com/news/tech/free-vocal-ad-lib-samples)
- 其他配乐版本使用的 [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) 和 [CC0 文本](../chamber/VSCO-2-CE-LICENSE.txt)

请遵循各来源页面的使用条款。MusicRadar 允许将采样用于音乐，要求不单独再分发原始采样。
