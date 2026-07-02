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

示例输出：
```json
{"examples/pr.md": {"images_checked": 2, "passed": false}}
```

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
