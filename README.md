# neuroimaging-results-report

从现有分析代码、模型和结果表撰写 SCI 方法与结果报告，支持原稿局部修订、绘图和 Word 排版。

- 区分只写方法、提值概况、统计结果、局部润色、排版与换图。
- 逐条追溯实际结果版本、有效样本、单位、方向和校正范围。
- 全脑体素统计结果优先按 AAL 汇报。按原簇大小筛选脑区，按指标和对比分组连续编号，脑图保留完整的原统计结果。
- 局部修订保留约定的结构、数字、分点、图表及格式。
- 科研图按项目要求保存代码与独立原图，位图默认按最终尺寸导出 600 dpi。
- 只读 DOCX 对比工具检查正文、表格文字和主文档图片的变化，结合结构与逐页检查验收。

技能入口为 [neuroimaging-results-report](skills/neuroimaging-results-report/SKILL.md)。

可通过 Codex 的 `skill-installer` 安装，提供以下 GitHub 技能目录地址。安装后用 `$neuroimaging-results-report` 调用，或描述任务让 Codex 匹配技能。

https://github.com/Learner97/neuroimaging-results-report/tree/main/skills/neuroimaging-results-report

公开仓库使用示例路径。运行时提供实际输入、输出位置与软件环境，明确只要方案、代码审查或正式执行。已有项目约定和本次明确指令优先。

## 全脑统计三线表与 CSV

按[全脑簇汇报规范](skills/neuroimaging-results-report/references/whole-brain.md)使用 [whole_brain.py](skills/neuroimaging-results-report/scripts/whole_brain.py)。K > 2000 时只列重叠超过 150 个体素的脑区。Word 和 CSV 共用一份记录，峰值按检验类型列为 `Peak T` 或 `Peak F`，混合时分列，单元格仅填数值。生成 Word 需要 `python-docx`。从同网格标签图计算重叠可使用 `nibabel` 和 `numpy`，已有完整计数时无需读取影像。

## 原稿核对

只读比较工具依赖 `python-docx`。

```powershell
python skills/neuroimaging-results-report/scripts/compare_docx.py original.docx revised.docx --preserve text tables images
```

`--preserve` 只填写本次要求保持不变的对象。工具不检查版式、分页、域、页眉页脚等，检查范围见参考文件。

仓库保留技能指令、参考文件及必要辅助脚本，研究数据、真实报告与生成产物不随仓库分发。许可见 [LICENSE](LICENSE)。
