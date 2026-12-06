<div align="center">

# 面经 Notes · 开发面经与高频题库

**收录真实开发面经、技术栈考点归类与高频精选背题的单文件静态站点，持续更新，托管于 GitHub Pages**

[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Live-2ea44f?style=flat-square&logo=github)](https://lysheon.github.io/interview-notes/)
[![内容更新](https://img.shields.io/badge/%E9%9D%A2%E7%BB%8F-%E6%8C%81%E7%BB%AD%E6%9B%B4%E6%96%B0-0284c7?style=flat-square)](https://lysheon.github.io/interview-notes/#/logs)
[![技术方向](https://img.shields.io/badge/%E6%96%B9%E5%90%91-Java%20%C2%B7%20Go%20%C2%B7%20C%2B%2B%20%C2%B7%20AI-0d9488?style=flat-square)](https://lysheon.github.io/interview-notes/#/topics)
[![Zero Build](https://img.shields.io/badge/Build-Zero%20Config-64748b?style=flat-square)](#-技术实现与本地维护)

<br />

[**🌐 立即在线刷题**](https://lysheon.github.io/interview-notes/) · [**📖 页面功能详解**](#-页面功能与交互详解) · [**🔥 高频精选板块**](#-高频精选板块一览) · [**🛠️ 站长管理与维护**](#️-站长管理与数据维护)

</div>

---

## 📊 站点结构与功能导览

站点采用**单文件零构建架构**（数据与前端逻辑全部内嵌于 `index.html`），覆盖 Java / Go / C++ / AI 应用 / 全栈 / 云原生等开发方向，支持在线直接浏览刷题与站长模式增量导入更新。

```mermaid
flowchart LR
    A["index.html (单文件题库)"] --> B["首页概览 (#/home)"]
    A --> C["完整面经 (#/logs)"]
    A --> D["知识点分类 (#/topics)"]
    A --> E["高频计数 (#/freq)"]
    B --> F["全局四维检索 (⌘K / /)"]
    C --> G["单场原题与导出 Markdown"]
    D --> H["右侧解析抽屉 & 相关面经出处"]
    E --> I["背题模式 & 全站去重统计"]
```

---

## 📖 页面功能与交互详解

### 1. 首页全景 · 一眼直达高频热点

![首页概览](./assets/01-home.png)

打开站点即进入 `#/home` 首页，核心入口集中在一屏内呈现：
- **全站高频热点榜单**：自动汇总当前出现频次最高的核心考点及代表公司，右侧附带常用技术栈快捷直达入口。
- **三栏快速导航卡片**：
  - **最新面经**：按公司与日期倒序展示近期收录的面经场次与题量；
  - **知识点专题**：汇总各技术栈真题分布，点击直达对应专题；
  - **高频精选模块**：一键进入各专项高频清单。

---

### 2. 完整面经 · 多维度筛选与原题回溯

![完整面经列表](./assets/02-logs.png)

切换至「**完整面经**」（`#/logs`），可按公司、面试轮次与时间线还原真实面试现场：
- **多维精准过滤**：支持**多词空格组合搜索**（如 `字节 二面 redis`），配合**按公司筛选**、**轮次筛选**（笔试 / 一面 / 二面 / 三面 / 终面/HR / 技术面）、**招聘类型筛选**（校招 / 实习 / 社招）以及多种排序方式（按时间、轮次、题量、公司名称）。
- **热门公司快捷标签**：一键过滤大厂高频面经记录。
- **单场面试详情**：点击任意卡片进入详情页（`#/logs/<id>`），按序号完整展示当场所有提问，支持一键**复制题目**、**导出单场 Markdown** 以及上下篇面经连续翻阅。

---

### 3. 知识点分类 · 技术栈归类与解析抽屉

![知识点分类与解析抽屉](./assets/03-topics-drawer.png)

进入「**知识点分类**」（`#/topics`），所有真题按技术栈纯净归类，方便集中突破薄弱项：
- **技术专题目录**：涵盖 `Java 与并发`、`AI / Agent`、`MySQL`、`Redis`、`系统设计与 MQ`、`网络与 OS`、`算法手撕`、`Golang`、`项目与综合` 等专题，支持按高频次数或最近出现时间排序。
- **右侧解析抽屉**：点击列表中的任意考点，右侧平滑弹出详情抽屉，同步呈现**结构化参考解析**与**关联面经出处**（支持点击直接跳转至对应场次面经原文）。

---

### 4. 高频题库 · 精选背题模式与全站统计

![高频题库与背题模式](./assets/04-freq-blind.png)

「**高频计数**」（`#/freq`）提供两种互补的刷题视图，适合考前冲刺与查漏补缺：
- **精选高频模块**：围绕「行为与流程」「技术专题」「系统设计与排查」「实习项目与 HR」四大板块提炼高频模块。点击右上角「**展开要点**」即可开启**背题模式**，在列表内直接展开/收起每道题的核心得分点，也支持导出当前模块或 Top 100 为 Markdown。
- **全站去重统计**：自动对全站真题做聚合去重与频次排行，支持按公司与 5 类题型（`八股`、`算法`、`AI/Agent`、`系统设计`、`项目/综合`）交叉筛选。

---

### 5. 全局快捷检索 · 四维即时定位 (`⌘K` / `/`)

![全局检索弹窗](./assets/05-search-cmdk.png)

在任意页面按下 **`⌘K`**（macOS）/ **`Ctrl+K`**（Windows/Linux）或 **`/`** 即可呼出全局搜索面板：
- 支持**空格分隔多关键词组合**（如输入 `字节 redis`），自动高亮匹配结果；
- 同时检索**公司、精选高频考点、技术专题、面经原文**四个维度，配合 `↑` `↓` 与 `Enter` 全键盘操作直达目标内容。

---

## 🔥 高频精选板块一览

<details>
<summary><strong>点击展开全部 4 大板块精选模块目录</strong></summary>

<br />

| 所属板块 | 涵盖细分模块 |
| --- | --- |
| **行为与流程** | 行为与流程必考 |
| **技术专题** | AI 开发 / Agent、Java / JVM / 并发、Spring / Spring Boot、Golang、MySQL、Redis、消息队列、计算机网络、操作系统 & 云原生、算法 / 手撕、微服务 & RPC / 注册中心 |
| **系统设计与排查** | 系统设计场景、线上问题排查、性能优化实战 |
| **实习项目与 HR** | 项目深挖套路、软素质与协作、HR 必问题 |

</details>

---

## ⌨️ 快捷键速查

| 快捷键 | 功能说明 |
| --- | --- |
| `⌘K` / `Ctrl+K` / `/` | 随时呼出全局四维检索弹窗 |
| `↑` / `↓` / `Enter` | 在检索弹窗中上下选择并直达目标条目 |
| `ESC` | 关闭检索弹窗或当前浮层 |

---

## 🛠️ 站长管理与数据维护

> [!TIP]
> 支持两种增量更新方式：往仓库 [`notes/`](./notes/) 目录提交 `.md` 或语雀 `.lakebook` 文件（Actions 自动构建上线），或在网页右上角「**站长管理**」中在线录入与导出。

- **方式一：往 `notes/` 目录提交（推荐，全自动构建上线）**
  - 直接在 GitHub 网页或本地将新的 Markdown 面经（按 `# 公司 岗位 日期` + 问题列表编写）或语雀导出的 `.lakebook` 放入 `notes/` 目录；
  - 提交到 `main` 分支后，GitHub Actions 会自动运行脚本完成去重与**技术栈自动分类打标**，生成最新 `data/updates.json` 并重新部署 GitHub Pages，所有访客立即可见。
- **方式二：网页端「站长管理」**
  - 在线收录新面经、编辑/删除已有记录、为高频题补充参考解析；
  - 支持导入 **JSON / Markdown (`.md`) / 语雀 (`.lakebook`)** 增量预览，支持一键导出单场/精选模块/Top 100 Markdown 与全站 JSON 数据备份；
  - 内置本地访问统计，部署至公网域名后支持启用不蒜子或自定义统计 API。

---

## 📦 技术实现与本地维护

```text
interview-notes/
├── index.html                  # 单文件前端应用（内置基础库并自动合并 data/updates.json）
├── notes/                      # 增量面经源文件目录（支持 .md 与语雀 .lakebook）
├── data/updates.json           # 自动构建生成的轻量增量数据包
├── scripts/build_updates.py    # 增量解析、去重与关键词自动分类打标脚本
├── worker/                     # Cloudflare Worker + D1 全网访问计数接口
│   ├── src/index.js            # 边缘计数逻辑（PV 累加 + IP 哈希 UV 去重）
│   └── wrangler.jsonc          # Worker 与 D1 绑定配置
├── .github/workflows/pages.yml # 自动构建与 GitHub Pages 发布工作流
├── .gitignore                  # Git 忽略规则（macOS / Python / Wrangler / IDE）
├── assets/                     # README 页面截图与说明资源
└── README.md                   # 项目文档
```

- **技术栈**：HTML5 + Vanilla JavaScript + Tailwind CSS (CDN) + Lucide Icons + Python 3（构建脚本）+ Cloudflare Workers & D1（访问统计）
- **数据存储**：基础题库内嵌于 `index.html`，增量数据存放于 `data/updates.json` 并由前端启动时自动合并，站长模式下的本地临时修改保存在浏览器 `localStorage` 中
- **本地运行**：直接下载单个 `index.html` 双击即可离线使用全部功能与全部面经（构建脚本会自动将 `notes/` 增量面经一并内嵌进 `index.html`）
- **线上托管**：通过 GitHub Actions 自动构建内嵌最新面经的 `index.html` 与 `data/updates.json`，并部署至 GitHub Pages
