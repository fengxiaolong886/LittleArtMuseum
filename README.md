# 小小美术馆

[进入展馆](https://fengxiaolong886.github.io/LittleArtMuseum/) · [并排看画](https://fengxiaolong886.github.io/LittleArtMuseum/#compare/059,003) · [虚拟展厅](https://fengxiaolong886.github.io/LittleArtMuseum/#hall)

儿童绘画与手工作品的静态数字展馆。交互设计参考 [Rijksmuseum Collection](https://www.rijksmuseum.nl/en/collection)。

- 搜索作品、主题或编号。打开画作后可缩放、拖动、全屏和连续播放，键盘方向键切换作品。
- 在「我的收藏」中建立展览，可添加、移除、排序。收藏与展览保存在当前浏览器，清除站点数据会移除这些记录。
- 分享地址只包含按顺序排列的作品编号。接收方可以观看，无法修改本机展览。

## 维护

无需构建。在本目录运行 `python -m http.server 8000 --bind 127.0.0.1` 即可预览。GitHub Pages 使用 main 分支根目录。

`catalog.js` 每项依次为稳定编号、展示标题、主题索引、展示图宽度和高度。新增作品时请使用新的三位编号，保留已有编号以免破坏分享链接。将同编号的 WebP 展示图和缩略图分别放入 art 和 thumb。

只提交经检查的公开副本。发布前检查姓名、印章、学校和班级等画面文字，移除文件元数据。请勿将原图或私人资料放入仓库。作品版权归原作者所有。

## 馆主新增作品

在本机安装 Python 3、Pillow 与 Git，使用已获该仓库推送权限的 Git 登录。双击「新增作品.cmd」，或运行 python -B studio/server.py。浏览器打开的本机管理页只监听 127.0.0.1:18761，使用完关闭启动窗口。

1. 拖入一幅 JPG、PNG 或 WebP，确认方向。可放大检查并拖动框选，以不透明色块遮住私人信息。此步骤需要人工检查。
2. 填写适合公开的题名及主题。可选填赏析和四项分数，也可在下次打开时选择补写。一次发布一幅。
3. 勾选隐私检查并确认公开发布。只提交重新编码的展示图、缩略图及公开资料。未确认推送时可重试。仓库存在未提交修改或与线上不同步时，请先处理再新增。
4. GitHub Pages 构建结束后打开作品链接。离线 PDF 是独立快照，不随网站变化。
