# 示例配置 1：TikTok Shop 西班牙站（ES）女鞋

直接复制以下参数块，配合 `../universal-3stage-workflow.md` 使用：

- **目标市场 / 站点代码**：`西班牙站`（`ES`）
- **目标类目与优先细分款**：`女鞋 (Calzado de mujer / Zapatos)`（优先细分：居家厚底毛毛拖/毛绒勃肯拖 `Zapatillas de casa / Zuecos con pelo`、冬季短靴/雪地靴 `Botines`、软底舒适通勤鞋/德训鞋 `Zapatillas cómodas`）
- **货币与客单价带**：`€18 – €55`
- **佣金门槛**：`≥ 15%`（单单预估佣金 `≥ €3.5`）
- **发货要求**：西班牙本土发货（`is_cross_border = false`）
- **内容竞争上限**：近 7 天销量起爆且全网关联带货视频 `< 150` 条
- **目标口播与字幕语言**：`Español de España（西班牙本土卡斯蒂利亚西语）`（严禁拉美词 `tenis`、`ahorita`、`acá`，统一用 `zapatillas`、`botines`、`comodísimas`、`chollo`、`carrito naranja`）
- **本次选品数 × 提示词数**：`3` 款 × `3` 视角（合计 `9` 条）
- **本地弹药库根目录**：`~/Desktop/爆款弹药库/ES女鞋_<YYYYMMDD>/`
- **ego-browser 已登录 Profile 名称**：`Default`（按本机实际 Profile 修改）
- **飞书多维表格 `app_token`**：`YOUR_FEISHU_BITABLE_APP_TOKEN`（表 3：AI视频与投流测款日报表）
