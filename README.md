# 项目三：用 Django 实现 Orbital Notebook 个人博客

本项目用 **Django** 实现一个可公开访问的个人博客，作者为 **p1nutter**。网站采用复古未来主义视觉：深空蓝首屏、橙色条纹太阳、轨道环、暖纸质文章卡片和复古排版。游客无需登录即可阅读全部文章；登录用户可以在独立表单中发布文章；作者可以在原记录上编辑自己的文章；其他已登录用户（包括超级用户）在前台编辑他人文章时会被服务器以 **HTTP 403** 拒绝。

## 功能与权限

| 功能 | 实现与结果 |
| --- | --- |
| 首页 | 展示 p1nutter 的姓名、简介与 About 面板，按日期从新到旧列出全部文章，显示标题、日期、摘要和全文入口 |
| 公开阅读 | 首页、文章详情页无需登录；两篇初始文章以 p1nutter 为作者，日期由数据库生成并按新到旧排列 |
| 新建文章 | 独立的 `NewPostForm`、`/posts/new/`、`post_new` 视图和模板；登录用户提交后新建记录，`owner` 由服务端设为 `request.user` |
| 编辑文章 | 独立的 `EditPostForm`、`/posts/<id>/edit/`、`post_edit` 视图和模板；打开时预填原标题与全文，保存时更新同一条记录，不产生副本 |
| 越权拒绝 | 非作者直接访问编辑地址或伪造 POST 均返回 HTTP 403，数据库内容保持不变；超级用户在 `/admin/` 管理全部记录，但前台编辑仍须是作者 |
| 账号与后台 | Django 认证、登录／退出／注册、CSRF 防护、密码哈希；`admin` 注册 `BlogPost`，可按标题、作者、正文搜索 |
| 动效与降级 | 原生 CSS 与 JavaScript；滚动触发错峰过渡，支持 `prefers-reduced-motion`，禁用 JavaScript 后内容仍完整可读可操作 |

### 数据模型

```python
class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    text = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="blog_posts")

    class Meta:
        ordering = ["-date_added", "-id"]
```

`owner` 只由服务端赋值，表单只接受 `title` 和 `text`；`date_added` 只在首次创建时自动写入，编辑不会改变创建时间与作者。`seed_demo` 是幂等命令，可重复运行，不会覆盖已修改的文章正文。

## 实测结果

在本机 Python 3.12.14 / Django 6.1.4 / SQLite3 环境实测，结果如下：

```
Django 系统检查                  0 个问题
Django 自动化测试                29 / 29 通过
真实 Chrome 权限流程             42 / 42 通过
滚动动效与降级检查               21 / 21 通过
作者编辑、刷新与恢复取证          17 / 17 通过
```

真实浏览器测试覆盖游客、p1nutter、Kai、admin 四种身份，以及真实登录 Cookie、CSRF token、表单提交、伪造越权 POST、刷新后数据持久化、首页无重复文章和恢复演示数据；动效测试覆盖右滑中间帧、依次入场、移动端无横向溢出、减少动态效果和无 JavaScript 降级。这些浏览器检查不增加项目运行依赖。

## 目录

```
manage.py                              Django 入口
requirements.txt                       依赖（Django 6.1.4、asgiref、sqlparse、tzdata）
Blog/                                  项目配置、根路由、WSGI / ASGI
blogs/models.py                        BlogPost 模型
blogs/forms.py                         NewPostForm、EditPostForm 与认证表单
blogs/views.py                         首页、详情、新建、编辑与所有权检查、认证视图
blogs/urls.py                          应用路由
blogs/admin.py                          后台管理注册
blogs/persona.py                       p1nutter 的姓名、简介、头像字母与主题标签
blogs/context_processors.py            向模板注入作者资料与当前登录身份
blogs/management/commands/seed_demo.py 幂等创建演示账号与两篇初始文章
blogs/migrations/0001_initial.py       数据表迁移
blogs/templates/blogs/                 首页、详情、新建、编辑、登录、注册、403 等 8 个模板
blogs/static/blogs/                    本地字体、纹理、CSS 样式与动效、motion.js
blogs/tests.py                         29 项自动化测试
report/main.tex                        实验报告 LaTeX 源码（XeLaTeX）
report/main.pdf                        实验报告 PDF
report/figs/                           报告使用的真实网站截图
```

## 环境与运行

需要 **Python 3.12 或更高版本**。项目不需要 Node 构建步骤，也不需要额外数据库配置（默认使用 SQLite，首次运行由 `migrate` 创建）。

```powershell
python -m venv .venv
# Windows PowerShell：.\.venv\Scripts\Activate.ps1
# macOS / Linux：source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

打开 <http://127.0.0.1:8000/>。`seed_demo` 会创建或刷新演示账号，并在缺少 p1nutter 的两篇初始文章时补建；重复运行安全，也可在 `/admin/` 中自行添加文章。

## 演示账号（仅用于本地验收）

| 登录名 | 口令 | 显示名 | 定位 |
| --- | --- | --- | --- |
| `p1nutter` | `orbital-demo-2026` | p1nutter | 两篇初始文章的作者；可发布并编辑自己的文章 |
| `kai` | `orbital-demo-2026` | Kai Chen | 第二个普通用户；可发布并编辑自己的文章，不能改 p1nutter 的 |
| `admin` | `orbital-admin-2026` | Site Admin | 超级用户；可在 `/admin/` 管理全部记录，前台编辑仍按作者判断 |

> `p1nutter` 的第二个字符是数字 **1**，不是字母 `l`。登录页的“Demo accounts for this local build”提示也可展开查看。以上口令仅用于本地验收，公开部署前应更换并设置真实的 `DJANGO_SECRET_KEY`。

## 如何复现权限效果

1. 用**未登录的无痕窗口**打开首页，确认能看到 p1nutter 的介绍、两篇带日期的文章和全文；点击 `WRITE A POST` 或直接访问 `/posts/new/`、`/posts/1/edit/`，应被重定向到登录页且不能写入。
2. 以 `p1nutter` 登录，点 `NEW POST` 打开空白独立表单，填写标题和正文并点击 `PUBLISH DISPATCH`。首页最前面应出现新文章；打开后点 `EDIT THIS POST`，修改标题或正文并保存，应回到**同一篇文章 URL（同一 ID）**，显示新内容，刷新后仍存在，作者和创建日期不变，首页没有重复文章。
3. 点 `LOG OUT` 后以 `kai` 登录。打开 p1nutter 的文章应看到 `Read-only for you.`，没有编辑入口；在地址栏直接打开 `/posts/1/edit/` 应得到自定义 **403 Forbidden** 页面。伪造的越权 POST 同样返回 403 且内容不变。Kai 仍可发布并编辑自己的文章。
4. 退出后访问 `/admin/`，以 `admin` 登录可查看、编辑全部文章与用户；但用管理员身份在前台打开 `/posts/1/edit/` 仍应返回 403。
5. 动效复现：在首页按 `Ctrl+F5` 后缓慢下滑到第二屏，两个文章模块和右侧邀请卡应从右侧依次滑入（每项间隔约 118 ms）；继续下滑可看到作者面板上浮、头像落位、标签弹出与轨道环旋转。开启系统“减少动态效果”或禁用 JavaScript 后，全部正文和表单仍应可用。

## 实现要点（易错处）

- **两套独立写入路径**：New 与 Edit 用不同表单类、URL、视图和模板。新建先 `form.save(commit=False)`，由服务端写 `post.owner = request.user` 后再保存（INSERT）；编辑把已有 `post` 作为 `instance` 传入 `EditPostForm(request.POST, instance=post)`，校验后调用 `post.save()` 更新同一主键（UPDATE），保留原 `owner` 与 `date_added`。
- **权限边界在服务器**：`post_edit` 在绑定或校验任何表单之前比较 `request.user.pk` 与 `post.owner_id`，不相等立即返回 `status=403` 和拒绝页。`@login_required` 只负责把未登录游客重定向到登录页；模板里的 `can_edit` 只控制按钮显示，不能替代视图检查。超级用户不是自动的作者，公开编辑路由只认 `post.owner`。
- **表单最小暴露**：两个 `ModelForm` 的字段都只有 `title`、`text`，不含 `owner`、`date_added`；因此伪造 POST 也不能改变归属或创建时间。空标题或纯空白正文由 `clean_title()` 与 `clean_text()` 拒绝，校验失败时保留已填内容并重新显示表单。
- **排序与时间**：`date_added = models.DateTimeField(auto_now_add=True)`，`Meta.ordering = ["-date_added", "-id"]`。`seed_demo` 创建两篇示例后用 `QuerySet.update()` 写入真实相对日期，使两篇保持时间差并稳定新到旧排序。
- **动效渐进增强**：只有支持 `IntersectionObserver` 且未开启减少动态效果时才给 `<html>` 加 `js` 类并隐藏待入场元素；`motion.js` 观察 `[data-reveal]`，元素进入视口后加 `is-revealed` 并立即取消观察，只播放一次；顶部进度条用 `requestAnimationFrame` 更新。脚本异常或 2.5 s 内未启动时兜底移除 `js` 类，CSS 的 `prefers-reduced-motion` 与打印样式也会取消隐藏和位移，因此内容可读性、表单与权限不依赖动画。

## 测试与报告

重新运行自动化测试：

```powershell
.\.venv\Scripts\python.exe manage.py test blogs -v 2
```

29 项测试覆盖公开阅读、日期倒序、作者身份、登录重定向、发布时服务端赋权、编辑表单预填、原地更新、GET/POST 越权拒绝、staff 不绕过、表单校验、编辑入口可见性、注册／退出和后台权限。

实验报告见 [`report/main.pdf`](report/main.pdf)，LaTeX 源码为 [`report/main.tex`](report/main.tex)（XeLaTeX 编译）。报告使用课程模板，含页面流程图、实现说明、真实网站截图、不同身份的权限证据与验证汇总；普通正文和所有章节标题为黑色，红色仅标出本人实现的关键机制、关键代码行和主要验证结果。
