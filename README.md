# CampusHub · 校园综合服务平台

基于 **Django 5.2** 的校园服务平台课程项目，围绕「院系 — 师生 — 建议 — 校园相册」四条主线实现了一个可运行的多模块 Web 应用：院系与师生档案管理、服务建议板（带状态流转与办理历史）、校园视角（图片发布、点赞、收藏、评论）。

![建议板](docs/screenshots/suggestions.png)

## 功能模块

| 模块 | 能力 |
|---|---|
| `core` 院系与首页 | 首页与关于页、院系列表/详情/新增/编辑/删除（关联用户时禁止删除）、关键字与启用状态筛选、访客登记示例 |
| `accounts` 师生名录 | 用户列表（按用户名、院系筛选）、用户详情、管理员创建/编辑用户与档案、启用/停用账号 |
| `suggestions` 建议板 | 公开浏览与标题搜索、登录后提交建议、评论、办理状态流转 `待处理 → 处理中 → 已办结`、办结必须填写处理结果、每次流转写入办理历史 |
| `campusview` 校园视角 | 图片瀑布流、发布照片（需登录）、详情页、评论、点赞/收藏切换（同一用户同一照片同一类型唯一约束） |

## 界面截图

| 首页 | 建议详情（办结 + 办理历史） |
|---|---|
| ![首页](docs/screenshots/home.png) | ![建议详情](docs/screenshots/suggestion-detail.png) |

| 校园视角 | 院系列表 |
|---|---|
| ![校园视角](docs/screenshots/campusview.png) | ![院系列表](docs/screenshots/departments.png) |

> 截图使用演示数据在本地开发服务器上实际运行后截取；首页主视觉与「校园资讯」卡片目前为占位区，属于课程阶段的已知待完善项。

## 技术栈

- Python 3.13 / Django 5.2.17
- 数据库：默认 SQLite（开箱即用）；可通过环境变量切换 MySQL（`mysqlclient`）
- Pillow 处理图片上传
- 服务端模板渲染 + 手写 CSS，无前端构建链

## 快速开始

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

打开 http://127.0.0.1:8000/ ，后台管理在 `/admin/`。登录后访问 `/suggestions/new/` 提交建议、`/campusview/new/` 发布照片。

### 环境变量

| 变量 | 默认值 | 说明 |
|---|---|---|
| `DJANGO_SECRET_KEY` | 开发用占位值 | 生产环境必须注入真实密钥 |
| `DJANGO_DEBUG` | `1` | 设为 `0` 关闭调试 |
| `DJANGO_ALLOWED_HOSTS` | `127.0.0.1,localhost` | 逗号分隔 |
| `DB_ENGINE` | `sqlite` | 设为 `mysql` 切换 MySQL（需 `pip install mysqlclient`） |
| `MYSQL_DATABASE` / `MYSQL_USER` / `MYSQL_PASSWORD` / `MYSQL_HOST` / `MYSQL_PORT` | `campushub` / `root` / 空 / `127.0.0.1` / `3306` | MySQL 连接参数 |

## 设计要点

- **权限边界**：`accounts/permissions.py` 提供 `staff_required` 装饰器——未登录跳转登录页，已登录但非管理员返回 403；建议板另支持「建议管理员」用户组参与办理。
- **状态机**：建议状态只允许按 `STATUS_FLOW` 定义的方向流转（`pending → processing → done`），非法跳转在视图层直接忽略；每次流转通过 `SuggestionAction` 留痕，办结时必须写入 `result`。
- **数据一致性**：创建用户与档案、建议提交与首条办理记录均放在 `transaction.atomic()` 中，并捕获 `IntegrityError` 给出友好提示；`PhotoReaction` 使用数据库唯一约束保证点赞/收藏不重复。
- **院系保护**：`Profile.department` 使用 `on_delete=PROTECT`，删除仍有关联用户的院系时捕获 `ProtectedError` 并提示。
- **查询优化**：照片列表用 `Count(..., filter=Q(...))` 一次聚合出点赞数与收藏数，并批量查询当前用户已点赞/已收藏集合，避免模板内 N+1 查询。

## 项目结构

```
campushub/
├── config/            # 项目配置：settings / urls / wsgi / asgi
├── core/              # 首页、关于、院系 CRUD
├── accounts/          # 用户档案、权限装饰器、表单
├── suggestions/       # 建议板、评论、状态流转与办理历史
├── campusview/        # 校园相册、评论、点赞与收藏
├── templates/         # 全站模板（base、registration、各模块页面）
├── static/css/        # 站点样式
└── docs/screenshots/  # README 截图
```

## 已验证

- `python manage.py check` 无告警；`migrate` 在全新 SQLite 库上全部迁移成功。
- 使用演示数据启动开发服务器，首页、建议板、建议详情、校园视角、院系列表均返回 200 并完成页面截图。

## 已知待完善

- 首页主视觉、快捷入口图标与「校园资讯」卡片为占位内容。
- 尚未编写自动化测试（各应用 `tests.py` 为空）。
- 未包含生产部署配置（静态文件收集、WSGI 服务器、HTTPS 等）。

## License

[MIT](LICENSE)
