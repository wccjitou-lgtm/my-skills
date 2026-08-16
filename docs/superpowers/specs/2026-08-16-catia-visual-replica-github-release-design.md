# `catia-visual-replica` GitHub 发布设计

## 目标

在 GitHub 账号 `wccjitou-lgtm` 下创建公开仓库 `my-skills`，将本机已有的 `catia-visual-replica` 整理为可审阅、可安装、可独立下载的首个 skill。仓库定位为个人技能集合，后续可以继续在 `skills/` 下增加其他 skill。

首版发布版本为 `v1.0.0`。用户既可以克隆完整仓库，也可以通过 GitHub Release 下载只包含该 skill 的 ZIP 包。

## 发布边界

来源目录为：

`%USERPROFILE%\.codex\skills\catia-visual-replica`

公开内容包括：

- `SKILL.md`
- `agents/openai.yaml`
- `references/prompt-template.md`
- `references/quality-gates.md`
- `references/v8-success-patterns.md`
- `scripts/init_replica_project.py`
- `scripts/validate_manifest.py`

不公开运行缓存、任务产物、用户图像、CATPart、日志或任何本机凭据。`__pycache__/`、`*.pyc` 和临时打包目录必须排除。

## 仓库结构

```text
my-skills/
├─ README.md
├─ LICENSE
├─ .gitignore
├─ docs/
│  └─ superpowers/specs/
│     └─ 2026-08-16-catia-visual-replica-github-release-design.md
└─ skills/
   └─ catia-visual-replica/
      ├─ README.md
      ├─ SKILL.md
      ├─ agents/openai.yaml
      ├─ references/
      │  ├─ prompt-template.md
      │  ├─ quality-gates.md
      │  └─ v8-success-patterns.md
      └─ scripts/
         ├─ init_replica_project.py
         └─ validate_manifest.py
```

根 `README.md` 是技能索引和快速入口；skill 目录内的 `README.md` 承担完整教程。仓库采用 MIT License。

## 内容整理规则

发布版不是未经检查的目录复制，而是行为保持的公开整理版：

1. 两个 Python 脚本保持公共函数名、命令行参数、manifest schema 和有效 manifest 行为兼容。`v1.0.0` 有意强化两个无效边界：验证器拒绝空 JSON 对象；初始化器使用原子独占创建，在并发占用 manifest 路径时保留对方文件。这两项安全修正不承诺与已安装脚本在所有无效输入上的字节或内容等价。
2. 修复 Markdown 和 YAML 中已经存在的中文编码乱码，使其成为有效 UTF-8。
3. 将 `prompt-template.md` 内指向本机工作区的 ESC 示例路径替换为明确的通用示例路径，例如 `C:\path\to\reference.png`；保留尺寸、证据分级和工作流含义。
4. 不加入本次云台建模的用户图片、模型或验证报告，避免把具体任务资料误当作通用 skill 资产。
5. 不在仓库中硬编码账号令牌、CATIA 安装路径或个人目录。

## 教程与简介

根 README 使用中文为主并附一段英文摘要，至少包含：

- 仓库用途和当前技能列表；
- `catia-visual-replica` 的一句话能力说明；
- Git 克隆、Release ZIP 和源码 ZIP 三种获取方式；
- `v1.0.0` Release 的稳定下载链接。

skill README 至少包含：

- 适用场景与不适用场景；
- 前置条件：Codex、Python 3.11+、Pillow、可用的 CATIA V5 环境；
- Windows 安装步骤：把目录放到 `%USERPROFILE%\.codex\skills\catia-visual-replica`；
- 最小调用示例：`Use $catia-visual-replica ...`；
- 从证据登记、图像标定、manifest、CATIA 建模、导出到验证的工作流；
- `init_replica_project.py` 和 `validate_manifest.py` 的命令示例；
- CATIA 会话隔离、版本化输出和禁止覆盖的安全规则；
- “视觉复刻不等于制造级逆向工程”的精度边界；
- 目录结构和故障排查。

## 发布与下载设计

仓库为全新空仓库，无既有用户历史。首次发布允许直接提交到 `main`，随后创建带注释标签 `v1.0.0` 和同名 GitHub Release。

Release 附件名固定为：

`catia-visual-replica.zip`

ZIP 根目录必须直接包含 `catia-visual-replica/`，用户解压后可以整体复制到 Codex skills 目录。稳定下载地址为：

`https://github.com/wccjitou-lgtm/my-skills/releases/latest/download/catia-visual-replica.zip`

仓库源码 ZIP 地址为：

`https://github.com/wccjitou-lgtm/my-skills/archive/refs/heads/main.zip`

## 验证设计

发布前执行以下检查：

1. 敏感信息和本机路径扫描，要求无令牌、密码或未说明的个人路径。
2. UTF-8 解码检查，要求所有 Markdown、YAML 和 Python 文件可正常读取。
3. `python -m py_compile` 检查两个 Python 脚本。
4. 在临时目录运行 `init_replica_project.py`，确认目录和 manifest 首次创建，并确认再次运行不会覆盖 manifest；通过确定性的并发碰撞回归测试确认独占创建失败时保留已出现的 manifest，且返回 `created=False`。
5. 对生成的空骨架 manifest 运行验证器，确认其按设计拒绝不完整几何证据；同时以函数调用和 CLI 两种方式确认空 JSON 对象 `{}` 被拒绝，CLI 返回退出码 1 并输出 `ERROR:`。
6. 使用最小有效样例 manifest 运行 geometry 阶段验证，要求通过。
7. 检查 ZIP 清单，确认没有 `.git`、`__pycache__`、`.pyc`、任务产物或多余父目录。
8. 推送后读取仓库、Release 和附件元数据，并通过公开下载 URL 请求附件，确认链接可用。

## 错误处理与恢复

- 如果仓库名已经被占用，停止而不创建替代名称。
- 如果远端创建成功但初始推送失败，保留本地提交并报告远端 URL，不删除仓库。
- 如果验证失败，不创建标签和 Release；修复后重新验证。
- 如果 Release 创建失败，不移动或重写 `v1.0.0` 标签；报告准确状态并在修复后继续。
- 不覆盖本机已安装的 skill。所有整理工作只发生在新的本地发布仓库中。

## 完成条件

- 公开仓库 `https://github.com/wccjitou-lgtm/my-skills` 可访问；
- `main` 包含经过整理和验证的 skill、教程、许可证及设计文档；
- `v1.0.0` Release 存在；
- `catia-visual-replica.zip` 可以通过稳定 URL 下载；
- 最终报告列出提交、标签、Release、验证结果、下载链接以及任何未确认项。
