# 自行导入 MARD 221 色卡 / Import your own MARD 221 palette

## 中文

本项目开源代码和 Skill，不分发或自动下载色卡数据。请使用你自行测量且有权使用的数据，或已获许可的供应商 CSV；网上可浏览不代表允许转载。不要用测试中的虚构色值制作实物。

1. 准备 UTF-8 CSV（允许 BOM），第一行为 `code,hex`，或 `code,name,hex`。`code` 是色号；`hex` 必须为 `#` 加六位十六进制数字；`name` 可选。不要复制本仓库的测试色值作为真实色卡。
2. 必须恰有 221 行数据，每个色号只出现一次：A1–A26、B1–B32、C1–C29、D1–D26、E1–E24、F1–F25、G1–G21、H1–H23、M1–M15。291 色扩展、缺失、重复、非法色号和非法 HEX 都会被拒绝。
3. 把文件放在仓库外的私人目录。以下 `USER_MARD_221.csv` 是占位文件名，请替换为你的路径；含空格时加引号。
4. 在仓库根目录验证，不会调用 AI：

```powershell
python -c "from pathlib import Path; from scripts.make_bead_pattern import load_palette; import sys; print(len(load_palette(Path(sys.argv[1]))))" "USER_MARD_221.csv"
```

成功应显示 `221`。这只确认格式；请自行确认来源授权与颜色准确性。以下示例适用于明确请求 52×52 最多 30 色、78×78 最多 40 色的情况；未要求扩展色数时按 Skill 默认限制执行：

```powershell
python scripts/make_bead_pattern.py input.png output-52 --palette "USER_MARD_221.csv" --grid-size 52 --max-colors 30
python scripts/make_bead_pattern.py input.png output-78 --palette "USER_MARD_221.csv" --grid-size 78 --max-colors 40
```

真实人像须先按 [SKILL.md](../SKILL.md) 完成 Q 版艺术设计。以上命令仅示范导入，不替代艺术处理。白色豆是实际色号，空格是透明；白色/高光要求按导入表的真实 RGB 验证。

自托管服务设置 `BEAD_PALETTE_PATH` 为运营者私有 CSV 路径，容器中使用只读挂载。不要将 CSV 打包进镜像或 Git。缺失或无效色卡会在图片下载和付费 AI 调用之前报错。AI 使用自己的密钥与额度。

## English

This project publishes code and the Skill, not a color dataset. Supply measurements you are entitled to use or a licensed vendor CSV. Publicly viewable data is not automatically licensed for redistribution. Do not use the fictional test colors for real beads.

Use UTF-8 CSV (optional BOM) with required `code,hex` columns and optional `name`. Each HEX value must be `#` followed by six hexadecimal digits. Include exactly the 221 unique standard codes listed above. Missing, duplicate, malformed and extension codes are rejected; a 291-entry table is not accepted.

Keep the CSV outside the repository. Replace `USER_MARD_221.csv` in the validation and conversion commands above with your private file path. Validation checks schema and code coverage, not manufacturer certification, color accuracy, or licensing. Preserve source, permission, revision date and file hash with your private project records.

For self-hosting, set `BEAD_PALETTE_PATH` to an operator-controlled CSV, mounted read-only. No request parameter exposes arbitrary server file paths. Invalid configuration stops before source download or a paid AI request. Supply your own provider credentials; the author's account is not used. Synthetic CI fixtures exercise matching and white-bead behavior without distributing real palette values.
