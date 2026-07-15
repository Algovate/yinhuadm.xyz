# Yinhua Anime Scraper CLI

一个用于采集 [樱花动漫 (yinhuadm.xyz)](https://www.yinhuadm.xyz) 视频及剧集信息的命令行工具。支持通过 `cloakbrowser` 自动破解加密，解析出真实的 `.m3u8` 视频播放源地址。

## 功能特性
*   **最新更新采集 (`index`)**：一键采集网站首页的所有动漫番剧元数据（标题、封面、状态、详情页链接）。
*   **番剧搜索 (`search`)**：根据关键字快速检索对应的动漫番剧，获取搜索匹配的简要列表。
*   **特定番剧采集 (`detail`)**：支持采集指定动漫详情页，自动抓取并整理全部的播放源和剧集列表。
*   **视频源解析 (`--resolve-streams`)**：集成 [CloakBrowser](https://github.com/CloakHQ/cloakbrowser)，模拟真实浏览器行为以通过 JS 混淆与 AES 加密，自动抓取真实的 `.m3u8` 直播流链接。
*   **多格式输出**：支持输出友好的终端表格文本或结构化的 JSON 数据。

## 运行环境与安装

### 1. 克隆/打开项目目录
确保你已进入项目所在文件夹。

### 2. 创建并激活虚拟环境
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖项
```bash
pip install -r requirements.txt
```

### 4. 安装 CloakBrowser 浏览器内核
由于需要启动无头浏览器捕获网络请求，必须下载对应的 Chromium 二进制文件：
```bash
playwright install chromium
```

## 使用说明

### 1. 首页采集 (`index`)
默认采集首页最新更新：
```bash
# 输出文本表格
python -m yinhua index

# 输出带有剧集列表的 JSON 格式数据
python -m yinhua index --with-episodes --output json > out.json
```

### 2. 搜索番剧 (`search`)
搜索相关关键字：
```bash
python -m yinhua search 仙逆
```

### 3. 单番详情页采集 (`detail`)
抓取特定番剧的所有剧集播放链接：
```bash
python -m yinhua detail https://www.yinhuadm.xyz/v/29099.html
```

#### 高级用法：解析真实 `.m3u8` 直播流
加上 `--resolve-streams` 参数。此操作将调用 CloakBrowser 无头浏览器模拟播放以解密地址，每集大约耗时 3.5 秒。
```bash
python -m yinhua detail https://www.yinhuadm.xyz/v/29099.html --resolve-streams --output json > detail_out.json
```

## 命令行命令与选项一览

### 子命令

*   **`index`**：采集首页更新列表。
    *   `--output` (`text` | `json`): 输出格式 (默认: `text`)。
    *   `--with-episodes`: 是否顺带请求每个剧集详情。
    *   `--resolve-streams`: 配合 `--with-episodes`，解析出具体每一集的真实 m3u8 地址。
*   **`search`**：根据关键字检索相关番剧。
    *   `keyword` (必填): 番剧名称。
    *   `--output` (`text` | `json`): 输出格式。
*   **`detail`**：抓取并解析特定番剧页面。
    *   `url` (必填): 动漫详情页链接 (格式: `https://www.yinhuadm.xyz/v/XXXXX.html`)。
    *   `--output` (`text` | `json`): 输出格式。
    *   `--no-episodes`: 不提取播放剧集列表，只获取番剧元数据。
    *   `--resolve-streams`: 直接解析真实的 m3u8 视频流地址。

## 免责声明
本工具仅用于学习与技术研究目的。请勿用于大规模商业爬取或可能对目标服务器造成负担的恶意访问。因使用本工具产生的一切后果由使用者自行承担。
