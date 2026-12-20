# FORMATION II · 双机编队

**XV85 Enforcer / XV86 Coldstar / Shield Drone** · Blender 5.3.1 · 24 fps

![机库灯光下并肩站立的执行者与冷星，中间是悬浮的护盾无人机](preview/poster.jpg)

两台指挥官机甲采用不同的背部推进结构与前臂武装。摄影棚工程可以单独摆姿、换装、展开装甲。动画工程保留了摄影机、灯光和关键帧，能逐帧查看从关节联动到双机升空的过程。

**[打开摄影棚工程](models/Commander_Studio.blend)** · [96 组部件索引](docs/Module_Guide.csv) · [逐帧镜头表](docs/Timeline80.csv) · [渲染原图](renders/)

## 机体与细节

点击第一排图片查看全尺寸 PNG。第二排展示两套背部结构和无人机的光学组件。

| XV85 · 执行者 | XV86 · 冷星 | 护盾无人机 |
|:---:|:---:|:---:|
| [![执行者前侧](preview/XV85_ThreeQuarter.jpg)](renders/XV85_ThreeQuarter.png) | [![冷星前侧](preview/XV86_ThreeQuarter.jpg)](renders/XV86_ThreeQuarter.png) | [![无人机正面](preview/Drone_Front.jpg)](renders/Drone_Front.png) |
| ![执行者背部](preview/XV85_Rear.jpg) | ![冷星背部](preview/XV86_Rear.jpg) | ![无人机镜头](preview/Drone_Optics.jpg) |

## 在 Blender 中摆姿

1. 下载并打开 [Commander_Studio.blend](models/Commander_Studio.blend)。在场景菜单选择 A 执行者或 B 冷星。
2. 选择名称以 ★ 开头的主控制器，打开「物体属性 → 自定义属性」。手动调整时，将 `Sequence`、`Auto split` 和 `Service` 先设为 0。
3. 调整下表中的控制项。按小键盘 0 切换相机视图，按 F12 渲染当前帧。建议把自己的姿势另存为新工程。

| 想看什么 | 调整方法 |
|---|---|
| 两套武装 | `Arm set` 设为 0 跟随机型，1 选择执行者，2 选择冷星。用 `Coldstar` 切换机体外形 |
| 肩、肘与手掌 | 调整 `Reach`、`Spread`、`Sweep`、`Elbow`、`Wrist` 和 `Palm` |
| 俯身、承重与视线 | `Stance` 联动髋、膝和踝，`Waist` 与 `Tilt` 调整躯干，`Head yaw` 与 `Nod` 调整头部 |
| 浮空无人机 | `Drone kit` 的 0、1、2 对应三套组件。用 `Drone X/Y/Z` 改位置，用 `Pitch`、`Bank` 和 `Heading` 改朝向 |
| 机械拆解 | 逐步把 `Service` 从 0 拉到 1，用 `Guides` 开关引导线。退出相机视图后拉远，便于看到整体 |

## 从网格到最终光照

同一视角下的五个阶段。点击图片可查看各阶段的 1440 × 810 预览。

| 网格 | 白模 | 原色 | 磨损与阴影 | 最终光照 |
|:---:|:---:|:---:|:---:|:---:|
| [![网格](preview/Layers_01.jpg)](preview/Layers_01.jpg) | [![白模](preview/Layers_02.jpg)](preview/Layers_02.jpg) | [![原色](preview/Layers_03.jpg)](preview/Layers_03.jpg) | [![磨损与阴影](preview/Layers_04.jpg)](preview/Layers_04.jpg) | [![最终光照](preview/Layers_05.jpg)](preview/Layers_05.jpg) |

## 动画工程

原作长 80 秒，共 1,920 帧。三个场景各自从第 1 帧编号。下表使用 Blender 工程帧号，剪辑顺序见[镜头与章节数据](docs/Timeline.json)。

| 工程 | 工程帧 | 画面 |
|---|---:|---|
| [XV85_Formation.blend](models/XV85_Formation.blend) | 1–864 | 双机环绕、执行者拆解、核心装配和编队 |
| [XV85_Articulations.blend](models/XV85_Articulations.blend) | 1–173 | 脚部受力、手掌开合、无人机联动 |
| [XV85_Vector.blend](models/XV85_Vector.blend) | 1–883 | 冷星拆解、五阶段材质展示、双机向画面外侧射击和升空 |
| [Action_Clay.blend](models/Action_Clay.blend) | 548–883 | 结尾 14 秒的白模动作预演，与 Vector 工程共用帧号 |

![白模动作预演](preview/clay.jpg)

**动作对照**　把 Vector 和 Action Clay 都切换到第 698 帧，可对照冷星转向时的姿态、重心和机位。结尾有短暂的高亮枪口闪光。

## 资产范围与使用说明

- 五份工程均为静音副本，保留模型、程序材质、灯光和相机。原工程的试听音轨、可选 Python 操作面板、整片视频、剪辑工程与逐帧缓存未包含在内。摆姿使用 Blender 原生自定义属性。
- 模型通过空物体层级和驱动器控制。尚未制作蒙皮骨架、顶点权重或游戏 UV。材质由 Blender 节点生成。移植到游戏引擎前需要选择出场部件、处理绑定和 UV，并烘焙所需的纹理。
- 渲染图供观看，不能直接当作漫反射、法线或粗糙度贴图。机体与无人机按画面比例制作，未按实体模型尺寸校准。
- 部分数据块的追加来源已匿名化为 `//SourceArchive.blend`。这是 Blender 记录的历史来源，场景没有链接到外部模型库。
- [校验清单](SHA256SUMS.txt) 记录本目录内模型、渲染图、预览图与数据表的 SHA-256。

## 项目说明

本项目是基于 Warhammer 40,000 T’au Empire 相关模型参考制作的非官方个人建模练习，与 Games Workshop 无隶属关系。相关名称、标识与角色设计归相应权利人所有。本仓库未对三维模型、渲染图或第三方设计授予开放许可。
