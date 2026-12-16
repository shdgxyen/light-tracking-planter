# 源码与运行方法

以下命令从项目根目录运行。打开已有方案、视频和交互演示无需安装依赖。

## 交互演示

演示程序完整保存在 `02_交互演示` 的 HTML 文件中。用 Node.js 运行路线测试，只需内置模块。

```sh
node 04_源码/演示测试/logic-check.cjs 02_交互演示/移动花盆_18格寻光避光演示.html
```

装有 Playwright 和 Chrome 时，可用下列命令验证按钮、路线和手机布局。截图仅保留在本地。

```sh
node 04_源码/演示测试/demo-test.cjs 02_交互演示/移动花盆_18格寻光避光演示.html
```

## 四轮动画

渲染环境使用 macOS、苹方、DIN Alternate Bold、OpenGL 3.3 或更高版本、FFmpeg 和 Python 3。Python 依赖为 NumPy、SciPy、Pillow、ModernGL。

```sh
cd 04_源码/四轮动画
python3 audio_mix.py
python3 verify.py
python3 film.py
```

依次生成提示音、校验模型与路线、渲染 `four-wheels.mp4`。输出留在当前源码目录，重新生成时不会覆盖模拟视频目录内的成片。

- `model.py`、`foliage.py` 和 `swivel.py` 定义车体、植株和万向轮运动。
- `story.py` 定义行驶路线和镜头时间，`renderer.py` 负责三维渲染。
- `opening.py` 和 `cut.py` 负责底盘展示、转向示意和字幕。

## 方案原稿

在项目根目录用 Python 3 和 python-docx 生成独立副本。脚本保留初稿内容，后续直接在 Word 中所作的修改需另行同步。

```sh
python3 04_源码/方案生成/doc.py 04_源码/方案生成/方案副本.docx
```
