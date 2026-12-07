# Neuroimaging Results Report | 神经影像结果报告

[中文](#中文) · [English](#english) · [MIT License](LICENSE)

## 中文

一个从已有神经影像统计结果、图表和样稿生成或排版**可编辑 Word（.docx）**报告的 Codex Skill。它不替代统计分析，也不会把模拟或未核实结果写成实测结论。

- 默认「1 方法 / 2 结果」，保留编号标题，不加目录。
- 中文宋体（SimSun）、英文和数字 Times New Roman；表格白底黑字、无底纹；保留科学图必要的颜色。
- 优先使用指定样稿、同项目确认的成稿或近约 15 天同类成稿。可只排版，保留原文、数字和结论。

### 安装

在另一台电脑的 Codex 中发送这一行，让内置的 Skill 安装器安装：

```text
$skill-installer 从 https://github.com/Learner97/neuroimaging-results-report/tree/main/skills/neuroimaging-results-report 安装这个 Skill。
```

也可以在 GitHub 点 **Code → Download ZIP**，解压后，将仓库里的 `skills/neuroimaging-results-report` 整个文件夹复制到 `$CODEX_HOME/skills/`。若未设置 `CODEX_HOME`，使用：

- Windows：`%USERPROFILE%\.codex\skills\`
- macOS/Linux：`~/.codex/skills/`

确保 `SKILL.md` 直接位于复制后的 `neuroimaging-results-report` 文件夹中，保留 `references/`。新开 Codex 会话后调用；如未显示，重启 Codex。已安装旧版时，请先备份自己的改动，再替换整个 Skill 文件夹。

### 使用示例

```text
$neuroimaging-results-report 用当前项目的统计表和图生成结果报告。
$neuroimaging-results-report 这份 Word 只排版，不润色，不改数字或结论。
```

Skill 本身无需额外依赖。生成和预览 Word 需要当前 Codex 环境具备相应工具；准确显示指定字体需要系统已安装字体。本仓库不含字体、研究数据或真实报告。

## English

A Codex skill for generating or formatting **editable Word (.docx)** reports from existing neuroimaging statistics, figures, tables, and example reports. It does not replace statistical analysis or present simulated or unverified values as observed findings.

- Numbered Methods and Results by default, with no table of contents.
- SimSun for Chinese, Times New Roman for Latin text and numbers, unshaded black-on-white tables, and informative color preserved in scientific figures.
- Prefer a supplied template, an approved report from the same project, or a similar finished report from the last ~15 days. Formatting-only mode preserves the wording, values, and conclusions.

### Installation

Send this line in Codex on the other computer to install it with the bundled skill installer:

```text
$skill-installer Install the skill from https://github.com/Learner97/neuroimaging-results-report/tree/main/skills/neuroimaging-results-report
```

Alternatively, choose **Code → Download ZIP** on GitHub, extract it, and copy the entire `skills/neuroimaging-results-report` directory to `$CODEX_HOME/skills/`. If `CODEX_HOME` is unset, use:

- Windows: `%USERPROFILE%\.codex\skills\`
- macOS/Linux: `~/.codex/skills/`

Keep `SKILL.md` directly inside the copied `neuroimaging-results-report` folder and retain `references/`. Start a new Codex session, or restart Codex if the skill does not appear. To update an existing installation manually, back up your changes and replace the entire skill folder.

### Usage

```text
$neuroimaging-results-report Draft a results report from this project's existing tables and figures.
$neuroimaging-results-report Format this Word file without editing the text, values, or conclusions.
```

The skill itself has no extra dependencies. Word generation and preview depend on the document tools available in your Codex environment; accurate rendering requires the named fonts to be installed. Fonts, research data, and real reports are not included.
