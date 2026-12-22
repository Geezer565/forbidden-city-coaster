<h1 align="center">御轨飞行 · 紫禁城</h1>

<p align="center">Forbidden City Coaster · 穿过六座宫殿的第一人称虚拟过山车<br>
<a href="https://github.com/Geezer565">Geezer565</a> 的个人创作，与故宫博物院无隶属关系</p>

<p align="center">
<a href="https://geezer565.github.io/forbidden-city-coaster/"><strong>在线试乘</strong></a>　·　
<a href="https://geezer565.github.io/forbidden-city-coaster/#t=22.5">直接上车</a>　·　
<a href="https://github.com/Geezer565/forbidden-city-coaster/releases/latest">下载专区</a>　·　
<a href="modeling/README.md">修改轨道和运镜</a>
</p>

[![从景山俯瞰紫禁城，画面取自本项目三维模型](web/assets/palace.jpg)](https://geezer565.github.io/forbidden-city-coaster/)

如果坐一趟穿越紫禁城的过山车，第一排能看到什么？

从景山上空沿中轴线向南望，掠过西北角楼和太和殿的琉璃瓦，落到午门前的车厢。听见两声锁扣后，车缓缓向前。经过御座时放慢速度抬头看龙柱，冲上西侧最高处再往下看，刚刚经过的金顶都在脚下。

全程 **5.41 公里，4 分 15 秒**。网页以预渲染的第一人称影片为主，带有跟随车辆的地图、39 个章节和六处可以拖动观看的室内全景。轨道、站台与部分陈设为创意设计。

## 从哪一站开始

| [午门发车 · 00:26](https://geezer565.github.io/forbidden-city-coaster/#t=26) | [太和殿 · 00:49](https://geezer565.github.io/forbidden-city-coaster/#t=49.45) | [西路俯冲 · 02:32](https://geezer565.github.io/forbidden-city-coaster/#t=151.9) |
| :---: | :---: | :---: |
| [![坐上前排](docs/boarding.jpg)](https://geezer565.github.io/forbidden-city-coaster/#t=22.5) | [![太和殿御座](web/assets/throne.jpg)](https://geezer565.github.io/forbidden-city-coaster/#t=49.45) | [![西侧冲顶](web/assets/lift.jpg)](https://geezer565.github.io/forbidden-city-coaster/#t=151.9) |

- 点「全线图」跳到任一章节。想给朋友看某个瞬间，可以在网址后加 `#t=49.45`，数字是影片秒数。
- 打开「360° 环看」，可在太和殿、中和殿、保和殿、乾清宫、交泰殿和坤宁宫内拖动视角。影片沿固定轨迹播放，环看使用六组静态全景。
- 键盘空格暂停，左右方向键跳 5 秒，G 打开地图，V 环看，H 隐藏仪表，M 静音，F 全屏。两段翻滚可能引起眩晕，可从地图直接跳过。

## 下载

| 文件 | 大小 | 用法 |
| --- | ---: | --- |
| [可编辑 Blender 场景](https://github.com/Geezer565/forbidden-city-coaster/releases/latest/download/forbidden-city.blend) | 631.8 MB | 使用 Blender 5.3.1 打开。含宫城、城外景物、车体、灯光和 7,660 帧动画，贴图已打包。 |
| [完整影片 1080p](https://github.com/Geezer565/forbidden-city-coaster/releases/latest/download/ride-1080p.mp4) | 996.3 MB | 30 fps，立体声，39 个章节，可单独播放。 |
| [离线试乘 ZIP](https://github.com/Geezer565/forbidden-city-coaster/releases/latest/download/forbidden-city-offline.zip) | 97.2 MB | 全部解压后打开 `index.html`，包括 720p 影片、地图和六殿环看。 |

[SHA-256 校验值](https://github.com/Geezer565/forbidden-city-coaster/releases/latest/download/SHA256SUMS.txt)　·　[所有版本](https://github.com/Geezer565/forbidden-city-coaster/releases)

## 在本地运行

下载仓库，直接打开 [web/index.html](web/index.html)。网页没有构建步骤，也可使用 Python 开一个本机预览服务。

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory web
```

打开 [127.0.0.1:8000](http://127.0.0.1:8000/)。想打包离线网页，用 Python 3.11 或更高版本运行 `python tools/package.py`，输出在 `build/`。

## 如何修改

- [轨道与运镜](modeling/README.md) · 146 个控制点构成闭环。可改车速、翻滚、转头与取景，在下载的三维场景里重建关键帧。
- [护城河外的景物](scenery/README.md) · 用地图轮廓生成街巷、树林和景山五亭。远处天际线与缺失地块经过艺术补全。
- [网页](web/) · 播放控制、地图、静态全景和章节分享。用 [transcode.py](tools/transcode.py) 和 FFmpeg 可以从 1080p 母版生成网页视频。
- [贡献指南](CONTRIBUTING.md) · 欢迎附上章节时间、截图和参考来源，指出建筑、陈设或交互问题。

公开的 .blend 文件保留可编辑的三维场景，不含剪辑台与分轨。影片中的题字、转场、拟音和部分光照在独立制作流程中完成。仓库可重建轨道和相机，不能一键重现成片的全部后期效果。

## 使用与署名

原创代码按 [GPL-3.0-only](LICENSE) 发布。原创模型、影片、图片按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 发布。署名请写 [Geezer565 / 御轨飞行 · 紫禁城](https://github.com/Geezer565/forbidden-city-coaster)，保留许可链接并说明改动。地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，适用 ODbL 1.0。第三方素材按各自许可使用，详见[来源与署名](SOURCES.md)。

An independent first-person roller coaster through the Forbidden City. [Ride online](https://geezer565.github.io/forbidden-city-coaster/) or [download the editable Blender scene](https://github.com/Geezer565/forbidden-city-coaster/releases/latest/download/forbidden-city.blend).
