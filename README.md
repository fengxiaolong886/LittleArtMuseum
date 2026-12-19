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
