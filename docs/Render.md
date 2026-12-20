# 从三维工程重渲染

以下是原项目的操作记录。在仓库根目录打开 PowerShell。只有时间线导出可脱离配套资产运行。渲染需要在本地 `models` 目录提供 `XV85_Formation.blend`、`XV85_Articulations.blend` 和 `XV85_Vector.blend`。合成需要原帧和 `audio/The_Same_Horizon.wav`，并提前建立 `film` 输出目录。使用下方命令前请将示例路径换成本机目录。

## 先出一帧

本项目在 Windows、Blender 5.3.1 和 NVIDIA OptiX 上制作。批处理需要 Python 3.11 或更高版本。合成阶段还需 NumPy 和带 libass、libx264、AAC 的 FFmpeg，可放在 PATH、通过 `FFMPEG_EXE` 指定，或者使用 Python 包 imageio-ffmpeg。标题使用 Bahnschrift、Consolas 和 Microsoft YaHei。字体替换会影响排版。

把下列两条路径换成实际位置。第一条指向 Blender，第二条指定存放临时文件的新工作目录。在同一个窗口内执行后续命令即可。

```powershell
$env:FF2_BLENDER = 'C:\Tools\Blender\blender.exe'
$env:FF2_HOME = 'D:\RenderWork\Take01'
python -B .\src\render_sequence.py film --list
python -B .\src\render_sequence.py draft E=698
```

`--list` 只核对文件和帧区间。试片会放在 `$env:FF2_HOME\work\draft\E_0698.png`。这张图对应正片 01:12:06，便于检查冷星的转身。出图时使用的倒角和切割缓存仅在该次 Blender 进程里生效，原始工程可继续编辑。

## 单机按顺序出图

| 模式 | 输出规格 | 子文件夹 |
| --- | --- | --- |
| `draft` | 1024 × 576，最多 16 个采样 | `work\draft` |
| `film` | 2560 × 1440，最多 144 个采样，自适应阈值 0.018 | `work\frames` |
| `clay` | 1280 × 720，最多 14 个采样，结尾 336 帧 | `work\clay` |

以下为按需选择的命令。请一次只运行一个渲染进程。若只需一帧或一个片段，可以省去全片渲染。区间包含首尾帧，帧号取自 [Timeline80.csv](Timeline80.csv) 的「工程帧」。F、ST、E 三个源工程各有独立编号。

```powershell
python -B .\src\render_sequence.py film 'F=555' 'E=68,698:702'
python -B .\src\render_sequence.py film F ST E
python -B .\src\render_sequence.py clay
```

白模模式从 `XV85_Vector.blend` 读取相同动作并覆盖外观，保留灯光与运动特效。若想单独修改已交付的白模版本，请从 Blender 直接打开 `Action_Clay.blend`。

- 逐帧 PNG、日志和缓存均位于指定工作目录下。完整重渲染建议预留至少 25 GB 临时空间。工作卷剩余空间小于 9 GiB 或 Windows 的 C 盘剩余空间小于 512 MiB 时，脚本会在检查点停止。
- 每帧写完后检查文件头、分辨率、末尾标志和机位，再提交到输出目录。批次最多 12 帧。在 `work` 下新建名为 `PAUSE` 的空文件，完成当前批次后暂停。改名为 `PAUSE.off` 后重跑同一命令可续渲。日志在 `work\logs`。
- 同一工作目录内已有的完整帧将被跳过。改变材质、动画、相机或工程版本时，切换到新的 `FF2_HOME`，避免混用两版。命令行脚本会在单独的 Blender 进程中打开工程，先保存希望参与渲染的改动。

## 从完成的序列合成

以下命令分别生成有标题版、无字版和白模版。前两条共用一套彩色原帧。白模命令只使用 `work\clay`。合成时会读取项目内的完整混音。

```powershell
python -B .\src\cut.py film frames Take02
python -B .\src\cut.py clean frames Take02
python -B .\src\cut.py clay clay Take02
```

新文件保存在项目的 `film` 文件夹，名称附带 `_Take02`。再次合成请换个后缀。脚本依次核查帧数、画幅、章节、声音长度和混音偏差，再写入目标位置。原先剪辑工程与放映页仍指向原版。整片使用 H.264 High、Rec.709、恒定 24 fps 和 48 kHz 立体声 AAC。

返回[使用说明](../README.md)。

