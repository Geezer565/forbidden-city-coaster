<h1 align="center">御轨飞行 · 紫禁城</h1>

<p align="center">Forbidden City Coaster · 穿过六座宫殿的第一人称虚拟过山车<br>
<a href="https://github.com/Geezer565">Geezer565</a> 的个人创作，与故宫博物院无隶属关系</p>

<p align="center">
<a href="https://geezer565.github.io/forbidden-city-coaster/ride.html"><strong>实时试乘</strong></a>　·　
<a href="https://geezer565.github.io/forbidden-city-coaster/">观看影片</a>　·　
<a href="https://github.com/Geezer565/forbidden-city-coaster/releases/latest">下载专区</a>　·　
<a href="modeling/README.md">修改轨道和运镜</a>
</p>

[![从北侧俯瞰紫禁城，画面取自光影版影片](web/assets/palace.jpg)](https://geezer565.github.io/forbidden-city-coaster/)

坐在前排穿过午门，向右看太和殿的金柱和宝座。冲到西侧最高处，回头就能看到刚穿过的宫殿。车沿 **5.41 公里** 的轨道行驶，随时可以转头、抬头、俯视或暂停。

## 实时试乘

| [午门站发车](https://geezer565.github.io/forbidden-city-coaster/ride.html) | [太和殿慢游](https://geezer565.github.io/forbidden-city-coaster/ride.html#t=49.45&kmh=10) | [西路冲顶](https://geezer565.github.io/forbidden-city-coaster/ride.html#t=151.9) |
| :---: | :---: | :---: |
| [![午门站](docs/station.jpg)](https://geezer565.github.io/forbidden-city-coaster/ride.html) | [![前排看御座](docs/throne.jpg)](https://geezer565.github.io/forbidden-city-coaster/ride.html#t=49.45&kmh=10) | [![高处看宫城](docs/peak.jpg)](https://geezer565.github.io/forbidden-city-coaster/ride.html#t=151.9) |

- 点「发车」或按空格。默认进殿放慢、出殿加速，约 3 分 50 秒回到午门。点「调速」可设 **5 到 180 km/h**，再点「随轨变速」可恢复原速度曲线。
- 鼠标或单指拖动环顾，滚轮或双指缩放。也可用方向键或 WASD 转头，双击或按 R 回正。暂停后仍能看四周。
- 拖动里程条，或按 G 打开全线图选位置。H 隐藏界面，轻点画面恢复。M 开关声音，F 全屏。线路有俯冲和两次翻滚，可用全线图跳过。
- 可分享 `ride.html#s=412.5&kmh=10`，以米指定起点和目标时速。也支持 `#t=49.45` 按影片秒数定位，进入后等你发车。

三维试乘用 WebGL 2 实时绘制，车厢与相机共用轨道坐标。初次加载约 43 MB 的场景，建议使用开启硬件加速的新版浏览器，手机横屏视野更宽。模型源自项目的 Blender 场景，树木、远景和部分雕饰经过简化。建筑布局参考地图资料，轨道、站台和部分室内陈设为创作和推定。

## 影片与定点环看

从[首页](https://geezer565.github.io/forbidden-city-coaster/)点「观看光影版」可播放 4 分 15 秒的新版影片。新片为木、石、灰泥和金属分别设置了材质，重新渲染了护城河倒影、角楼、琉璃瓦与殿内金饰，保留 39 个章节和原配乐。实时试乘和 Blender 场景沿用原版，画面有差别。影片有独立的[时间点链接](https://geezer565.github.io/forbidden-city-coaster/#t=49.45)。点「定点环看」可在六座宫殿分别浏览静态全景。

## 下载

| 文件 | 大小 | 用法 |
| --- | ---: | --- |
| [可编辑 Blender 场景](https://github.com/Geezer565/forbidden-city-coaster/releases/latest/download/forbidden-city.blend) | 631.8 MB | 使用 Blender 5.3.1 打开。含宫城、城外景物、车体、灯光和 7,660 帧动画，贴图已打包。 |
| [完整影片 1080p](https://github.com/Geezer565/forbidden-city-coaster/releases/latest/download/ride-1080p.mp4) | 970.1 MB | 30 fps，立体声，39 个章节，可单独播放。 |
| [离线试乘 ZIP](https://github.com/Geezer565/forbidden-city-coaster/releases/latest/download/forbidden-city-offline.zip) | 137.1 MB | 解压后打开 `ride.html` 实时试乘，或从 `index.html` 进入影片与全景。 |

[SHA-256 校验值](https://github.com/Geezer565/forbidden-city-coaster/releases/latest/download/SHA256SUMS.txt)　·　[所有版本](https://github.com/Geezer565/forbidden-city-coaster/releases)

## 在本地运行

下载仓库，直接打开 [web/ride.html](web/ride.html)。网页没有构建步骤，也可使用 Python 开一个本机预览服务。

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory web
```

打开 [127.0.0.1:8000](http://127.0.0.1:8000/)。想打包离线网页，用 Python 3.11 或更高版本运行 `python tools/package.py`，输出在 `build/`。

## 如何修改

- [轨道与运镜](modeling/README.md) · 146 个控制点构成闭环。可改车速、翻滚、转头与取景，在下载的三维场景里重建关键帧。
- [护城河外的景物](scenery/README.md) · 用地图轮廓生成街巷、树林和景山五亭。远处天际线与缺失地块经过艺术补全。
- [网页](web/) · [实时渲染](web/scripts/engine.js)、[车速与位置](web/scripts/motion.js)、[转头与调速操作](web/scripts/live.js)、影片与六殿全景。用 [transcode.py](tools/transcode.py) 和 FFmpeg 可以从 1080p 母版生成网页视频。
- [贡献指南](CONTRIBUTING.md) · 欢迎附上章节时间、截图和参考来源，指出建筑、陈设或交互问题。

### 重建实时模型

从仓库根目录运行。第一步使用 Blender 5.3.1 打开下载的独立场景，把网格和材质导出到本机 `build/scene/`。第二步用安装了 NumPy 和 Pillow 的 Python 生成网页分块。仓库内已有打包结果，直接体验无需执行这些命令。

```sh
blender -b --factory-startup -P tools/export_city.py -- forbidden-city.blend
python tools/pack_world.py
node tools/check_ride.cjs
```

只修改轨道时，可在导出场景后运行 `python tools/pack_world.py route`。地图与章节使用 `web/scripts/route.js`，线路变更时需同步维护。Node.js 检查会验证姿态、闭环、地图采样和各档速度下的运行与停车。浏览器加载压缩分块时从本地脚本解码，以支持直接打开离线文件。

公开的 .blend 文件保留可编辑的三维场景，不含剪辑台与分轨。影片中的题字、转场、拟音和部分光照在独立制作流程中完成。仓库可重建轨道和相机，不能一键重现成片的全部后期效果。

## 使用与署名

原创代码按 [GPL-3.0-only](LICENSE) 发布。原创模型、影片、图片按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 发布。署名请写 [Geezer565 / 御轨飞行 · 紫禁城](https://github.com/Geezer565/forbidden-city-coaster)，保留许可链接并说明改动。地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，适用 ODbL 1.0。第三方素材按各自许可使用，详见[来源与署名](SOURCES.md)。

An independent first-person roller coaster through the Forbidden City. [Ride online](https://geezer565.github.io/forbidden-city-coaster/ride.html) or [download the editable Blender scene](https://github.com/Geezer565/forbidden-city-coaster/releases/latest/download/forbidden-city.blend).
