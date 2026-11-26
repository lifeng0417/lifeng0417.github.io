# Lifeng Liu — Academic Homepage

公开主页：**https://lifeng0417.github.io/**

个人资料集中维护在 `data.json`。GitHub Actions 在每次推送到 `main` 后自动生成完整的静态 HTML，并发布到 GitHub Pages。姓名、机构、研究经历、论文和学术链接无需运行 JavaScript 即可读取。

## 更新个人资料

在 GitHub 网页中编辑 `data.json`，提交到 `main` 即可。也可以在本地修改后执行：

```bash
python3 scripts/build.py
git add data.json index.html robots.txt sitemap.xml
git commit -m "Update homepage content"
git push
```

常用字段：

- `name`、`title`、`affiliation`：姓名、身份、机构；机构内可用 `\n` 换行。
- `summary`：研究方向。
- `photo`：照片路径，例如 `assets/profile.png`。
- `links`：ORCID、Google Scholar 等学术资料链接。
- `researchExperiences`：研究经历列表。
- `publications`：论文引用列表。
- `lastUpdated`：资料实际更新日期，格式为 `YYYY-MM-DD`，同时用于站点地图。
- `siteUrl`：公开主页的完整 HTTPS 地址。

网页端只改 `data.json` 也会自动发布新内容；仓库根目录的 `index.html` 是本地生成的快照，线上版本以 Actions 的生成结果为准。请修改 `templates/index.html` 调整结构，修改 `styles.css` 调整样式。

## 部署设置与检查

仓库 **Settings → Pages → Build and deployment → Source** 应选择 **GitHub Actions**。

工作流是 `.github/workflows/pages.yml`。在仓库的 Actions 标签页查看 “Build and deploy academic homepage” 是否成功，也可以通过 “Run workflow” 手动部署。

构建脚本只使用 Python 3 标准库，无需安装依赖：

```bash
python3 scripts/build.py --output-dir _site
python3 -m http.server 8000 --directory _site
```

然后访问 http://localhost:8000/。Python 3.6 用户可先 `cd _site` 再运行 `python3 -m http.server 8000`。页面不依赖数据请求，也可以直接打开生成的 `index.html`。

## Google 搜索收录

网站可访问与被搜索引擎收录是两个不同的状态。静态正文、canonical、Person 结构化数据、`robots.txt` 和 `sitemap.xml` 已由构建脚本生成；它们有助于发现和读取内容，但不能保证收录或排名。缺少 robots.txt 本身也不等于禁止抓取。

在 [Google Search Console](https://search.google.com/search-console/) 中：

1. 选择或添加网址前缀资源 `https://lifeng0417.github.io/`，不要选择需要验证整个 `github.io` 域名的 Domain 方式。
2. 完成所有权验证。已有的 `google29e4673bcae3010c.html` 会随网站发布；若它属于当前 Google 账户，可使用该文件继续验证，否则使用 Search Console 为当前账户提供的新验证文件。
3. 在“站点地图”提交 `https://lifeng0417.github.io/sitemap.xml`。
4. 用“网址检查”检查 `https://lifeng0417.github.io/`，确认实时测试可以读取后，点击“请求编入索引”。

验证文件需要一直保留；仅发布验证文件不会自动完成账户验证或索引请求。Google 的抓取可能需要数天到数周，是否收录及何时显示由 Google 决定。参见 [Google 官方重新抓取说明](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl)。

也可把主页链接添加到 Google Scholar、ORCID、学校个人页及 GitHub 个人资料中，方便访问者和搜索引擎发现主页。

## 文件说明

- `data.json`：个人资料的唯一维护入口。
- `templates/index.html`：页面模板。
- `scripts/build.py`：生成静态正文、元数据、robots 和 sitemap，并打包公开资源。
- `index.html`、`robots.txt`、`sitemap.xml`：本地生成快照。
- `styles.css`、`assets/`：样式和照片。
- `google*.html`：Google 所有权验证文件，构建时原样保留。
- `script.js`：保留旧版本页面的兼容资源，新版首页不再加载它。
