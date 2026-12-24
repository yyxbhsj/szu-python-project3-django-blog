# Orbital Notebook — Project 3 个人博客

这是一个使用 Django 构建的小型公开个人博客，整体采用**复古未来主义**风格：
暖纸质色调的文章卡片、深邃的太空蓝首屏、橙色条纹太阳、轨道环和具有复古感的展示字体。
博客作者是 **p1nutter**。

- **Django 项目：** `Blog`
- **Django 应用：** `blogs`
- **数据模型：** `BlogPost`（`title`、`text`、`date_added`、`owner`）
- **演示作者：** `p1nutter`（登录名也是 `p1nutter`）；另有第二个账号 `kai` 用于演示“不能编辑他人文章”，以及用于 Django 后台管理的 `admin` 账号。

> **中文复现说明：** 如何以游客、p1nutter、Kai、admin 四种身份登录、发帖、编辑，以及如何验证越权编辑会被拒绝，动画和自测结果如何复现，详见
> [权限自测与复现说明](docs/权限自测与复现说明.md)。

## 实验报告与提交材料

- **最终报告（PDF）：** [实验报告：Django 个人博客](实验报告_Django个人博客_游鸿华.pdf)
- **报告源码：** [`report/main.tex`](report/main.tex) 以及它引用的 [`report/figs/`](report/figs/) 截图；[`report_overleaf.zip`](report_overleaf.zip) 可直接上传到 Overleaf 编译。
- **自测记录：** [`docs/verification/`](docs/verification/) 保存了权限流程、交互动效以及最后一次“作者编辑 → 刷新确认 → 恢复原文”的真实浏览器测试结果。包含每条预期提示的中文说明见 [`docs/权限自测与复现说明.md`](docs/权限自测与复现说明.md)。

报告中的普通正文与所有章节、小节标题均为黑色。红色只用于选择性标出本人实现中的关键机制：所有权检查、彼此独立的新建与编辑路径、关键代码行以及主要验证结论。模板原有的封面、章节名称、引用的任务要求、评分页和参考文献均保持黑色。

## 运行中的网站截图

[`docs/screenshots/`](docs/screenshots/) 中的所有截图，均截取自本地运行的 Django 应用（Chrome，桌面端 1440 px、移动端 390 px，2026 年 12 月 20 日）。

**公开首页**——p1nutter 的自我介绍、两篇按日期从新到旧排列的文章，以及作者介绍面板：

![桌面端首页](docs/screenshots/01-home-desktop.png)

**滚动动效的实测中间帧**——第二屏进入视口约四分之一秒时，前两个文章模块已经从右侧滑入，第三个模块才刚刚开始进入：

![首页文章模块依次从右侧滑入](docs/screenshots/11-home-cards-sliding-in.png)

| 作者查看自己的文章（显示编辑入口） | 其他已登录用户查看（只读） |
| --- | --- |
| ![p1nutter 查看自己的文章](docs/screenshots/04-post-detail-author.png) | ![Kai 查看 p1nutter 的文章，没有编辑按钮](docs/screenshots/05-post-detail-other-user.png) |

**被拒绝的请求**——Kai 直接在地址栏打开 `/posts/1/edit/`，得到 HTTP 403：

![Kai 访问时显示的 403 拒绝编辑页面](docs/screenshots/06-edit-refused-403.png)

更多界面：[移动端首页](docs/screenshots/02-home-mobile.png)、
[游客查看文章详情](docs/screenshots/03-post-detail-guest.png)、
[新建文章表单](docs/screenshots/07-new-post.png)、
[已预填原文的编辑表单](docs/screenshots/08-edit-post.png)、
[展开演示账号提示的登录页](docs/screenshots/09-login-demo-accounts.png)、
[移动端登录页](docs/screenshots/10-login-mobile.png)。

## 功能与权限一览

| 访问者与操作 | 结果 |
| --- | --- |
| 游客打开首页 | 可阅读 p1nutter 的介绍和全部文章，按日期从新到旧排列，并显示标题和日期 |
| 游客打开一篇文章 | 无需登录即可阅读全文 |
| 游客尝试新增或编辑文章 | 被重定向到登录页 |
| 已登录用户发布文章 | 保存一条新的 `BlogPost`，其 `owner = request.user` |
| 作者编辑自己的文章 | 更新原记录本身，不会生成重复文章 |
| 另一个已登录用户尝试编辑 | 返回 HTTP 403 和“Transmission refused”页面；无论 GET 还是 POST，内容都不会被改动 |
| 已登录用户访问 `/admin/` | 站点工作人员（staff）可进入；超级用户可管理全部文章和用户 |

首页和文章详情页只会向文章作者渲染“编辑”链接。
真正的服务器端检查位于编辑视图中，发生在**任何表单校验或保存操作之前**，因此即使伪造 POST 请求也无法绕过这条规则。
staff 身份同样不能绕过：在公开的编辑路由中，仍然只有 `post.owner` 可以编辑。
超级用户可以在另一个独立的 `/admin/` 后台中管理记录。

## 过渡动画与渐进增强

本站不依赖任何动画库，也没有 Node 构建步骤。动效层只有一份小型样式表和一段原生 JavaScript：

- `blogs/static/blogs/css/motion.css`：负责 CSS 过渡、关键帧动画，以及 `prefers-reduced-motion` 下的温和降级模式。
- `blogs/static/blogs/js/motion.js`：为页面标记“JavaScript 可用”，用 `IntersectionObserver` 观察入场触发点，驱动顶部阅读进度条，并在动画无法启动时恢复页面内容。

首页上可以看到的动效如下：

1. **页面载入时**，作者介绍逐行向上浮起，行星场景随后入场，然后轨道线条缓慢漂移。
2. **下滑到第二屏（“Latest transmissions”）时**，三个模块依次显现。两张文章卡片和一张邀请访客发帖的卡片**从右侧**滑入，并带有轻微的回正旋转；每一项比前一项晚约 118 ms 开始。
3. **继续下滑**，作者面板向上浮起，头像落位，主题标签逐个弹出，装饰性轨道环缓慢旋转。
4. 随着页面滚动，顶部一条由橙到黄再到青色的细长**阅读进度线**会逐渐增长。内页（文章、发布、编辑、登录、403）也有各自的错峰入场，支持跨文档 View Transitions 的浏览器还会获得柔和的 0.28 s 页面切换效果。
5. 当系统开启 `prefers-reduced-motion: reduce` 时，全部内容立即显示，没有滑入或循环动画。禁用 JavaScript 时，也没有任何内容会一直隐藏：如果动效脚本未能启动，一条兜底规则会移除仅由 JavaScript 添加的隐藏状态。打印时也会显示全部内容。

入场动效层刻意只做“渐进增强”：即使关闭动画，正文、表单和权限规则的表现也完全相同。

## 本地运行

需要 **Python 3.12 或更高版本**（Django 6.1 的要求）。仓库没有 Node 构建步骤，除了 `migrate` 也不需要额外的数据库配置。

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

然后打开 <http://127.0.0.1:8000/>。

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

`seed_demo` 是幂等命令：如果演示账号不存在就创建，重置它们的本地演示密码，并且只在 p1nutter 的两篇初始文章不存在时才创建文章。对于之前遗留的本地演示数据库，它会把旧演示账号 `mina` 升级为 `p1nutter`。它绝不会覆盖已有的文章正文。重复运行是安全的，你也可以通过后台管理站点添加文章。

## 演示账号（仅供本地验收）

| 登录名 | 密码 | 显示名 | 角色与权限 |
| --- | --- | --- | --- |
| `p1nutter` | `orbital-demo-2026` | p1nutter | 两篇初始文章的作者／所有者；可以发布并编辑自己的文章 |
| `kai` | `orbital-demo-2026` | Kai Chen | 第二个普通成员；可以发布并编辑自己的文章，但尝试编辑 p1nutter 的文章会被拒绝 |
| `admin` | `orbital-admin-2026` | Site Admin | `/admin/` 的超级用户；在公开博客前台仍然遵守作者所有权规则 |

登录页带有一个可折叠的“Demo accounts for this local build”提示。
这些密码仅用于本地验收；部署到公网之前，请设置真实的密钥并更换这些口令。
新访客也可以在 `/accounts/signup/` 注册一个普通账号；该账号可以发布并编辑自己的文章，但不能编辑 p1nutter 的文章。

## 建议验收流程

1. 在未登录的无痕窗口中打开 <http://127.0.0.1:8000/>，查看 p1nutter 的新介绍、两篇按日期从新到旧排列的文章，并确认点击标题可以打开全文。
2. 从页面顶部缓慢向下滚动：首屏内容在载入时入场，然后“Latest transmissions”中的三个文章模块依次从右侧滑入。继续向下，可以看到作者面板上浮、轨道环旋转。
3. 未登录时访问 `/posts/new/` 或 `/posts/1/edit/`，应当被重定向到登录页。
4. 以 `p1nutter` 登录，点击“New post”并发布一篇文章。新文章会出现在首页最前面，日期为当天。打开它并点击“Edit this post”。
5. 修改标题和／或正文并保存。页面仍会回到同一篇文章的地址（同一个 ID），显示新的标题和正文，作者与创建日期保持不变。刷新页面可确认已经持久化；首页仍然只有一篇文章。
6. 退出登录，再以 `kai` 登录。打开 p1nutter 的文章：没有编辑链接，只显示“Read-only for you”。直接访问 `/posts/<id>/edit/` 会看到自定义的 **403 Transmission refused** 页面。伪造的 POST 同样会被拒绝，记录保持不变。Kai 仍然可以发布并编辑自己的文章。
7. 可选：访问 `/admin/` 并以 `admin` 登录，查看并编辑所有 `BlogPost` 记录；`seed_demo` 会在那里创建两篇文章。以超级用户身份在前台访问 `/posts/1/edit/` 仍然得到 403——管理员并不是文章作者。

精确步骤、预期提示文字、截图以及重置演示数据库的方法，请见[中文复现说明](docs/权限自测与复现说明.md)。

## 运行检查

```powershell
.\.venv\Scripts\python.exe manage.py test blogs -v 2
```

包含 29 个测试的 Django 测试套件覆盖：公开阅读、按日期从新到旧的列表、p1nutter 的作者身份、登录要求、由服务端指定所有权的发布流程、预填原文的编辑表单、原地更新、对其他账号 GET 与 POST 的拒绝、表单校验、仅作者可见的编辑链接、注册／退出以及后台管理。此外，2026 年 12 月的自测还在真实 Chrome 中运行了网站本身（42 项权限流程检查与 21 项动效检查），记录和复现步骤都在中文说明中。这些浏览器检查不会给项目增加任何运行时依赖。

## 配置

默认配置可直接用于本地验收（SQLite 数据库 `db.sqlite3`、开启 DEBUG、仅用于开发的密钥）。部署到其他环境时，请设置：

- `DJANGO_SECRET_KEY`——一段足够长的随机字符串；
- `DJANGO_DEBUG=0`——用于生产环境。

静态文件由 Django 开发服务器从 `blogs/static/blogs/` 提供，包括 `css/style.css`、`css/motion.css`、`js/motion.js`、随仓库提供的 `.woff2` 字体和生成的纹理。运行时不需要任何 CDN。

## 项目结构

```
Blog/
├─ manage.py
├─ requirements.txt
├─ 实验报告_Django个人博客_游鸿华.pdf   # 最终实验报告（红色只标出关键实现）
├─ report_overleaf.zip               # 可上传 Overleaf 的 LaTeX 源码与图片
├─ report/
│  ├─ main.tex                       # 完整的 XeLaTeX 报告源码
│  └─ figs/                          # 用于报告的截图
├─ docs/
│  ├─ 权限自测与复现说明.md   # 中文自测记录与演示操作说明
│  ├─ verification/           # 真实浏览器运行的 JSON 测试结果
│  └─ screenshots/            # 运行中网站的截图
├─ Blog/                      # 配置、根路由、WSGI/ASGI
└─ blogs/
   ├─ models.py               # BlogPost 模型
   ├─ forms.py                # NewPostForm、EditPostForm、登录注册表单
   ├─ views.py                # 首页、详情、新建、编辑与所有权检查、认证视图
   ├─ urls.py
   ├─ admin.py
   ├─ persona.py              # 首页展示的 p1nutter 介绍与主题标签
   ├─ context_processors.py
   ├─ management/commands/seed_demo.py
   ├─ migrations/0001_initial.py
   ├─ templates/blogs/        # 基础、首页、文章详情/新建/编辑、登录、注册、403
   ├─ static/blogs/           # CSS（样式与动效）、motion.js、字体、纹理、favicon
   └─ tests.py
```

> 除代码标识符、命令、原始界面文案和文件名外，本仓库的说明文档以中文为主。
