# 制作素材

项目按对话提供的构图、配色、角色关系和幻视意象制作。原参考图不在此包中。画面来自 Blender 场景，本片的配乐和音效由 `source/scripts/score.py` 合成。角色使用了下列公开资产，另做面部表演、镜片、密封圈和织物等细节。

| 原素材 | 工程内用途 |
|---|---|
| [Flight Helmet · Khronos glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/FlightHelmet) | 取部分面罩、软边及固定件网格重新适配演员。网格与 UV 存在 `source/cast/costume.npz`，三套颜色、法线及材质贴图随包提供。 |
| [MakeHuman · 系统素材包](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html) | 取眼周、眼球和眉毛的网格与 UV，适配两名近景角色。两组皮肤、一张眉毛及两种虹膜贴图在 `source/cast/`。 |
| [Poly Haven · Wasteland Clouds (Pure Sky)](https://polyhaven.com/a/wasteland_clouds_puresky) | `wasteland_clouds_puresky_2k.hdr`，风暴中的环境光与反射。 |
| [Poly Haven · Qwantani Sunset (Pure Sky)](https://polyhaven.com/a/qwantani_sunset_puresky) | `qwantani_sunset_puresky_2k.hdr`，云外暖光。 |
| [Poly Haven · Blue Metal Plate](https://polyhaven.com/a/blue_metal_plate) | `blue_metal_plate_diff_4k.jpg` 及 `blue_metal_plate_rough_4k.jpg`，局部磨损、反射粗糙度变化。 |
| [JangaFX · EmberGen Free VDBs](https://jangafx.com/software/embergen/download/free-vdb-animations/) | Cloud Pack 的 01、02、03、08、10 号云体经重采样并增加三维光照通道，位于 `weather/cumulo_*.vdb`。 |
| [Bill Gardner、Keith Martin · MIT Media Laboratory，1994](https://sound.media.mit.edu/resources/KEMAR.html) | 耳机版读取 KEMAR 测量的左右耳脉冲响应。原始 `diffuse.zip` 改名为 `sound/space/KEMAR_diffuse.zip`，文件内容未变。 |

耳机声像数据署名　Bill Gardner and Keith Martin, *HRTF Measurements of a KEMAR Dummy-Head Microphone*, MIT Media Laboratory, 1994. Copyright © 1994 MIT Media Laboratory. [原始数据和使用说明](https://sound.media.mit.edu/resources/KEMAR.html)。在研究或商业应用中使用这组数据时，请保留两位作者的署名。片中音效和配乐由本片声轨脚本合成，测量数据只用于空间定位。

[Flight Helmet 的原始许可](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/Models/FlightHelmet/LICENSE.md)列明模型素材采用 CC0 1.0。Maya 转换署名为 Gary Hsu，2018。随附的 `FlightHelmet_LICENSE.md` 和 `FlightHelmet_metadata.json` 保留原文，文件名加上素材名，元数据采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。商标及标识不在该授权内。

[MakeHuman 许可的 C 节](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md)将随附图形素材列为 CC0 1.0，详见 `MakeHuman_LICENSE.md`。本项目未打包 MakeHuman 应用或其程序代码。

[Poly Haven 授权说明](https://polyhaven.com/license)与随包的 `JangaFX_LICENSE.txt` 对应表中的环境、金属和云体素材。外部素材的 CC0 标记只适用于相应的原素材。JangaFX 自带的说明原文保存在 `JangaFX_README.txt`。参考画由委托人提供，仅作美术方向参考。各原作者的权利仍归其所有。

## 可选的素材烘焙

工程打开、正式渲染和从脚本重建均可直接使用已经提供的纹理和七个 VDB，无需下载源素材。

- `etch.py` 可在 NumPy 与 OpenCV 环境下重制 `source/assets/airframe_fields.png`。这是涂层的反射、粗糙度和起伏通道。
- `make_cloud.py` 使用 NumPy 与 SciPy 生成两组气象密度数组。Blender 中的 `run.py` 内含 `volume()` 函数，可写成 `thunder_0.vdb` 和 `thunder_1.vdb`。
- `bake_banks.py` 使用 Cloud Pack 中名为 `cloud_01_variant_0000.vdb` 等的原始文件。若需从头准备云体，将对应五个文件放入 `source/cache/`，在副本根目录执行 `& $blender --background --factory-startup --disable-autoexec --python-exit-code 3 --python source/scripts/run.py -- --mode inspect --fx janga --cpu 4`。烘焙输出位于 `source/assets/`。先在副本中检查结果，如需重建时采用新云体，再将其放入该副本的 `weather/`。
- 体积云采用预先生成的密度场、场景运动和动态照明。舱盖上的水流使用三维形态键，闪光影响机体、云层和面罩。这些是影视镜头效果。
