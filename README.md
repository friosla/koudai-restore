# koudai-restore

《口袋精灵之英雄大陆》Java ME 客户端的本地还原项目。沿用原版 240×320 按键客户端，通过最小传输补丁连接本地 Python 服务端，逐步补齐协议、地图、剧情和玩法数据。

Local restoration of the original 240×320 Java ME client, with reproducible transport patches, a local Python server, and evidence-based content research. Original game binaries and media are not included.

## 当前状态 / Status

- 已记录的阶段 2.5 基线包含本地连接、角色创建与存档、占位地图、移动、菜单、任务及战斗测试流程。
- 阶段三目标是补齐闪光镇正式内容和数值框架。项目仍在开发，不能把协议测试夹具等同于完整还原的游戏内容。
- 开发状态见 [PROGRESS.md](PROGRESS.md)，当前开发任务见 [CODEX_NEXT.md](CODEX_NEXT.md)，取证任务见 [GEMINI_NEXT.md](GEMINI_NEXT.md)。历史测试结果与本机本次运行结果应分开看待。
- 没有原服历史响应作为完整基准。事实、视频证据、推测和自定义测试数据需要明确区分。

## 仓库内容 / Repository layout

```text
work/
  server/          本地协议端点、游戏逻辑及存档
  tools/           提取、数据编译、反编译和模拟器辅助脚本
  patches/         Java 传输补丁、构建脚本和 WMA 类型桩
  tests/           Python 单元测试和模拟器回归脚本
  data/
    src/           可编辑的 JSON 内容数据
    fixtures/      协议与玩法测试夹具
    schema.sql     内容数据库结构
  docs/            协议、资源格式、报告和历史任务书
  research/        视频取证文本、表格和抽帧脚本
  decompiled/      仅保留人工映射及反编译问题记录
  run.sh           启动本地服务端与模拟器
  run_original.sh  启动未打补丁的原版客户端
视频解析笔记/       按视频整理的研究笔记
客户端素材/
  来源索引.tsv     提取工具使用的资源校验索引，不含图片本体
```

原始 JAR、第三方工具、视频、批量帧图、解包资源、完整反编译产物、构建产物、抓包和个人存档不纳入 Git。文档中的部分证据路径指向这些本地生成物，克隆仓库后不会自动具备对应文件。

## 准备依赖 / Prerequisites

当前脚本以 macOS 的 POSIX shell 环境为基线。Windows 用户可自行评估 WSL；本仓库尚不承诺原生 Windows 的完整启动流程。

1. 安装 Python 3。已有回归脚本使用过 Python 3.14；其他版本的兼容性需要实际测试。服务端使用 Python 标准库，单元测试另需 `pytest`。
2. 安装带 `java`、`javac`、`jar`、`javap` 的完整 JDK 17，并设置 `JAVA_HOME`。脚本未设置该变量时，默认查找 `work/工具/jdk17`。
3. 自行准备 MicroEmulator **2.0.4**，放到 `work/工具/microemulator.jar`。可从 [MicroEmulator 项目](https://sourceforge.net/projects/microemulator/)查找发行包。Java 补丁及模拟器辅助程序编译时都需要这个 JAR。
4. 自行准备有权使用的原始客户端，放到仓库根目录，文件名必须为 `随手口袋.jar`。补丁脚本只接受以下 SHA-256：

   ```text
   7dddaaca43354863e7d749d1fde7860fa97a8eb3c236eaa1eda5333c99061f2a
   ```

仓库不提供原始客户端的下载。其他尺寸或不同版本的客户端不能直接替换这个固定输入。不要把来源索引、原始客户端和不同版本的资源混用。

## 构建与启动 / Build and run

以下命令均在仓库根目录执行。先设置 `JAVA_HOME` 为本机 JDK 17 的绝对路径，并完成上述文件准备。

```sh
# 构建只连接本机的客户端副本；保留原始 JAR。
python3 work/patches/build_local.py

# 由可编辑 JSON 编译内容数据库。
python3 work/tools/build_data

# 启动本地服务端和 240×320 模拟器。
sh work/run.sh
```

服务端监听 `127.0.0.1:15926`。`work/run.sh` 退出时会清理它启动的服务端进程。该服务端面向本地客户端兼容测试，不提供公网部署说明。

- `work/build/kdjl_local.jar`：打补丁后的本地客户端。
- `work/data/content.db`：从 JSON 和 SQL 生成的内容数据库。
- `work/data/save.db`：本地账号和角色存档，不能作为公共测试数据提交。
- `work/build/rms-local/`：模拟器客户端缓存及 RMS。
- `work/captures/`：本地请求与合成响应记录，可能包含测试账号及输入内容。

备份存档时，应同时考虑服务端数据库和客户端 RMS。`KD_DB`、`KD_CAPTURES`、`RMS_HOME` 分别用于指定存档、抓包及模拟器数据位置；回归测试应与个人试玩数据隔离。

## 测试 / Tests

建议把测试环境建在项目内：

```sh
python3 -m venv .venv
.venv/bin/python -m pip install pytest==8.4.2

# 不依赖原始 JAR 或第三方模拟器的 Python 测试。
.venv/bin/python -m pytest -p no:cacheprovider work/tests/test_proto_codec.py work/tests/test_game.py -k 'not test_patch_boundary' -q

# 准备原始 JAR 并完成补丁构建后，运行全部 Python 测试。
.venv/bin/python -m pytest -p no:cacheprovider work/tests -q

# 完整模拟器回归；需 JDK 17、MicroEmulator 和补丁产物。
PATH="$PWD/.venv/bin:$PATH" sh work/tests/smoke/run_all.sh
```

模拟器回归入口及参数见 [work/tools/emulator/README.md](work/tools/emulator/README.md)。仅通过 Python 单元测试不能证明画面、按键或完整主线已经通过验收。

## 可选：重新提取与反编译 / Reproduce research outputs

运行游戏不需要先执行反编译。需要重新生成研究产物时，另行准备：

| 工具 | 脚本使用的版本 | 本地位置 |
| --- | --- | --- |
| [CFR](https://github.com/leibnitz27/cfr) | 0.152 | `work/工具/cfr-0.152.jar` |
| [Vineflower](https://github.com/Vineflower/vineflower) | 1.12.0 | `work/工具/vineflower-1.12.0.jar` |
| [JADX](https://github.com/skylot/jadx) | 1.5.7 | `work/工具/jadx/bin/jadx` |

```sh
python3 work/tools/extract_all
python3 work/tools/decompile
```

`extract_all` 同时读取根目录的原始 JAR 和 `客户端素材/来源索引.tsv`。脚本会重建本地资源与清单。反编译结果仅供交叉核验，人工命名映射保存在 `work/decompiled/mapping.tsv`。

视频取证脚本使用原视频和本地抽帧工具，运行前需查看各脚本的路径约定。视频笔记应保留 BV 号、时间戳和推测标记。

## 参与开发 / Contributing

1. 先读 [SPEC.md](SPEC.md)、[PROGRESS.md](PROGRESS.md) 和当前任务书；确认目标、已有结论及尚未核实的部分。
2. 通过 Issue 认领一个明确任务，再从 `main` 创建分支，提交 Pull Request。说明改动目的、证据来源和实际运行过的检查。
3. 协议、剧情及数值结论注明来源，例如 `video:BV号@时间戳`、`client:类.方法`；推测明确标注，不用测试夹具冒充原版数据。
4. 新增可编辑内容优先写入 `work/data/src/`；生成数据库、个人存档、账号凭据和第三方原始素材不要提交。

根目录的 AI 交接与审核 Markdown 用于保留协作上下文。出现冲突时，先核对原始证据及已确认决策，再同步相关文档，不要仅凭某个文件更新较晚就覆盖事实。

## 素材与许可 / Materials and licensing

本仓库公开项目源码和研究记录，不随仓库分发原始游戏、第三方工具或视频。第三方名称、素材与工具各有其来源及权利归属。

当前尚未为自编代码选定开源许可证。公开可见与授予开源许可是两回事；本 README 不代替许可证，也不替第三方内容授予使用或再分发权限。
