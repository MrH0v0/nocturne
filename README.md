# 最后一道刻痕 · NOCTURNE

一名屠龙者在暴雨中寻找下一只飞龙。第三声提示过后，雷达空扫。他抬起头，另一名飞行员正倒悬着看他。

![暴雨中的追猎](stills/storm.jpg)

**[观看或下载正片](https://github.com/MrH0v0/nocturne/releases/download/v1.0.0/Nocturne_Reprise.mp4) · [下载完整 Blender 工程](https://github.com/MrH0v0/nocturne/releases/download/v1.0.0/Nocturne_Reprise_Project.zip) · [文件校验](SHA256SUMS)**

44 秒，24 fps，2880 × 1296。全部 1,056 帧由 Blender Cycles 渲染。故事与飞行器表现为虚构创作。

## 打开工程

Git 保存制作脚本、分镜、剪辑表和文档。请从 [Releases](https://github.com/MrH0v0/nocturne/releases) 取得含模型、贴图、体积云、成片、声音分轨和脚本的完整工程包。解压后保留文件夹结构。制作环境为 Blender 5.3、Python 3.11 和 FFmpeg。

| 目的 | 打开文件 |
| --- | --- |
| 改动模型、表演、相机和照明 | `Nocturne_Reprise.blend`，打开定位在第 1002 帧。Shift + 左方向键回到片头 |
| 调整七个镜头和七条分轨 | `Nocturne_Cut.blend`，见 [剪辑说明](CUT.md) |
| 查看角色模型与材质 | `Portraits.blend`，独立棚拍场景 |
| 对照各镜头使用的工程与参数 | [制作说明](PRODUCTION.md) 和 [渲染清单](takes.json) |

在解压出的工程根目录运行以下命令。第一条检查原始文件，第二条在 CPU 上试渲两张 960 × 432 小图。请确保 Blender 在 PATH 中，或将 `blender` 替换成可执行文件的路径。

```sh
python source/scripts/reprint.py --verify
python source/scripts/reprint.py --blender blender --frames 604-605 --edited --preview --cpu 4 --execute
```

默认按制作时的分镜场景复渲。编辑整合后的主场景时请使用 `--edited`。16.87 GB 原始逐帧缓存未附，使用缓存提取命令需要已有的底片。重新渲染无需原缓存。

![面罩下的空扫](stills/echo.jpg)

## 三处剪接

- 第 219 和 261 帧相隔 1.75 秒。对照弧形面罩上的琥珀色光点与下一次空扫。
- 第 604 帧的双眼在下一帧接上幻象的两颗主瞳。镜头拉开后，舱框仍然在同一侧。
- 第 852 帧的眼中白光接到云后太阳。仍在倒飞的飞机从云中现身，在镜头前翻正。

![云外的机身反光](stills/daylight.jpg)

## 使用与署名

原创代码采用 [MIT](LICENSE)。原创模型、动画、影片、剧照和声音采用 [CC BY-SA 4.0](LICENSE-ART.txt)。请署名 **MrH0v0 · NOCTURNE**，附来源、许可链接并注明改动，公开分享改编作品时沿用相同许可。第三方资产适用各自的条款，详见 [署名说明](NOTICE.md) 和 [素材清单](credits/SOURCES.md)。

