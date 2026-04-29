# ✨ 性格测试套件

一个用 Python + tkinter 编写的桌面应用，包含 5 个有趣的性格测试模块。

## 📦 模块

| # | 模块 | 说明 |
|---|------|------|
| 🧠 | **性格匹配测试** | 显示所有测试的完成状态并生成综合分析 |
| 🔬 | **MBTI 职业性格测试** | 48 题专业版，测出 16 型人格与职业建议 |
| 💕 | **恋爱默契大挑战** | 12 题异步双人答题，比对答案得出默契度 |
| ⭐ | **星座配对测试** | 输入生日，按星座元素计算匹配度 |
| 🍜 | **口味匹配测试** | 10 题美食人格，6 维度味觉分析 |

## 🚀 直接运行

需要 **Python 3.10+**（自带 tkinter，无第三方依赖）：

```bash
python main.py
```

## 🛠️ 打包成 exe

```bash
pip install pyinstaller
build_exe.bat
```

打包成功后，生成的 exe 位于 `dist/PersonalityTestSuite.exe`，**可双击直接运行**，无需 Python 环境。

## 📂 项目结构

```
testAPI/
├── main.py                    # 程序入口与主面板
├── build_exe.bat              # 一键打包脚本
├── requirements.txt
├── README.md
└── app/
    ├── storage.py             # 本地结果存储 (~/.personality_suite/results.json)
    ├── ui_common.py           # 通用 UI 组件 / 样式
    └── modules/
        ├── personality.py     # 综合分析
        ├── mbti.py            # MBTI 48 题
        ├── love.py            # 恋爱默契
        ├── zodiac.py          # 星座配对
        └── taste.py           # 口味人格
```

## 💾 数据存储

测试结果保存在用户目录下：`%USERPROFILE%\.personality_suite\results.json`，可在主界面点击「清除所有结果」按钮重置。
# compatibility
