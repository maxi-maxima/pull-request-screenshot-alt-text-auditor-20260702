# Pull Request 截图 Alt 文本审计器

## 解决的痛点
PR 越来越多地包含截图和生成媒体，但缺失或模糊的 Alt 文本会降低可访问性，也让后续检索困难。

## 为什么现在值得做
浏览器 Agent、UI 检查和多媒体工具让开发流程更视觉化，小型可访问性门禁能立即落地。

## 安装 / 运行
需要 Python 3.9+，运行时不依赖第三方包。

```bash
python pr_screenshot_alt_auditor.py --help
```

## 示例
输入：
```text
![screenshot](after.png)
![Checkout page showing coupon error](coupon.png)
```

命令：
```bash
python pr_screenshot_alt_auditor.py examples/pr.md --json
```

第一张图片只写了“screenshot”，报告会标出它的起始行。
```json
{
  "examples/pr.md": {
    "images_checked": 2,
    "findings": [
      {"line": 1, "type": "markdown", "src": "after.png", "problem": "missing_or_vague_alt_text"}
    ],
    "passed": false
  }
}
```

## 在 CI 中使用

文本模式下，任一文件有问题就返回退出码 1。`--json` 默认在扫描完成时返回 0。加上 `--fail-on-findings` 可以保留 JSON 报告，同时让 CI 在发现问题时失败。

```bash
python pr_screenshot_alt_auditor.py examples/pr.md --json --fail-on-findings
```

工具检查行内 Markdown 图片和 HTML `<img>` 标签，支持跨行标签。HTML 图片只读取实际的 `alt` 属性。空白说明和 `image`、`screenshot`、`screen shot` 都会被标记，匹配时忽略大小写。

工具会跳过 HTML 注释、单行反引号代码和顶层围栏代码块。引用式图片和深层嵌套的 Markdown 仍需人工核对。

## 自检
```bash
python -m unittest discover -v
```

## 路线图
- 增加更多生态规则。
- 输出 GitHub Actions 注释。
- 支持 SARIF/JSON Lines 以便 CI 使用。

## License
MIT
