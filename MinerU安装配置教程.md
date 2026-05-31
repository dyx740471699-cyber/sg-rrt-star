# MinerU 安装配置教程

> PDF/文档精确提取工具 — 用于学术文献的数据提取

## 1. 安装 Node.js

MinerU 通过 npm 安装，需要先装 Node.js。

去 https://nodejs.org 下载 LTS 版本，安装后验证：

```bash
node --version
npm --version
```

## 2. 安装 MinerU CLI

```bash
npm install -g mineru-open-api
```

验证：

```bash
mineru-open-api version
```

## 3. 获取 API Token（可选，flash-extract 不需要）

打开 https://mineru.net/apiManage/token，注册/登录后复制 Token。

```bash
mineru-open-api auth
```

按提示粘贴 Token 即可，保存后在 `~/.mineru/config.yaml`。

## 4. 两种提取模式

| 模式 | 命令 | Token | 限制 |
|------|------|-------|------|
| 快速 | `flash-extract` | 不需要 | 10MB / 20页 |
| 高精度 | `extract` | 需要 | 更高 |

```bash
# 快速提取
mineru-open-api flash-extract file.pdf -o ./out/

# 高精度提取（支持 md/html/latex/docx/json）
mineru-open-api extract file.pdf -o ./out/ -f md
```

**支持的输入格式**：PDF、图片（png/jpg/webp等）、Word、PPT、Excel、URL。

## 5. 日常使用

```bash
# 快速提取 PDF
mineru-open-api flash-extract 文件.pdf -o ./out/

# 高精度提取为 Markdown
mineru-open-api extract 文件.pdf -o ./out/ -f md

# 提取为 HTML
mineru-open-api extract 文件.pdf -f html

# 从图片提取
mineru-open-api extract 图片.png -f md

# 批量提取
mineru-open-api extract *.pdf -f md
```

## 6. 在本项目中的应用

MinerU 可用于：
- 从参考文献PDF中精确提取文字/公式/表格
- 批量处理学术文献用于文献综述
- 将扫描版论文转为可编辑格式

---

*本教程基于 MinerU 官方文档整理，最后更新 2026年5月*
