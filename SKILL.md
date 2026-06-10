---
name: csmar
description: >-
  CSMAR(国泰安)经济金融研究数据库Python数据接口。基于urllib3+websocket的官方SDK，
  支持登录认证、查询数据库/表/字段、预览数据、条件查询、打包下载等功能。当用户需要从CSMAR数据库
  获取金融经济数据、查询上市公司财务报表、股票市场数据、基金债券数据等时使用此Skill。
triggers:
  - CSMAR
  - 国泰安
  - 金融数据库
  - 财务数据
  - 上市公司数据
  - 股票数据
  - 实证研究数据
  - CSMAR数据接口
  - 国泰安数据库
  - CSMAR API
  - 财务报表数据
  - 基金数据
  - 债券数据
---

# CSMAR 数据接口 Skill

## 概述

CSMAR（China Stock Market & Accounting Research Database）是中国证券市场和财务研究领域的重要数据库，涵盖股票市场、公司研究、基金市场、债券市场、衍生市场、经济研究等18大系列、160+个数据库、4000+张数据表。

本Skill基于CSMAR官方Python SDK（urllib3 + websocket），以API函数调用的形式实现CSMAR数据库的数据查询、下载等功能，方便用户在进行数据分析、实证研究时高效获取CSMAR数据。

**仅限个人注册账号使用**，需在 [cn.gtadata.com](https://cn.gtadata.com) 注册。

**开源仓库说明**：本仓库发布Skill封装层、使用文档和公开的 `csmarapi/` 官方Python SDK文件。SDK文件保留原始作者信息和上游说明。

## 核心能力

- 登录认证（支持账号/手机/邮箱登录，凭证长期保存）
- 查看已购买数据库列表
- 查看数据库下的数据表列表
- 查看数据表中所有字段信息
- 预览数据表内容
- 条件查询数据（支持SQL条件、时间范围筛选）
- 打包下载大数据量文件（WebSocket监听进度）
- 解压和加载下载数据

## 首次使用与凭证管理

**首次使用时，Skill会自动检测是否已保存CSMAR账号凭证：**

- 如果没有保存过凭证，任何数据查询操作都会返回 `need_credentials: true` 提示，要求用户提供账号和密码
- 用户提供账号密码后，凭证会长期保存在本地 `~/.csmar_config.json`（密码经Base64编码存储；Base64不是加密）
- 后续所有操作会自动使用保存的凭证登录，无需重复输入
- 可使用 `csmar_check_auth` 查看当前凭证状态，`csmar_reset_auth` 清除已保存凭证

**安全提醒**：不要将 `~/.csmar_config.json`、`token.txt`、`signCode.txt`、下载数据文件或机构授权数据提交到Git仓库或公开分享。

### Step 1: 首次登录

首次使用必须先登录CSMAR个人账号：

```bash
python3 /workspace/csmar_skill.py csmar_login '{"account": "your_account", "pwd": "your_password"}'
```

登录成功后凭证会自动保存，后续调用无需重复登录。

**如果用户没有提供账号密码就调用了数据查询功能，Skill会返回提示：**

```json
{
  "need_credentials": true,
  "message": "首次使用CSMAR需要提供个人注册账号信息。请提供您的CSMAR账号（用户名/手机号/邮箱）和密码，我将为您保存以便后续自动登录。"
}
```

此时应使用 `AskUserQuestion` 工具向用户询问账号和密码，然后调用 `csmar_login` 完成登录。

### Step 1.1: 检查凭证状态

```bash
python3 /workspace/csmar_skill.py csmar_check_auth '{}'
```

### Step 1.2: 清除已保存凭证

```bash
python3 /workspace/csmar_skill.py csmar_reset_auth '{}'
```

### Step 2: 探索数据结构

#### 查看已购买的数据库

```bash
python3 /workspace/csmar_skill.py csmar_get_dbs '{}'
```

#### 查看某个数据库下的数据表

```bash
python3 /workspace/csmar_skill.py csmar_get_tables '{"database_name": "财务报表"}'
```

#### 查看某个数据表的字段信息

```bash
python3 /workspace/csmar_skill.py csmar_get_fields '{"table_name": "FS_Combas"}'
```

#### 预览数据表内容

```bash
python3 /workspace/csmar_skill.py csmar_preview '{"table_name": "FS_Combas"}'
```

### Step 3: 查询数据

#### 查询记录条数

```bash
python3 /workspace/csmar_skill.py csmar_query_count '{
  "columns": ["Stkcd","ShortName","Accper","Typrep","A001000000"],
  "condition": "Stkcd like '\''3%'\''",
  "table_name": "FS_Combas"
}'
```

#### 查询数据（返回JSON）

```bash
python3 /workspace/csmar_skill.py csmar_query '{
  "columns": ["Stkcd","ShortName","Accper","Typrep","A001000000"],
  "condition": "Stkcd like '\''3%'\'' and Typrep='\''A'\''",
  "table_name": "FS_Combas",
  "start_time": "2018-01-01",
  "end_time": "2019-12-31"
}'
```

#### 查询数据（返回DataFrame表格）

```bash
python3 /workspace/csmar_skill.py csmar_query_df '{
  "columns": ["Stkcd","ShortName","Accper","Typrep","A001000000"],
  "condition": "Stkcd like '\''3%'\'' and Typrep='\''A'\''",
  "table_name": "FS_Combas",
  "start_time": "2018-01-01",
  "end_time": "2019-12-31"
}'
```

### Step 4: 下载大数据量

当数据量较大时，使用打包下载方式（通过WebSocket监听打包进度）：

```bash
python3 /workspace/csmar_skill.py csmar_download '{
  "columns": ["Stkcd","ShortName","Accper","Typrep","A001000000"],
  "condition": "Stkcd like '\''3%'\''",
  "table_name": "FS_Combas",
  "start_time": "2010-01-01",
  "end_time": "2019-12-31"
}'
```

下载完成后解压和加载：

```bash
# 解压
python3 /workspace/csmar_skill.py csmar_unzip '{"file_path": "~/csmardata/zip/xxx.zip"}'

# 加载数据
python3 /workspace/csmar_skill.py csmar_load_data '{"file_path": "~/csmardata/xxx/FS_Combas.csv"}'
```

### Step 5: 退出登录

```bash
python3 /workspace/csmar_skill.py csmar_logout '{}'
```

## 函数参考

| 函数 | 说明 | 必填参数 |
|------|------|----------|
| `csmar_login` | 登录CSMAR数据库（首次需提供账号密码，后续自动登录） | account, pwd（首次必填） |
| `csmar_check_auth` | 检查账号凭证状态（是否已保存、是否已登录） | 无 |
| `csmar_reset_auth` | 清除已保存的账号凭证 | 无 |
| `csmar_get_dbs` | 查看已购买数据库列表 | 无 |
| `csmar_get_tables` | 查看数据库下的数据表 | database_name |
| `csmar_get_fields` | 查看数据表所有字段 | table_name |
| `csmar_preview` | 预览数据表内容 | table_name |
| `csmar_query_count` | 查询记录条数 | columns, condition, table_name |
| `csmar_query` | 查询数据(JSON格式) | columns, condition, table_name |
| `csmar_query_df` | 查询数据(DataFrame格式) | columns, condition, table_name |
| `csmar_download` | 打包下载数据(WebSocket监听进度) | columns, condition, table_name |
| `csmar_unzip` | 解压下载的数据包 | file_path |
| `csmar_load_data` | 加载本地CSV文件数据 | file_path |
| `csmar_logout` | 退出登录 | 无 |

## 参数说明

### columns（字段列表）

字段列表，传入Python列表格式的字符串。可通过 `csmar_get_fields` 查看某张表的所有可用字段。

示例：`["Stkcd","ShortName","Accper","Typrep","A001000000"]`

### condition（查询条件）

类似SQL WHERE子句的条件语句，但不支持 `ORDER BY`（函数已有默认排序方式）。

支持 `limit` 进行分页查询（一次最多20万条记录）：

- 第一次：`"Stkcd like'3%' limit 0,200000"`
- 第二次：`"Stkcd like'3%' limit 200000,200000"`

### startTime / endTime（时间范围）

非必填参数，格式为 `YYYY-MM-DD`，用于筛选数据的时间区间。

**注意**：同一查询条件30分钟内只允许执行一次（涉及condition、startTime、endTime参数）。

### lang（语言）

字符串类型：`"0"` 中文（默认）、`"1"` 英文、`"2"` 繁体

### belong（归属）

字符串类型：`"0"` 国内（默认）、`"1"` 国外

## Python代码调用

除命令行外，也可以在Python代码中直接调用：

```python
from csmar_skill import dispatch

# 登录
dispatch("csmar_login", {"account": "your_account", "pwd": "your_password"})

# 查看数据库列表
dispatch("csmar_get_dbs", {})

# 查询数据
dispatch("csmar_query_df", {
    "columns": ["Stkcd","ShortName","Accper","Typrep","A001000000"],
    "condition": "Stkcd like'3%' and Typrep='A'",
    "table_name": "FS_Combas",
    "start_time": "2018-01-01",
    "end_time": "2019-12-31"
})
```

## 常见数据库与表

| 数据库 | 常用表名 | 说明 |
|--------|----------|------|
| 财务报表 | FS_Combas | 资产负债表 |
| 财务报表 | FS_Comins | 利润表 |
| 财务报表 | FS_Comscfd | 现金流量表 |
| 股票市场 | STK_MKT_Dalyr | 日个股回报率 |
| 股票市场 | STK_MKT_Monthly | 月个股回报率 |
| 公司研究 | STK_ListedCoInfoChg | 上市公司信息变更 |
| 治理结构 | CG_Shareholder | 股东信息 |
| 基金市场 | Fund_Maininfo | 基金基本信息 |

## 技术架构

- **HTTP通信**：urllib3（官方SDK原生使用）
- **WebSocket**：websocket-client（用于打包下载进度监听）
- **Token管理**：登录后写入 `token.txt`，后续请求通过Header携带Token
- **配置管理**：URL地址通过 `config.ini` 配置，`UrlUtil` 类读取
- **数据展示**：prettytable（ReportUtil类）

## 注意事项

1. **账号要求**：仅限个人注册账号，不能使用机构账号
2. **数据权限**：需在所在单位IP范围内注册，才能拥有单位已购数据权限
3. **查询限制**：一次最多加载20万条记录，超量需使用limit分页
4. **频率限制**：同一查询条件30分钟内只允许执行一次
5. **下载路径**：打包下载的文件默认保存在 `~/csmardata/zip/` 目录下
6. **解压路径**：解压后的文件默认保存在 `~/csmardata/` 目录下
7. **SDK依赖**：urllib3、websocket-client、pandas、prettytable
8. **授权边界**：开源许可证覆盖本Skill封装代码和文档；`csmarapi/` SDK文件保留原始上游作者信息。本仓库不授予CSMAR服务接口、官方文档或下载数据的额外权利
