# 装饰材料技术规格书

`cad-indesign-material-book` 是一个 Codex Skill。它根据 CAD 材料清单在 InDesign 中制作和更新装饰材料技术规格书，包括汇总表、详情页、效果图和交付核对。它还可以检索你提供的历史材料资料，并按来源调取 PDF 原页。

## 安装到 Codex

已安装支持 `gh skill` 的 GitHub CLI 时，可以运行下面的命令。私有仓库需要先用有访问权限的账号登录 GitHub CLI。

```powershell
gh skill install swell3000/Swell-s-skills cad-indesign-material-book --agent codex --scope user
```

你也可以把完整的 `cad-indesign-material-book` 文件夹复制到项目的 `.agents/skills/`，然后在 Codex 里输入 `$cad-indesign-material-book`。

## 使用

- **编写或更新技术规格书**。提供当前项目的 CAD 图纸或材料清单、可编辑的 InDesign 模板，以及需要填入的效果图。在能运行 Adobe InDesign 的环境中操作。
- **检索历史材料**。提供你有权使用的材料索引 JSON 和来源 PDF。脚本使用 Python 3 标准库，索引格式和命令见[材料库检索指南](references/material-library.md)。

可在 Codex 中输入这句，再附上项目资料。

> 使用 $cad-indesign-material-book，根据我提供的材料清单和 InDesign 模板编写装饰材料技术规格书，核对汇总表和详情页，标出待确认字段。
