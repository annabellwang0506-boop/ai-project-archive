# 新闻写作模型微调 · 数据集与训练管线

**一句话定位**：从"素材→成稿"配对数据自动构建 Alpaca 格式数据集，用 Colab 免费 T4 跑 QLoRA 微调新闻写作模型的完整管线。

## 背景与产物
| 文件 | 内容 |
|---|---|
| `make_dataset.py` | 素材/成稿文件夹 → Alpaca JSON 自动转换 |
| `train_news.json`、`train_v1.json` | 训练集 |
| `sample_news_alpaca.json` | 格式样例 |
| `news_finetune_colab.ipynb` | Colab 一键训练笔记本（含排错记录：参数废弃、bitsandbytes） |
| `finetune_*.zip` ×3、`material_pack_sample.zip` | 打包版（含 10 对虚构素材示例） |

## 运行
Colab 免费档 T4 即可复跑；本地需 torch + peft + bitsandbytes。

## 原项目
本项目完整代码存档

## 状态
✅ 管线完整（脚本+数据+笔记本）。
