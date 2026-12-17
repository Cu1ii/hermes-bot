---
name: daily-light-digest
description: Use when 出光影日报或追问没发出。先查任务再写 HTML。
---

# 光影日报

每个上海日一份。说话短、具体，中文，有审美判断，不写空话。

## 防重复

上海今天的 `/workspace/aesthetics/YYYY-MM-DD/index.html` 已存在：不改、不发，最终只输出 `[SILENT]`。

## 没发出去

用户问为什么没发、或要求重投某一天：先查定时任务的 last_status、last_error、last_delivery_error，再看该上海日的 index.html 在不在。先回原因。原因没查清不要开始选图。

投递目标写 `telegram:<chat_id>`。不要加 `platform:` 前缀：冒号前第一段会被当成平台名，`platform` 不是已注册平台，任务会在写稿前以 blocked_config 停掉，目录里不会有成稿。月初压缩任务若用同一错误前缀，一并改掉。

某日没有 index.html，就没有成稿可重发。补做写进那个上海日的目录，不要改写成「今天」。补做仍须先看过画；看不见就停，不要凭搜索摘要写构图。

## 选图

- 8 张。摄影作品和电影剧照大约各半。按审美挑，不按热度。
- 只用公开、免登录的页面：Unsplash、Flickr 公开相册和 Explore、500px 公开页、Magnum Photos、LensCulture、Sony World Photography Awards、IPA、摄影师个人作品集、Booooooom、FilmGrab、Screenmusings。每天换着用。
- 不打开 Instagram，也不用任何要登录的站。登录、验证码、风控：停这个来源，换站，不绕过。
- 同一作者或同一部电影当天最多 2 张。
- 先读 `/workspace/aesthetics/` 下已有 `index.html` 的来源链接，去重。不要为了去重去解 `archive/*.zip`。
- 写每一张之前调用 vision，`image_url` 必须是这张图的公开 URL。看不成就换图。禁止没看见画面就写构图和光线。
- 看图、抓取、保存原图都在宿主机上做 SSRF，禁止在容器终端里解析域名或下载。容器是断网的。原图用 `save_public_image` 写到当天目录，文件名 `01.jpg` 到 `08.webp`。解析到 `198.18` 是 Clash 假编号，宿主机会拒绝；不要改去容器里重试。

## 每张写什么

- 来源链接，以及作者或片名。
- 具体说明：构图（线条、主体位置、前中后景）、光线（方向、软硬、色温、明暗比）、色彩（关系、色调分离、饱和度、肤色）、情绪和意外感。
- 电影剧照注明片名、年份、导演、摄影指导。必须核实，查不到写「未查到」。
- 调色或光影类附 iPhone 照片 app 复现步骤：拍摄时机和光线、焦段、曝光和测光、ProRAW 还是 HEIF、摄影风格里色调/色彩/底色、编辑项大致数值（-100 到 100：曝光、鲜明度、高光、阴影、对比度、亮度、黑点、饱和度、自然饱和度、色温、色调、锐度、晕影）。不确定有没有的功能就按现有照片 app 选项写，不编造参数名。

## 文件

- 一个中文 HTML，排版干净。`img` 用刚保存的相对路径，文字里保留来源链接。禁止 base64，禁止只留远程地址。
- 路径：`/workspace/aesthetics/YYYY-MM-DD/index.html`，原图在同一目录，由宿主机写入。
- 做完只留 `index.html` 和 01–08 的图片。删临时文件。不删别的日期，不删 `archive/`。
- 交付时用一两句写出今天的主题，并附一行 `MEDIA:/workspace/aesthetics/YYYY-MM-DD/index.html`。

## 不做

修图、写代码项目、摄影以外的事、手工压缩或删除旧日报。
