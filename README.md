# My Skills

这是一个经过整理和验证的 Codex 技能集合。每个技能都以独立目录放在 `skills/` 下，可随完整仓库使用，也可单独下载和安装。

## 当前技能

- [`catia-visual-replica`](skills/catia-visual-replica/README.md)：根据标注尺寸与参考图，在隔离的 CATIA V5 会话中建立可追溯、可验证、版本化的视觉复刻模型。

## 获取方式

### 克隆完整仓库

```powershell
git clone https://github.com/wccjitou-lgtm/my-skills.git
```

### 下载单个技能

如果只需要 `catia-visual-replica`，推荐下载 Release ZIP：

https://github.com/wccjitou-lgtm/my-skills/releases/latest/download/catia-visual-replica.zip

ZIP 的根目录是 `catia-visual-replica/`，解压后可直接复制到 Codex skills 目录。安装步骤、环境要求和完整教程见 [`skills/catia-visual-replica/README.md`](skills/catia-visual-replica/README.md)。

### 下载仓库源码 ZIP

https://github.com/wccjitou-lgtm/my-skills/archive/refs/heads/main.zip

无论使用 Git clone 还是仓库源码 ZIP，获取仓库都不会自动安装技能。仍需将 `skills/catia-visual-replica` 复制到 `%USERPROFILE%\.codex\skills\catia-visual-replica`，并确认目标目录下直接存在 `SKILL.md`。

## 许可证

本仓库使用 [MIT License](LICENSE)。

## English summary

My Skills is a curated collection of installable Codex skills. The initial skill, `catia-visual-replica`, guides calibrated, evidence-traceable CATIA V5 visual reconstruction with isolated-session safety and versioned CATPart, STEP, STL, and view validation. For one-skill installation, use the Release ZIP above.
