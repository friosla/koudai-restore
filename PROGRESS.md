# 原版 240×320 按键客户端 · 2026-11-28

已归档旧独立 MIDlet。H2 已选方案 A，沿用原包 Heart 和本地服务端。T0–T4 已交付。阶段 2.5 已通过本地回归，待独立审核。原包 SHA-256 为 7dddaaca43354863e7d749d1fde7860fa97a8eb3c236eaa1eda5333c99061f2a。

## 阶段 2.5 交付

- 2026-11-28，原版 240×320 客户端的 F1–F4、S1–S5 与 HTTP 普通 A/B 全部跑通。完整回归保留 242 张模拟器截图、203 份原始请求样本，10 项 pytest 和 11 组冒烟通过。另用空 RMS 复测右软键缓存缺失、刷新和 5 键菜单。两轮均为零 crash 上报、零未捕获异常、零未处理命令。
- 正常启动使用 `work/run.sh`，本地模拟服务端将角色按账号和槽号写入 `work/data/save.db`。回归使用隔离的 RMS、数据库和抓包目录。已实测角色与坐标跨客户端和服务端重启恢复。
- 已交付两张占位地图、传送、NPC 接交任务、剧情和即时瓦片更新、带宠物的完整战斗、多级菜单、输入及倒计时。场景、美术布局和数值采用测试夹具；正式闪光镇内容留待阶段三。
- [实机报告与逐项证据](work/docs/smoke_report.md) · [协议字段与客户端行号](work/docs/protocol_spec.md) · [一键回归](work/tests/smoke/run_all.sh)。Gemini 的[协作交付报告](work/research/GEMINI_REPORT.md)作为外部输入，本轮已运行其中的模拟器键位测试。
- 补丁范围比对通过，336 个原成员与原包字节一致。本次交付停在阶段 2.5 独立审核节点。

## 阶段一、二的早期记录

- JDK 17、CFR、Vineflower、JADX、MicroEmulator 均在 work/工具，原版运行入口为 work/run_original.sh。work/captures/screens/original/000-startup.png 为未打补丁原包的游戏公告。
- 46 个 class 均有 javap 文本；原资源清单和脚本在 work/docs/assets_manifest.json、work/tools/extract_all。地图网格与运行时实体由服务端提供。原客户端持有基础图像和原生引擎，详见 work/docs/architecture.md 和 resource_formats.md。
- 本地副本经 work/run.sh 开机。服务端绑定 127.0.0.1:15926，所有模拟响应标 synthetic。实测公告、免注册、选服选线、选角、角色命名表单、建角、占位地图和原生菜单。样本 0032 收到建角，0034 收到地图缓存通知，0035–0039 收到方向移动，见 work/captures。玩家名字仅用于本地合成测试。
- 已确认地图内需模拟器方向键。实测右移发 #4、下移发 #2、左移发 #3、上移发 #1；1 和 9 打开原引擎绘制的测试菜单。截图在 work/captures/screens/movement。
- 本地地图和菜单内容只为验证协议，尚无官方服务端响应样本。正式剧情数据留待阶段三。

## 阶段二交付时的记录

- 最终录制见 work/captures/screens/entry-PI0lnX。0050 原始请求提交角色名阿晴与外观 54，0052 回报 local.sj，0053–0057 报告四向移动。画面与请求分别留档。
- work/docs/protocol_spec.md、client_vs_server.md 和 text_dispatch.tsv 记录已识别的协议和未决字段；work/decompiled/method_issues.tsv 逐项列出三套工具诊断。
- 阶段二交付时尚未验证普通 A/B 的整段 HTTP 交互、原服账号验证、长期角色存档，以及未采样的协议分支。原服历史响应不可得。
- H2 随后已按 SPEC.md 和 CODEX_NEXT.md 选定方案 A。
