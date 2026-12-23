# REFramework 简体中文移植版 · Nightly 01481

基于 [praydog/REFramework 的 186a3435](https://github.com/praydog/REFramework/commit/186a3435b7ce4ff4ac270aa9f9605436c7836786)，沿用[花舞 01424 移植分支](https://github.com/Yeemo97/REFramework/tree/ef6c4bbcda127e688846bbad09e56f9dc9bcf97f)的 4,614 条基础词库和 21 条补充词。新增 263 个键，修订 72 条译文及旧标题。合计 4,898 个键，含部分第三方 MOD 的词条。

## 在《怪物猎人：荒野》PC 版中使用

1. 完全退出游戏。先把游戏根目录原有的 dinput8.dll 备份到游戏目录以外。
2. 从本分支的 Actions 构建产物中只解压 dinput8.dll，放在 MonsterHunterWilds.exe 旁边。reframework_revision.txt 仅用于核对构建提交。
3. 保留原有脚本、插件和配置。无需额外安装字体包或汉化 Lua。按 Insert 或已绑定的菜单键，在“关于”查看 Nightly 01481 (186a3435)。
4. 若要回退，完全退出游戏后放回备份的 DLL。若此前未安装 REF，移走本次加入的 DLL 即可。

默认字体使用上游内置的简体中文字体。若自选字体缺字，可在“设置 → 字体”选择默认字体。部分脚本会自己指定字体或绘制界面，词库无法覆盖所有动态文本。此版不记录未翻译文本。

## 从 01481 外置词库版切换

退出游戏并备份当前 DLL，换上本分支编译的 dinput8.dll 即可。此版本直接读取内置词库，不读取 reframework/translations.txt。可以保留原词库用于回退，切勿删除整个 reframework 目录。

若需要核对安装文件，在游戏目录打开 PowerShell，运行 `Get-FileHash .\dinput8.dll -Algorithm SHA256`，将结果与对应构建的 Actions 摘要中的 DLL SHA256 对照。压缩包的校验值与 DLL 的校验值不同。

## 维护和验证

- 新译文放在 src/huawu_dict/zh_01481.json。键为界面原文，保留换行、大小写和格式占位符。控件的隐藏 ID 沿用上游英文。
- 在全新检出、已拉取子模块的源码目录运行一次 `python -X utf8 dev/apply_huawu_i18n.py`，再按 .github/workflows/build-huawu.yml 用 MSVC x64 Release 构建。生成的词典仅在构建机使用。
- 独立 ImGui 测试检查控件 ID、翻译后的文本宽度、输入内容和格式参数。构建完成后 dev/verify_huawu_dll.py 检查 PE 架构和中文词条。
- 独立界面测试不包含游戏渲染。实机验证应检查启动、字体和菜单布局、脚本勾选、插件加载、自由视角快捷键及重启后设置保留情况。
