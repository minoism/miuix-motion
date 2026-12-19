# Miuix 配乐工程

两版原始配乐均长 42 秒，按 120 BPM 编排。机械开关在第 1 秒触发，播放键在第 19 秒落重拍，标志在第 38 秒落版。片尾保留 4 秒余韵。两版混音均为 48 kHz、24 位、双声道 WAV。

## 环境

以下各组命令都从仓库根目录开始，在同一个终端中运行。参考环境为 Python 3.12.13。已有虚拟环境时可直接安装 [依赖](requirements.txt)。

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r sound/requirements.txt
```

## 只为当前剪辑准备声音素材

```sh
(cd sound && python render_core.py && python export_foley.py)
(cd chamber && python fetch_samples.py --current)
```

第一步生成 `sound/score.stems.npz`，然后从混音前的独立总线导出 `current/button.wav` 和 `current/air.wav`。两轨均为 48 kHz 双声道 32 位浮点，每声道 2,016,000 个样本。第二步只下载当前剪辑用到的 11 个打击乐样本，约 4.66 MB。后续制作见 [current](../current/)。

## 电子版 · Black Glass

```sh
(cd sound && python render_core.py && python polish.py)
python sound/qcmix.py sound/mix.wav
```

[black.py](black.py) 编排段落，[tones.py](tones.py) 和 [engine.py](engine.py) 生成音色与节奏，[foley.py](foley.py) 和 [soundstage.py](soundstage.py) 合成机械触点、折射和空气声。此版本无需外部采样。若已生成分轨且编曲没有变化，可直接在 `sound` 目录运行 `python polish.py` 调整拟音与母带。默认输出 `mix.wav`，可通过环境变量 `MASTER` 指定文件名。

## 室内乐版 · Nightfall

```sh
(cd chamber && python fetch_samples.py && python piece.py && python dub.py)
python sound/qcmix.py chamber/new.wav
```

[sampler.py](../chamber/sampler.py) 处理钢琴、弦乐和打击乐采样。[piece.py](../chamber/piece.py) 编排声部并生成 `stems.npz` 和采样使用记录 `played.txt`。[dub.py](../chamber/dub.py) 输出完整混音 `new.wav`、纯音乐 `music.wav` 和独立拟音 `fx.wav`。纯音乐与完整混音各有独立的母带处理。

下载脚本会校验 [清单](../chamber/samples.json) 中每个文件的长度和 SHA-256，跳过已通过校验的缓存。全量共 106 个文件，约 141.26 MB，包含当前剪辑用到的全部采样。可在 `chamber` 中运行 `python fetch_samples.py --verify-only` 离线检查，追加 `--current` 只检查打击乐子集。下载缓存位于 `chamber/raw`，请勿混入其他采样。

录音来自 Versilian Studios 的 [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/)，录音师为 Sam Gossner 和 Simon Dalzell。下载脚本锁定[上游版本 4403009](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e)。这些录音适用 [CC0 1.0 Universal](../chamber/VSCO-2-CE-LICENSE.txt)。

## 核验

`qcmix.py` 检查时长、声道和有效样本，报告综合响度、四倍过采样估算的真峰值、左右声道相关性与各标记附近的瞬态。以下为参考环境的实测结果。

| 混音 | 综合响度 | 真峰值 |
| --- | ---: | ---: |
| Black Glass | −13.49 LUFS | −1.51 dBTP |
| Nightfall | −13.47 LUFS | −1.70 dBTP |

WAV、分轨缓存和下载的原始录音可用上述命令重新生成，均不收录进源码仓库。
