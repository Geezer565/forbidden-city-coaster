# 打开场景与重建轨道

从[项目主页](../README.md)的下载区取得 `forbidden-city.blend`，用 Blender 5.3.1 打开。地形图和天空已打包，可离线查看。按小键盘 0 进入相机，按空格播放。首次载入建议保留实体着色，拖动时间线查看构图。大型场景在部分设备上难以实时播放。

时间线长 7,660 帧，30 帧每秒，含 39 个地点与段落标记。第 651 帧左右镜头落座，第 781 帧起步。场景内的三维相机按转场中点切镜。成片另加叠化、片名、光影合成和声音。独立模型只保留三维场景。

## 找到想改的地方

| 想改什么 | 从这里开始 |
| --- | --- |
| 宫殿、城墙与内饰 | 打开模型，在大纲视图按「太和殿」「乾清宫」「角楼」等名称搜索。 |
| 车速、俯冲、翻滚 | [pathway.py](pathway.py) 的 `K` 包含 146 个轨道控制点。坐标单位为米，向东为 X 正向，向北为 Y 正向。沿闭合样条按弧长重采样后，路线长约 5,409 米。`zones` 控制殿内速度上限，`roll` 控制翻滚方向。 |
| 起步和转头 | [camera.py](camera.py) 的 `clock()` 把影片时间映射到轨道时间。`ridecam()` 中每次观察指定起始、峰值和结束的轨道秒数，以及偏航和俯仰角度。例如 `(119.23, 123.32, 125.94, -51, -14)` 控制西侧高点的侧看动作。 |
| 轨道、枕木和车厢 | [geometry.py](geometry.py) 中的 `rails()` 构造双轨、中梁、斜撑和枕木，`cart()` 构造车厢和装饰。 |
| 重新录制运镜 | [rebuild.py](rebuild.py) 计算车辆与相机的位置、四元数和焦距并写入 Blender 动画。 |

## 执行脚本

以下命令从仓库根目录运行。先把下载的模型放在该目录，或替换为实际文件路径。使用 Blender 自带的 Python 和 NumPy，命令中的 `blender` 可换为可执行文件的完整路径。

只检查独立性、物件数量与打包资源，不会更改模型。

```sh
blender -b --factory-startup --python-exit-code 1 -P modeling/standalone.py -- forbidden-city.blend
```

用源码逐项对照下载版的车辆、相机与焦距关键帧。

```sh
blender -b --factory-startup --python-exit-code 1 -P modeling/rebuild.py -- forbidden-city.blend
```

编辑运镜后，将重建的动画另存为新文件。命令拒绝覆盖已有文件。需要同时重做双轨、枕木、轨道中心线与车体时，再加 `--rails`。

```sh
blender -b --factory-startup --python-exit-code 1 -P modeling/rebuild.py -- forbidden-city.blend my-camera.blend
blender -b --factory-startup --python-exit-code 1 -P modeling/rebuild.py -- forbidden-city.blend my-track.blend --rails
```

请保留场景中的原始对象名称。修改路线后需要自行在场景里重排立柱、站台和建筑开口，核对镜头穿插。脚本保留原有帧数和时间线标记，改变总行程时长时需要同步调整。脚本只重建乘车部分，宫城和陈设的可编辑源文件为下载的 Blender 场景。

[standalone.py](standalone.py) 也可以从同结构的剪辑工程导出独立副本。给它传入第二个文件名，脚本会在副本中移除其他场景、视频剪辑、音轨和旧说明，改用相对贴图路径并回读验证。请先确认要保留的模型位于前排相机所在场景。

## 资料与用途

宫城及室内陈设含艺术推定，轨道为虚拟体验设计。地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，适用 ODbL。打包天空来自 Poly Haven 的 [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)，采用 CC0。完整署名见[项目资料说明](../SOURCES.md)。

