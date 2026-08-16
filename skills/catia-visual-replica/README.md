# CATIA Visual Replica

## 简介

`catia-visual-replica` 用于把带标注尺寸或可标定的产品参考图转化为详细的 CATIA V5 视觉复刻模型。它强调证据分级、独立追踪非对称细节、真实孔洞与层叠实体、隔离的 CATIA 会话，以及 CATPart、STEP、STL 和验证视图的闭环检查。

这里的“视觉 1:1”表示模型与图中明确标注的尺寸和经过标定的可见几何一致，不代表已经获得不可见结构或制造公差。

## 适用场景

- 参考图含有一个或多个可靠尺寸，需要按毫米标定可见轮廓；
- 产品具有不规则外形、左右非对称细节、孔槽、文字字腔或多层端子；
- 需要在 CATIA V5 中生成可编辑、可导出、可追溯的视觉模型；
- 需要用正视、侧视、斜视、尺寸残差和网格包围盒共同验证结果。

## 不适用场景

- 只有无尺度图片，却要求宣称毫米级精度；
- 需要从单张图片证明背面、内部结构、配合关系、材料性能或制造公差；
- 需要未经确认就操作当前打开的用户 CATIA 文档；
- 需要可直接用于生产、认证或安全关键分析的正式工程模型。

## 环境要求

- Codex，并能加载本地 skills；
- Python 3.11 或更高版本；
- Pillow，用于图像读取、像素测量或对照流程；
- 可用的 CATIA V5 环境；
- Windows 环境，以及执行 CATIA 自动化所需的本机权限。

可按现有 Python 环境安装 Pillow：

```powershell
python -m pip install Pillow
```

## 下载与安装

单独安装本技能时，推荐下载稳定 Release ZIP：

https://github.com/wccjitou-lgtm/my-skills/releases/latest/download/catia-visual-replica.zip

解压后，确认得到完整的 `catia-visual-replica` 目录，再将该目录复制到：

```text
%USERPROFILE%\.codex\skills\catia-visual-replica
```

最终路径下应直接存在 `SKILL.md`、`README.md`、`agents/`、`references/` 和 `scripts/`，不要额外嵌套一层同名目录。重新启动或刷新 Codex 后即可调用。

## 最小调用示例

```text
Use $catia-visual-replica to reproduce the supplied reference image as a detailed, calibrated CATIA V5 visual model.
```

调用时同时提供参考图绝对路径、已知尺寸、视图说明、期望输出目录和允许误差。没有可靠尺度时，应明确要求比例视觉模型，而不是毫米级 1:1 声明。

## 完整工作流

1. 登记每张输入图的绝对路径、像素尺寸、SHA-256、视角和透视校正状态。
2. 使用明确标注或可靠测量建立 X、Y 方向的 px/mm 标定，记录冲突与残差。
3. 初始化非破坏性任务目录，并补全 `data/geometry-manifest.json`。
4. 将对象拆分为连续主轮廓、孔槽、覆盖层、端子、焊盘、文字、Logo 和全部可见 Z 层。
5. 分别追踪左右细节；孔、字腔和嵌套轮廓使用真实闭合内环。
6. 在可唯一识别的专用 CATIA 会话中新建 CATPart，按 manifest 特征 ID 命名 Body 或几何集合。
7. 导出带递增版本号的 CATPart、STEP、STL、正视图、侧视图和斜视图，不覆盖旧版本。
8. 重新打开 CATPart 和 STEP，解析 STL，检查包围盒、关键尺寸、轮廓地标和层叠顺序。
9. 记录全部实际验证、失败、未运行项、假设和不可见区域，再提交完成报告。

详细执行约束见 `SKILL.md`；提示词骨架和交付门槛见 `references/`。

## 两个辅助工具

初始化脚本会创建 `input`、`data`、`review`、`catia` 和 `output` 目录，并以独占模式创建 manifest。已有 manifest 或在并发创建过程中出现的 manifest 会被保留，不会被覆盖。

以下三条脚本命令都以 skill 安装目录为工作目录。运行前先进入该目录：

```powershell
Set-Location -LiteralPath (Join-Path $env:USERPROFILE '.codex\skills\catia-visual-replica')
```

```powershell
python scripts/init_replica_project.py "C:\path with spaces\replica-project" --name replica-project
```

几何阶段校验 manifest：

```powershell
python scripts/validate_manifest.py "C:\path with spaces\replica-project\data\geometry-manifest.json"
```

记录完整交付路径后执行交付阶段校验：

```powershell
python scripts/validate_manifest.py "C:\path with spaces\replica-project\data\geometry-manifest.json" --stage delivery
```

验证器会拒绝空 JSON 对象和缺少必要证据的空骨架。geometry 阶段允许输出路径暂为空；delivery 阶段要求版本化的 CATPart、STEP、STL 和至少三张验证图。

## CATIA 安全规则

- 只在本任务新建且可唯一识别的隔离 CATIA 会话和新 CATPart 中操作；
- 保存、导出、关闭或执行破坏性动作前，重新核对活动文档名和目标绝对路径；
- 所有交付物使用 `_v1`、`_v2` 等递增版本号，禁止覆盖旧版本；
- 不修改、保存、覆盖或关闭用户原有 CATIA 文档；
- 如果目标窗口或文档无法唯一识别，立即停止自动化并报告安全阻塞。

## 精度边界

视觉复刻不等于制造级逆向工程。单张图像无法证明背面和内部构造、材料、装配配合、制造公差或性能。没有额外视图、实物测量、扫描数据或正式工程图时，这些区域必须记为推断或未知。尺寸残差与渲染像素差异应分别报告，不能仅凭像素相似度声称几何准确。

## 目录结构

```text
catia-visual-replica/
├─ README.md
├─ SKILL.md
├─ agents/
│  └─ openai.yaml
├─ references/
│  ├─ prompt-template.md
│  ├─ quality-gates.md
│  └─ v8-success-patterns.md
└─ scripts/
   ├─ init_replica_project.py
   └─ validate_manifest.py
```

任务运行时由初始化脚本在所选项目目录中另行创建 `input/`、`data/`、`review/`、`catia/` 和 `output/`；任务产物不应写入 skill 安装目录。

## 常见问题

**为什么空 manifest 校验失败？**

初始化脚本只生成待填写的骨架。建模前必须登记来源、标定、整体尺寸和至少一个真实特征。

**为什么只有正视图不能确认厚度？**

正视图主要支持 XY 轮廓。Z 高度和层叠需要侧视、斜视、剖面或实物测量；否则必须标为推断或未知。

**为什么脚本不操作当前 CATIA 文档？**

这是防止覆盖或关闭用户工作的安全边界。无法确认专用会话时，生成自动化脚本可以继续，但执行必须暂停。

**如何避免覆盖上一次结果？**

为全部 CATPart、STEP、STL 和验证图使用尚未占用的递增版本号，并在保存前核对目标路径。

## English summary

CATIA Visual Replica turns dimensioned or calibrated product references into detailed CATIA V5 visual models. It emphasizes traceable evidence, asymmetric contour fidelity, real holes and layered solids, isolated-session safety, versioned outputs, and reopen/export validation. Visual replication is not manufacturing-grade reverse engineering; invisible geometry and tolerances require additional evidence.
