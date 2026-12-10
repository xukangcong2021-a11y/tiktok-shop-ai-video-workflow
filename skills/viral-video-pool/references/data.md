# 清单、证据与拆解格式

## 输入清单

示例中的文件和链接替换成用户给定或实际找到的素材。路径相对于清单目录，绝对路径也可用。`id` 可省略，脚本为同一素材类型下的视频来源或文件生成稳定 ID；旧素材沿用已有 ID。

```json
{
  "product": {"name": "本次产品名", "sku": "内部型号", "market": "US"},
  "videos": [
    {"kind": "reference", "url": "https://www.example.com/video/clip", "relation": "同场景", "selectionReason": "入池依据"},
    {"kind": "product", "title": "本品实拍", "file": "footage/demo.mov"}
  ]
}
```

`product.name` 必填，可附 `sku`、`market` 和商品 `url`。每条视频至少提供 `file` 或 `url`，可同时填。`reference` 是对标视频，`product` 是本品素材。`poster` 接收现有封面图片路径，视频可用时优先生成封面。`platform` 会由 URL 推断，可手动指定。支持的其他字段有 `title`、`author`、`authorUrl`、`plays`、`likes`、`comments`、`shares`、`saves`、`duration`、`captured`、`published`、`followers`、`bio`、`cart`、`cartEvidence`、`relation`、`selectionReason`、`metadataSource`。

旧版 `window.MATERIALS = [...]` 导入命令如下。相对 `video` 和 `poster` 路径按旧 `data.js` 所在目录解析；重复加 `--id` 可仅导入有需要的素材。

```bash
python3 script/pool.py import-legacy --data "$OLD_DATA_JS" \
  --product "$PRODUCT_NAME" --market "$MARKET" --manifest "$MANIFEST"
```

## 读取取证文件

`prepare` 输出 `state.json` 和每条的 `evidence/<id>.json`。`directory` 相对于 `--work`，目录里有 `preview.mp4`、`poster.jpg`、单帧和拼图。`cutCandidates` 是可校正的切点，`frames` 给出每张帧图对应的秒数，`sheets[].times` 依照四列拼图从左到右、从上到下排列。`audio.segments` 是语音模型转写，`hasAudio` 表示是否有音轨。歌词、人声重叠、音源和模糊词需额外核对。

需要看某个时刻的更多细节时，从同一预览取邻帧，并保留时间。读入视频自带的转写、字幕、原有逐镜头记录时，核对它们对应同一视频和时间轴。长视频只核实部分区间时写局部拆解。全片无语音轨时可记「无音轨」，有音轨但口播未核实则用空值或明确标注。

## 单条拆解

将以下结构写入 `$RUN_DIR/analysis/<id>.json`。用取证文件的 `mediaKey` 绑定具体版本。以下时间仅作格式说明，内容必须根据实际证据改写。

```json
{
  "mediaKey": "取证文件的 mediaKey",
  "coverage": "partial",
  "evidence": ["本地原片 0–3s 画面", "随片口播转写"],
  "limits": ["仅核实开头 3 秒"],
  "summary": {
    "hook": "开头出现的具体画面、对话或结果",
    "structure": "已核实段落如何接续",
    "productProof": "画面能证明什么，哪些只有口播主张",
    "adaptation": "本品复拍时可操作的画面与验证动作"
  },
  "shots": [
    {"start": 0, "end": 3, "frameTime": 1.2, "primaryTag": "开头", "tags": ["结果先行"], "camera": "手部近景", "visual": "实际可见主体和动作", "voiceover": "已核实词句", "sound": "", "music": "", "text": "", "purpose": "镜头在这条视频中的主要任务"}
  ],
  "transcript": {"voiceOriginal": "", "voiceChinese": "", "screenOriginal": "", "screenChinese": ""}
}
```

`coverage` 为 `full` 时，镜头按顺序连续覆盖 `0` 至 `duration`；`partial` 允许缺口，`limits` 写清范围。`primaryTag` 必填且唯一，从 Skill 的结构词库选择。`frameTime` 可选，有明确相关画面时指定所在镜头内的时间点。`voiceover`、`sound`、`music`、`text` 均可按证据填写或留空。能复用文案时提供原文和中文，注明转写限制；原文已经是中文时保留原文即可。更新视频后重核证据，旧 `mediaKey` 会显示待更新。

## 产品级可复拍规律

有多条已核实的视频可比较时写 `$RUN_DIR/synthesis.json`。每个时间点需落在所引视频已核实的镜头范围内。共性要有不同视频支撑；单条独有的设计可以留在该条拆解内。

```json
{
  "patterns": [
    {
      "name": "结果先行",
      "finding": "对标视频都在开头给出肉眼可见结果，随后交代工具",
      "transfer": "把本品一次完整操作的结果放到首屏，再切近景演示动作",
      "evidence": [
        {"id": "参考视频一的实际 id", "at": 1.0, "label": "参考一"},
        {"id": "参考视频二的实际 id", "at": 2.0, "label": "参考二"}
      ]
    }
  ]
}
```

追加素材时，以 `resolved-manifest.json` 为基础，保留原有条目和 ID，使用同一工作目录、原片归档目录及报告目录续跑。它的文件路径相对于清单所在目录，归档后的路径可以随项目搬移。`--no-asr` 跳过转写，`--whisper-model` 可指定现有 MLX 模型目录。报告随同相对目录 `media/` 及同级 JS/CSS 文件一起搬运。
