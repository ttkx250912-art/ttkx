# 电竞馆 AI 智能运营助手

这是一个基于 **Python + Flask + SQLite + 多 Agent 工作流** 的电竞馆智能运营演示项目。项目可以直接在本地运行，适合用于展示 AI Agent 在电竞馆管理系统中的实际应用效果。

## 项目介绍

传统电竞馆管理通常依赖人工统计，例如营业额、会员活跃情况、设备维护情况和客流高峰等信息都需要管理员手动整理。本项目在基础数据管理的基础上，引入了多个协作式 Agent：

- 数据分析 Agent：统计营业额、订单数量、上座率和热门时段。
- 会员运营 Agent：识别低活跃会员、低余额会员和高价值会员。
- 设备巡检 Agent：根据设备状态、使用时长和维护日期给出巡检提醒。
- 排班建议 Agent：根据最近一周订单时间给出人员安排参考。
- 总控 Agent：根据管理员输入的问题，自动选择对应的子 Agent 进行分析。

项目不依赖外部大模型 API，下载后即可运行。后续也可以扩展为调用大语言模型的版本。

## 功能截图建议

运行项目后，可以在浏览器中打开以下页面进行截图：

1. 运营看板：首页展示营业额、订单、上座率、设备状态等数据。
2. 询问 Agent：输入“今天营业情况怎么样”“有哪些设备需要维护”等问题。
3. 经营日报：系统自动生成一份运营日报，可作为 Agent 工作流结果证明。

## 运行环境

- Python 3.9 或更高版本
- Windows / macOS / Linux 均可运行

## 快速运行

### 方式一：Windows 双击运行

直接双击项目中的 `run.bat` 文件。

### 方式二：命令行运行

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

如果是 macOS 或 Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

启动成功后，在浏览器打开：

```text
http://127.0.0.1:5000
```

## 项目结构

```text
esports_ai_agent_manager/
├── app.py                  # Flask 主程序
├── db.py                   # 数据库初始化和演示数据
├── requirements.txt        # 项目依赖
├── run.bat                 # Windows 一键运行脚本
├── agents/                 # 多 Agent 逻辑
│   ├── coordinator.py      # 总控 Agent
│   ├── data_agent.py       # 数据分析 Agent
│   ├── member_agent.py     # 会员运营 Agent
│   ├── device_agent.py     # 设备巡检 Agent
│   └── schedule_agent.py   # 排班建议 Agent
├── templates/              # 前端页面模板
├── static/                 # CSS 样式
└── data/                   # SQLite 数据库自动生成目录
```

## 可填写到评审表的说明文字

我做了一个面向电竞馆日常管理的 AI 智能运营助手，系统主要用 Python 和 Flask 实现，数据库使用 SQLite 保存演示数据。项目中设计了多个协作式 Agent，包括数据分析 Agent、会员运营 Agent、设备巡检 Agent 和排班建议 Agent。管理员可以在页面中输入自然语言问题，比如“今天营业情况怎么样”“有哪些设备需要维护”“哪些会员适合推送优惠活动”，总控 Agent 会根据问题内容自动选择合适的子 Agent，从数据库中提取相关数据并生成分析结果和运营建议。系统还可以自动生成经营日报，用来帮助管理员快速了解当天营业额、上座率、会员活跃情况和设备风险情况。这个项目可以直接运行，不需要额外配置大模型接口，后续也可以继续扩展为接入大语言模型的智能客服或经营预测系统。

## GitHub 上传方式

如果已经在 GitHub 新建了仓库，可以在项目目录下执行：

```bash
git init
git add .
git commit -m "init esports AI agent manager"
git branch -M main
git remote add origin 你的GitHub仓库地址
git push -u origin main
```

注意：不要把自己的 GitHub 密码、Token、数据库隐私数据提交到仓库。
