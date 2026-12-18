# 最后一道刻痕　／　NOCTURNE　·　REPRISE

44 秒，24 帧／秒，1,056 帧。六处剪切，七个连续镜头，十一个叙事标记。画幅 20∶9，成片 2880 × 1296。Blender 5.3.0 与 Cycles。

**播放正片**　打开 `Nocturne_Reprise.mp4`。耳机与环绕声版本、ProRes 母版和上下对照版另存于交付目录。

追猎飞龙时，头盔里响了三次提示音。最后一次和视窗上的光点同时亮起。等下一圈扫过，亮点和声音都没回来。屠龙者抬眼，在头顶看见一架倒飞的 J-36。两双眼睛隔着两层舱盖对上，长指才开始合拢。

从那一刻到他闭眼，怪物都是屠龙者眼中的同一架飞机。视窗的白点接上云后的太阳，机身带着尚未翻完的角度出云，在日光里翻正，斜向掠过镜头。

## 打开工程

**只改节奏和声音**　打开 `Nocturne_Cut.blend`。这是单独的剪辑台，七个镜头和七条声音分轨可以直接调。片源、剪辑台和审片页一起放在包的顶层。详见 `CUT.md`。画面来自正片 MP4。需要调色时，可以用 `CUT.md` 里的命令另建一份以外置 ProRes 母版为源的时间线。

**看三维时间线**　完整解压后，打开 `Nocturne_Reprise.blend`。启动画面是第 1002 帧。数字键盘 0 进入相机视图，Shift 加左方向键回到开场。主场景含一条声音、十一个分段标记和独立的表演提示。第 85、421、685、745 帧从前一个标记继续运镜。快速预览请播放另交付的 MP4。直接在视窗里播放高密度网格、体积和毛发可能跟不上 24 帧／秒。

**看模型**　打开 `Portraits.blend`。默认是第 49 帧的双人肖像。在大纲视图展开 FR 和 CN 两组，分别查看眼周、视窗、面罩软管、头盔、服装。按 F12 可以渲染静帧。棚内使用从早期场景第 261 帧和第 505 帧求值的角色网格，重新摆姿和布光，保留独立零件和材质。表情固定在取样时刻。后续的三维眉毛、角膜反射、泪线及眨眼、呼吸和转头的可动控制请到主场景查看。棚拍的相机运动是额外的模型展示，不剪入剧情。

| 棚拍帧段 | 镜头 |
| --- | --- |
| 1–96 | 双人肖像，前后错位的侧光 |
| 97–168 | 屠龙者的帽壳、视窗、耳罩及法国标识 |
| 169–240 | 倒悬飞行员的深蓝头盔与中国标识 |
| 241–288 | 面罩、连接扣、织带与密封圈 |
| 289–336 | 角膜反光、虹膜、眼睑与玻璃表面 |

**改画面**　先另存一份工作副本。在 `Nocturne_Reprise.blend` 里可以查看完整时间线，改机位、动作、光线和表情。其余版本保留了各段实际印片时的模型与渲染设置。默认重渲会按下表自动切换。修改主工程后要加 `--edited`，该模式从主工程读取所有画面。

| 成片各段的渲染来源 | 帧段 | 帧数 |
| --- | --- | --- |
| `Nocturne_Final.blend` | 1–56、301–444、685–779，机身刻痕、舱框和幻视 | 295 |
| `Nocturne_Cinema.blend` | 57–216，受伤的飞龙和云中闪电 | 160 |
| `Nocturne_Echo.blend` | 217–300，唯一的回波消失，抬眼 | 84 |
| `Nocturne_Reel.blend` | 445–540，倒悬对视和手部遮挡 | 96 |
| `Nocturne_Mirror.blend` | 541–604、821–852，面罩中的手和最后一次眨眼 | 96 |
| `Nocturne_Online.blend` | 605–684，异瞳与后拉 | 80 |
| `Nocturne.blend` | 780–820、853–887，幻视全景与破云 | 76 |
| `Nocturne_Reprise.blend` | 888–1056，翼上凝雾、翼尖尾迹和掠过 | 169 |

`takes.json` 保留各帧段实渲时的采样与体积参数。为新版本另设 `--out`，防止旧帧被误用。保留 `weather/` 相对路径，七个体积文件从这里载入。主场景贴图和 44 秒混音已打包。没有外部下载步骤。

## 叙事与检查点

| 帧 | 时间段／秒 | 观察位置 |
| --- | --- | --- |
| 1–84 | 0–3.5 | 沿旧漆和记号退开，镜头升向座舱 |
| 85–216 | 3.5–9 | 双座屠龙者、前方飞龙与云内闪光 |
| 217–300 | 9–12.5 | 第 219 帧最后一次回波，第 253 帧琥珀色光点熄灭，第 261 帧抬眼 |
| 301–420 | 12.5–17.5 | 保留舱框和头盔，393 帧确认相对方位 |
| 421–540 | 17.5–22.5 | 沿同一条视线靠近倒悬座舱，505 帧对视，531 帧手指交错 |
| 541–604 | 22.5–25.17 | 先在弧形视窗上接住上一镜的手影，眨眼后再见两侧的反射 |
| 605–684 | 25.17–28.5 | 剪点前后双眼位置相接，瞳孔收窄，后退显出指爪和面孔 |
| 685–744 | 28.5–31 | 长指收拢，面孔被遮住，镜头持续退开 |
| 745–820 | 31–34.17 | 屠龙者头盔回到角落，露出上方整幅翼膜 |
| 821–852 | 34.17–35.5 | 回到他眼中，火光变冷，眼睑闭合，雷光点亮面罩 |
| 853–1056 | 35.5–44 | 云中闪电，倒飞的原机穿过云层。翻滚时凝雾顺着翼面散去，机身从镜头右侧掠出 |

开场的飞龙可在 `Last wyvern` 下找到。搜索 `Strix` 查看翼膜、烧灼边缘、细血管、鳞片和下颌。左右翼分别是一张连续曲面。第 156 帧的雷光穿过翼膜。屠龙者的三段表演共用同一套 `Limen` 眉毛与眼表模型。用 `anchored filaments` 找到逐根眉毛，用 `liquid rim` 查看泪线反光。

在第 445 至 540 帧，机位沿着视线继续靠近。第 505 帧对焦在倒悬飞行员双眼之间，随后焦点移到挡住他的长指。搜索 `Optical   /   moving horizon` 可查看两片角膜的反射材质。

第 604、605 帧的视线匹配可以在 `qa/main_scene.json` 的 `objective_match` 中复核。以 2880 × 1296 的画幅计算，双瞳中心相差约 0.03 和 0.27 像素。这里量的是三维中心投影。反射、高光、睫毛与弯曲的面罩都会改变人眼感受到的明暗边界。第 614 帧两颗主瞳收成竖缝，第 644 帧黑色面部结构的中心进入画框。搜索 `Prism` 检查虹膜沟、透明角膜和瞳孔形态键，`Lamina` 是暗孔边缘的皱褶。

幻视和现实共用 `VESPER` 运动基准。用 `MIRAGE` 查找幻视根对象，`Gesture · ` 查找长指的格架控制。眼周的 `Performance`、`Acting` 与 `Tear` 对应皮肤、表情和下睑边缘。耳片、包边和外套可从 `Habit`、`Twill` 找到。飞机和怪物是为镜头设计的虚构造型。国籍标识仅用来区分角色，飞龙记号、恐惧和幻象是剧情元素。

## 视窗里的光点和扫线

在主场景中搜索 `Parhelion`。曲线灯组只沿反射光路出现，弧形面罩会拉伸它的边缘。`one bright return` 是唯一的琥珀色光点，`sweep` 控制扫线。`Echo under glass` 限定眼周受到的间接亮光。它们都是为虚构场景设计的光效。

第 219 帧和第 261 帧相隔 1.75 秒。对照面罩左半边的倒影和右半边的眼睛，第二圈没有新的目标提示。

## 最后七秒的空气

在主场景中搜索 `Halation`。左右翼尖各有四股细丝，取此前机翼的空间位置塑形。每侧的绝对形态键有 86 个采样时刻。第 888 帧开始逐渐交接，第 902 帧旧尾迹隐藏。每侧另有三层薄雾曲面。

搜索 `suspended ice` 的材质，节点 `Condensation` 控制机翼上方的两团体积雾。滚转经过太阳时，近翼和远翼透出的颜色不同。加快或延长翻滚后，如果尾迹离开翼尖，请从改过动画的 `Nocturne_Echo.blend` 重新运行尾迹脚本。

这些是按镜头制作的三维效果，轨迹留在场景内，可直接修改。雾的强度和散开速度由美术曲线控制。

`qa/signal.json` 从编码完成的影片读取颜色与提示音。第 219 和 261 帧只检查扫描仪附近的椭圆区域。声音检查使用一个短时窗，测量三次提示音和下一次空扫时相同频率的分量，不能用来推断整个声场的响度。

```powershell
python -X utf8 source/scripts/check_signal.py Nocturne_Reprise.mp4 SignalTest.json
```

## 单独重建新镜头

完整工程已经包含全部几何体与动画。需要调整参数时，在解压目录运行下列命令。使用工作副本，示例中的新文件名必须尚未使用。修改画面后，可以用 `director.py --open` 指向新的 `.blend` 文件重渲。

```powershell
$blender = 'blender'
& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/parhelion.py -- --root . --source Nocturne_Cinema.blend --write TestEcho.blend --brightness 20 --radius 0.851
& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/slipstream.py -- --root . --source TestEcho.blend --write TestWake.blend --mist 0.419 --tip 1.126 --span 1.362 --vapour 0.865
& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/print_mix.py -- --root . --source TestWake.blend --write TestReprise.blend
& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/optics_test.py -- --open TestReprise.blend --out TestOptics.json
```

`qa/optics.json` 记录实际主场景每一帧的扫线角度、回波亮度与观察位置。还记录出云时翼尖与尾迹起点的三维距离。画面中最终可见的倒影仍受玻璃角度、遮挡与场景照明影响。


## 逐帧审片

先用普通播放器连续看一遍 `Nocturne_Reprise.mp4`。需要检查初剪和修订版的差别时，播放外置的 `Nocturne_Reprise_AB.mp4`。上方是初剪，下方是同一时刻的修订版，声音取自修订版。两幅画面使用同一时码，均缩小到 1280 × 576 以便同时观看。比较材质请用原画幅正片。第 85、421、685、745 帧可检查原本的切点是否已连续运动。第 604 至 605 帧盯住两只眼睛的位置，接着观察第 614 帧的瞳孔。第 821 帧切回屠龙者。第 852 到 853 帧用面罩反光衔接太阳。最后看右侧画框，机头离开后是否又退回来。

在交付目录中，将 `Nocturne_Reprise_Review.html` 与 `Nocturne_Reprise.mp4`、`Nocturne_Portraits.mp4` 放在一起，用桌面浏览器打开 HTML。若浏览器不允许自动读取相邻媒体，可用页面上的“打开文件”选择对应视频。正片和角色棚拍有独立的播放位置。点击缩略图会停在相应关键帧，按住 Shift 点击从该镜头起点播放。按左右方向键逐帧，按 1 看原寸，按 2 放大，按 0 看完整画面。时间码从零开始，面板帧号从 1 开始，与 Blender 一致。片源和缩略图均可离线使用。直接用视频播放器打开 MP4 也可以观看。

## 声场与播放

`Nocturne_Reprise.mp4` 和外置 ProRes 采用含回波的立体声。外置 `Nocturne_Reprise_Theatre.mkv` 复用正片画面，有 11 个章节和三条可切换的 48 kHz、24 位 FLAC 音轨。默认播放第一条。播放器不能选择音轨时，可直接用包内独立的 WAV 同步剪辑，三版从第 1 帧同时起。

| 监听方式 | 文件 | 设计 |
| --- | --- | --- |
| 耳机 | `sound/space/Nocturne_Headphones.wav` | 右侧振翅，抬头时风压升高，眼前的呼吸保持贴近，片尾声源扫向右后。使用普通双声道耳机，避免另加虚拟环绕。 |
| 立体声 | `sound/Nocturne_Reprise.wav` | 成片混音，供普通音箱和日常剪辑用。 |
| 5.1 | `sound/space/Nocturne_51.wav` | 声道依次为左、右、中、低频效果、左后、右后。中置突出呼吸，闭眼时压低后方声场，雷响时再打开。 |

两个新版本都直接读取 `sound/dubs/` 下的七条分轨。耳机版使用 [Bill Gardner 与 Keith Martin 在 MIT Media Laboratory 测量的 KEMAR 响应](https://sound.media.mit.edu/resources/KEMAR.html)。左右耳脉冲随镜头运动交叠，使用固定听者朝向，无头部跟踪。个人耳形与耳机频响会影响对高度和前后的感受。5.1 没有独立高度声道。重新输出时可在工程根目录运行以下命令，需要 NumPy、SciPy、FFmpeg 和 FFprobe。

```powershell
python -X utf8 source/scripts/listening.py --out renders/new_space
python -X utf8 source/scripts/theatre.py --space renders/new_space renders/new_screening.mkv
```

第二条以随包正片为源，不重新压制画面。如果你已经改了剪辑，还要用 `--movie` 和 `--stereo` 指定新影片和立体声。该脚本的标记和校验按 44 秒、24 帧、七个镜头设置。改变片长时也要修改时间标记和声音。原版的波形响度、左右耳方向测试和封装后的逐帧校验见 `qa/listening.json`、`qa/theatre.json`。

## 从这台电脑直接取出原始画面

想逐像素检查视窗、眼睑、倒影与蒙皮时，可以从制作缓存取出成片所用的 16 位 RGB PNG。每帧已经过 AgX 显示变换，属于显示用底片，不能当作线性 EXR。下方命令在解压后的工程根目录运行，使用 Python 3.11 或更高版本。

```powershell
$cache = '.\local-cache'
python -X utf8 source/scripts/originals.py $cache
python -X utf8 source/scripts/originals.py $cache --frames 156,261,393,505,531,579,604,605,614,716,794,836,1002 --copy-to renders/originals
```

第一条只读检查会核对全部 1,056 帧与成片清单的 SHA-256。第二条把十三张原帧复制到新目录。去掉 `--frames` 和后面的帧号列表可提取全部底片，复制前看第一条命令显示的总字节数并留足空间。遇到同名旧版，脚本只认成片对应的摘要，遇到已有的目标文件会停止。缓存不在 ZIP 中。如果缓存已经移走，请将第一行换成新位置。若在另一台电脑上只有本工程包，可按下节重新渲染。

## 重渲指定画面

在解压所得的 `Nocturne_Reprise_Project` 目录中启动 PowerShell。以下命令假设 Blender 已在 PATH 中。换电脑时，把第一行换成本机 Blender 的完整路径。Python 使用 3.11 或更新版本。Blender 内部脚本使用自带的 Python 和 NumPy。无需打开自动执行权限。

```powershell
$blender = 'blender'
python -X utf8 source/scripts/reprint.py --verify
python -X utf8 source/scripts/reprint.py --frames 156,261,393,505,531,579,604,605,614,716,794,836,1002
python -X utf8 source/scripts/reprint.py --frames 261,505 --execute --preview --cpu 4 --blender $blender
```

第一条 Python 命令校验包内文件。修改文件后，原来的摘要自然会不一致。第二条只列出计划，第三条把两张测试图写到 `renders/locked_preview/`。完整精度重渲使用下面的命令。默认选用 NVIDIA OptiX，在其他设备上可加 `--cpu 6`。不同设备、降噪器和 Blender 版本可能带来像素差异。

```powershell
python -X utf8 source/scripts/reprint.py --frames 1-1056 --execute --resume --blender $blender
python -X utf8 source/scripts/master.py renders/locked_full take sound/Nocturne_Reprise.wav renders/Nocturne_Reprise --eye-cut --mov --proof
```

合成需要有 `ffmpeg` 和 `ffprobe` 的环境，以及装有 NumPy 的 Python。合成会在同名路径写入 MP4、MOV 和校验 JSON，保留旧版时请给最后一个参数换文件名。预留至少 30 GB 给整套底片和输出。断点续渲会读取已有 PNG 的尺寸、位深和结束标记。修改场景后换新的 `--out` 目录，避免混用旧帧。正片直接使用场景渲染的 16 位 PNG 编码，不做画面拉伸、补帧或速度重映射。

## 只改一个镜头，保留其他画面

想调对视的时间或反光时，先在 `Nocturne_Reprise.blend` 的工作副本中改好相机或材质并保存。下面的命令从该文件重渲 445–540 帧。其余 960 帧按清单校验后从原缓存直接读取，省去重渲和复制。每次试剪换一组新的输出名。这里用的 `$cache` 和 `$blender` 是上文的本机路径。

```powershell
python -X utf8 source/scripts/reprint.py --edited --frames 445-540 --out renders/review01 --execute --blender $blender
python -X utf8 source/scripts/master.py $cache take sound/Nocturne_Reprise.wav renders/review01/recut --from-cache --replace 445 540 renders/review01/edit_full --proof
```

要改几段可以重复传入 `--replace 起帧 末帧 目录`，帧号含两端，各段不能重叠。每张新画面都要是 2880 × 1296 的 16 位 RGB PNG。新画面中至少一张必须与成片对应画面不同。清单不完整、底片损坏、误用预览图或输出路径已有文件时会停止。新文件旁的 JSON 在 `changed_frames` 列出实际不同的帧号。仅改混音时，把第三个位置参数换成 44 秒的 WAV，去掉 `--replace` 和后面的三个值。若要同时输出 ProRes，再加 `--mov`。

## 单独调用渲染器

从主场景挑一张更精细的静帧，并指定新的输出名。正式渲染预设包含运动模糊，静帧预设使用更短的快门。

```powershell
& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/director.py -- --open Nocturne_Reprise.blend --dest renders/stills --name portrait --frames 505 --preset still --width 3840
& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/gallery.py -- --frames 49,139,187,267,307 --out renders/model --width 1920 --samples 96 --cpu 6
```

需要看布线和结构时，可以在 Blender 内打开局部视图与线框叠加。给棚拍命令再加 `--clay --name clay` 会临时使用素模材质，并隐藏外视窗、附着在镜片上的细划痕和借助透明贴图成形的眉片，保留眼球光学材质、毛发及边缘走线。这个选项不保存对原场景的更改。棚拍命令默认只用 CPU，`--cpu 0` 可启用 OptiX。

## 重现棚拍短片

模型棚有独立的 14 秒短片，1920 × 1080，24 帧／秒。镜头由远到近，最后停在眼睛。人物摆在确定的姿态，镜头沿人物移动。这一段的声音使用单独的铜管、弦音与机械节奏。运行下面两条命令可从独立场景重渲 336 个画面，再与 `sound/Portraits.wav` 合成。单独运行 `python -X utf8 source/scripts/miniature.py renders/Portraits_new.wav` 可以生成新的配乐副本。

```powershell
& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/gallery.py -- --frames 1-336 --out renders/portrait_film --name film --width 1920 --samples 34 --minimum 10 --threshold .019 --cpu 8 --resume
python -X utf8 source/scripts/master.py renders/portrait_film film sound/Portraits.wav renders/Nocturne_Portraits --portraits --proof
```

## 4K 细节图

下面的棚拍原图和素模图沿用 14 秒棚拍的相机及姿态。正片剧照保留 20∶9 画幅，并缩短快门以便观察动作中的细节。视频本体的分辨率见开头。第 505 帧有两个机位。文件名含 `Contact` 的早期剧照取景较宽，`Meeting` 为正片使用的近景。最后一条命令使用正片机位。 先前的 4K 剧照包在回波与新尾迹制作之前完成。以此版为准时，使用下面最后一条命令可从新版主场景单独输出剧照。

```powershell
& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/gallery.py -- --scene Portraits.blend --out renders/detail --name studio --frames 49,139,187,267,307 --width 3840 --samples 176 --minimum 25 --threshold .008 --cpu 8
& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/gallery.py -- --scene Portraits.blend --out renders/detail --name sculpt --frames 139,267,307 --width 3840 --samples 128 --minimum 24 --threshold .0085 --clay --cpu 8
& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/director.py -- --open Nocturne_Final.blend --dest renders/detail --name hero --frames 261,579,505,716 --preset still --width 3840 --samples 296 --minimum 40 --threshold .006 --rate .72 --volume-bounces 2 --cpu 8
& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/director.py -- --open Nocturne_Reprise.blend --dest renders/detail --name reel --frames 156,219,261,393,505,513,534,579,604,605,614,794,836,932,1002 --preset still --width 3840 --samples 296 --minimum 40 --threshold .006 --rate .72 --volume-bounces 2
```

## 声音、脚本与验证范围

- 成片使用 `sound/Nocturne_Reprise.wav`。初剪 `Nocturne_source.wav`、闭眼反打版 `Last_blink.wav` 与上版 `Nocturne.wav` 保留供对照。四者都是 48 kHz、32 位浮点立体声。`sound/dubs/` 里是七条同步成片分轨，包含风声与飞龙、雷、座舱雨水与回波、呼吸、幻象、弦乐合唱与刻痕动机。可独立调整。各轨已包含音量变化和母线动态处理，默认增益相加可还原混音。`sound/premix/` 保留母线处理前的早期素材。
- 用 NumPy 和 SciPy，运行 `python -X utf8 source/scripts/score.py --reconstruct --eye-cut --picture qa/wings.json --from-stems sound/premix --dest renders/new_mix` 可重建成片混音和分轨。`qa/mix.json` 记录翼尖相对身体下行最快的四帧及对应声像。第 156 帧的鸣叫在异瞳段降调回响。反打前先进入呼吸声，闭眼时保留低频，掠过的风声从左移向右。 `echoes.py` 将前两次提示音放在第 134、176.5 帧附近，最后一次对在第 219 帧。绿色扫线再转完一圈时只有轻微的接触声。
- 要重建修订版摄影机，可以在副本中执行 `& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/raccord.py -- --source Nocturne.blend --write Recut.blend`。文件名须是同目录中尚不存在的名字。它读取初版，写入运镜、动作、反射及新混音。
- 在同一份副本中运行 `& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/matchcut.py -- --write Alternate.blend` 可以重建最终的瞳孔反打。默认从随包的 `Nocturne_Final.blend` 读取相机，写入眼部细节、变焦、景深与旋转。
- 运行 `& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/recognition.py -- --write Recognition.blend` 可从 `Nocturne_Online.blend` 重建对视镜头。它写入近景相机轨迹、角膜反射和焦点转移。
- 运行 `& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/limen.py -- --write Blink.blend` 可从 `Nocturne_Reel.blend` 重建眼周近景。随后运行 `& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/spill.py -- --source Blink.blend --write Mirror.blend`，把上一镜的手影延续到飞行员的视窗上。运行 `& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/moult.py -- --write NewAct.blend --dub` 可从 `Nocturne_Mirror.blend` 重建飞龙。以上命令默认都从随包保留的相应版本读取输入。
- `source/scripts/director.py` 以 `Plate.blend` 为早期造型和姿态底稿，再由 `edit.py` 组织长版。若要实验性地重新搭建时间线，在副本中使用 `--reset --write Rebuilt.blend`，不传 `--open`。它会重新求值脚本，会与锁定分镜存在差异。重渲成片不需要重建。
- `qa/main_scene.json` 是主场景的逐帧检查，含摄影机、翻转、服装、头枕和代表帧的可见三角面统计。其中的 `reverse` 记录 541 至 604 帧手影、反射亮度及局部灯光。`qa/ocelli_scene.json` 对应异瞳段的来源场景。`qa/palms.json` 是幻视段 248 帧的网格投影抽检。每根长指取指尖及九个指腹采样点，无投影命中处保留空值。检测没有覆盖所有网格两两之间的碰撞。
- `qa/brows.json` 取三个近景的 180 帧，在变形后的皮肤表面检查 3,091 根眉毛的根部。距离沿局部外法线计算，负值表示根部埋入皮肤。`qa/wings.json` 检查左右翼网格连通性、接缝、随动和雷光时刻。可用 Blender 后台分别运行 `source/scripts/roots_test.py` 和 `source/scripts/wing_test.py`，附带 `-- --open Nocturne_Reprise.blend --out 新报告.json` 重测。 `qa/wings.json` 取自第 57–216 帧实际使用的飞龙场景，供声音同步。`qa/scene_wings.json` 为新版主场景的检查。
- `qa/portraits.json` 记录独立模型棚的服装分组、网格统计、取景点和场景摘要。`qa/portrait_movie.json` 对应棚拍短片。分组数字依次为对象数、顶点数、三角面数。统计按场景求值后的可见对象计，曲线和重复使用的几何都会计入。
- `qa/frame_log.csv` 和 `takes.json` 来自实际渲染日志。采样数是自适应采样上限。`qa/master.json` 记录实际底片摘要、成片时长、解码结果和画面变化最大的候选帧。`--proof` 还会逐帧核对时间戳，按目标视频的色彩和位深转换比较底片与解码画面的 SSIM，同时逐声道测量原始混音和成片的相关性。这些数字反映编码误差。原始 PNG 底片未放入工程包。
- `qa/Nocturne_Workprint_motion.json` 和 `qa/Nocturne_Reprise_motion.json` 分别记录初剪与成片的 1,055 对相邻画面。可用装了 NumPy 和 OpenCV 的 Python，运行 `python -X utf8 source/scripts/scan_edit.py 影片路径 分析结果.json` 重算。局部运动拟合受遮挡、模糊、闪光影响，不能代替观看。 `qa/edition.json` 标出新增镜头和来源，`qa/cinema_master.json` 是上版底片索引。
- 素材、许可与体积资产的准备方法见 `credits/SOURCES.md`。用户提供的概念画没有被用作成片背景或纹理。
