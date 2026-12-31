# create-user-preferred-ppt

个人偏好的中文科研汇报、学术答辩、组会与项目讨论 PPT 制作 Skill（含完整母版模板、PDF 预览、标准控件示范与拼写波浪线清理脚本）。

## 仓库结构

```text
create-user-preferred-ppt/
├── SKILL.md                           # Agent Skill 主规范
├── assets/
│   ├── user-preferred-template.pptx   # 7 页新版模板（灰封面 + 藏青×琥珀金×绛红主题 + 4 页控件示范）
│   └── user-preferred-template.pdf    # 模板 PDF 预览版（PowerPoint 原生导出）
└── scripts/
    └── clean_proofing.py              # 清理 DrawingML 拼写波浪线脚本（零外部依赖）
```

## 模板直链

- PPTX 模板直链：https://raw.githubusercontent.com/yuzhTHU/create-user-preferred-ppt/main/assets/user-preferred-template.pptx
- PDF 预览直链：https://raw.githubusercontent.com/yuzhTHU/create-user-preferred-ppt/main/assets/user-preferred-template.pdf

## 清理脚本用法

```bash
python scripts/clean_proofing.py input.pptx output.pptx
```
