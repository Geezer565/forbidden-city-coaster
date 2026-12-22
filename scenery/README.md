# 护城河外的街巷、树木和景山

在仓库根目录运行以下命令。已用 Python 3.13 验证。

```sh
python -m pip install numpy Pillow "shapely>=2"
python scenery/district.py
```

脚本无需网络。输出写入 `scenery/build/`，再次运行会覆盖同名缓存。

| 输出 | 内容 |
| --- | --- |
| atlas.png | 4096 × 4096 道路、水面与地表色图。图像内存的行号向北增大。 |
| city.npz | 依据地图轮廓与程序补全生成的建筑和五亭，部分远景仅为简单体块。 |
| wood.npz | 42,022 株树的树干与树冠。 |
| land.npz | 景山与周围简化地形。渲染时仅使用宫城主体以外的部分。 |

每个 NPZ 含顶点坐标 `v`、三角形顶点索引 `t` 和顶点颜色 `c`。单位为米，Z 轴朝上。地表的颜色占位符为负值，用 `atlas.png` 采样，平面纹理坐标取 `v[:, :2] / 4096 + 0.5`。这些缓存用来研究和修改几何算法。独立 Blender 工程里已包含对应物件，重新生成 NPZ 后不会自动替换工程内容。

[blocks.py](blocks.py) 读取 [surroundings.osm.gz](surroundings.osm.gz) 并转换坐标。[district.py](district.py) 生成街区与地面，[grove.py](grove.py) 生成树冠，[pavilions.py](pavilions.py) 区分五座亭子的平面形状和屋顶。更改景山数据时请同步核对五亭的识别条件。

[palace.osm.gz](palace.osm.gz) 是宫城建模使用的另一份平面参考，供核对足迹与建筑位置。两份数据均保留节点、路径和关系，移除了编辑用户名及与场景无关的标签。数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，适用 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。其他来源见[资料与署名](../SOURCES.md)。
