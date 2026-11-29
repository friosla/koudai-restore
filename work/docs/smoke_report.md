# 阶段 2.5 原版客户端冒烟报告

2026-11-28。原版 Heart 在 MicroEmulator 的 240×320 帧缓冲中运行。完整回归通过 10 项 pytest 和 11 组模拟器检查，留有 242 张原始截图与 203 份原始上行样本（含握手、轮询）。右软键缓存缺失与刷新另用空 RMS 加测。完整回归与补测都没有 crash 上报、未捕获异常或未处理命令。[全量运行记录](../captures/smoke/regression.log) · [右软键补测记录](../captures/smoke/cache-regression.log)

每个样本链接打开客户端请求原始字节。同目录同编号的 JSON 给出解码，带 resp.synthetic.bin 的文件保存本地服务端响应。表中行号均在 work/decompiled/vineflower 下。

| 检查 | 结果 | 原版截图 | 实际请求 | 客户端依据 |
|---|---|---|---|---|
| F1 井号键打开频道、关闭后右移 | 通过 | [画面](../captures/smoke/F1/run-94fpvt7q/first/screens/012-35.png) | [#4](../captures/smoke/F1/run-94fpvt7q/first/0012_socket.req.bin) | OO0O:631–633、932–969；O00O00O:243–279 |
| F2 数字键和方向键各完成一轮四向移动 | 通过 | [画面](../captures/smoke/F2/run-msxwted0/screens/019--4.png) | [#4](../captures/smoke/F2/run-msxwted0/0249_socket.req.bin) | OO00OO:386–404；OO0O0O:313–449 |
| F3 男角色外观 53，右移存档 | 通过 | [画面](../captures/smoke/F3/run-7q86z31j/first/screens/012-wait-1300.png) | [&lt;create&gt;53:晨星](../captures/smoke/F3/run-7q86z31j/first/0009_socket.req.bin) | O000O0O:130–149、353–366；OO0O:514–523 |
| F3 重启同一 RMS 和数据库，选回原角色后从 (8,10) 走到 (9,10) | 通过 | [画面](../captures/smoke/F3/run-7q86z31j/second/screens/009--4.png) | [sel  1](../captures/smoke/F3/run-7q86z31j/second/0005_socket.req.bin) | O000O0O:150–172、484–507；OO00OO:1449–1485 |
| F1 女角色外观 54，命名后进入试炼场 | 通过 | [画面](../captures/smoke/F1/run-94fpvt7q/first/screens/011-wait-1300.png) | [&lt;create&gt;54:晨星](../captures/smoke/F1/run-94fpvt7q/first/0008_socket.req.bin) | O000O0O:130–149、353–366、475–483 |
| F4 右软键缓存缺失，刷新，再用 5 键查看 | 通过 | [画面](../captures/smoke/F4/run-_923ydic/first/screens/012--7.png) | [cache r](../captures/smoke/F4/run-_923ydic/first/0011_socket.req.bin) · [re_cache](../captures/smoke/F4/run-_923ydic/first/0012_socket.req.bin) · [5](../captures/smoke/F4/run-_923ydic/first/0013_socket.req.bin) | O0O0O:921–950；OO0O:307–312、466–479 |
| S1 大地图滚动、三图集装饰、遮挡、碰撞与往返传送 | 通过 | [大地图](../captures/smoke/S1/run-owxajun_/first/screens/011-wait-1300.png) · [画面](../captures/smoke/S1/run-owxajun_/first/screens/018-wait-1200.png) | [t l 2001](../captures/smoke/S1/run-owxajun_/first/0016_socket.req.bin) · [t l 2002](../captures/smoke/S1/run-owxajun_/first/0020_socket.req.bin) | OO00OO:211–300、335–349、1563–1675、1837–1878、2088–2125 |
| S2 撞击向导，接取、交付巡查，角色经验变为 12/100 | 通过 | [接前 !](../captures/smoke/S2/run-10bikz4z/first/screens/012-42.png) · [接后 ?](../captures/smoke/S2/run-10bikz4z/first/screens/016--7.png) · [画面](../captures/smoke/S2/run-10bikz4z/first/screens/019--7.png) | [o 1 1001](../captures/smoke/S2/run-10bikz4z/first/0013_socket.req.bin) · [quest finish](../captures/smoke/S2/run-10bikz4z/first/0017_socket.req.bin) | OO00OO:884–895、969–979、2060–2085；O00OO0:13–35 |
| S3 对白、震屏、运镜、走位，收到 storyend 后修改格子 | 通过 | [画面](../captures/smoke/S3/run-q2_xnnug/first/screens/014--6.png) · [演出后](../captures/smoke/S3/run-q2_xnnug/first/screens/019-wait-3000.png) | [storyend patrol](../captures/smoke/S3/run-q2_xnnug/first/0017_socket.req.bin) | OO00OO:779–789、1141–1165、1240–1446 |
| S4 主角普攻、宠物普攻、技能、9 键自动、跳字与战后移动 | 通过 | [画面](../captures/smoke/S4/run-1vqs1ifn/first/screens/017--6.png) · [战后](../captures/smoke/S4/run-1vqs1ifn/first/screens/030--4.png) | [skill 3](../captures/smoke/S4/run-1vqs1ifn/first/0024_socket.req.bin) · [f9](../captures/smoke/S4/run-1vqs1ifn/first/0027_socket.req.bin) · [战后 #4](../captures/smoke/S4/run-1vqs1ifn/first/0032_socket.req.bin) | O0OOOOO:89–187、579–599、628–655、673–739、1170–1191 |
| S5 六个菜单入口、输入提交、倒计时 | 通过 | [画面](../captures/smoke/S5/run-6bl39kgg/first/screens/025--6.png) | [submit 星光](../captures/smoke/S5/run-6bl39kgg/first/0020_socket.req.bin) | OO00OO:386–404；OO0O:195–208、330–375；O0O0O0O:524–560 |
| HTTP-A 封面选择普通 A，GET 取服、POST 建角并移动 | 通过 | [画面](../captures/smoke/HTTP-A/run-dcalz8du/first/screens/019--4.png) | [GET](../captures/smoke/HTTP-A/run-dcalz8du/first/0001_http_listkd_idxkd_jsp.req.bin) · [#4](../captures/smoke/HTTP-A/run-dcalz8du/first/0009_http_p212_b1d62167c5_jsp.req.bin) | O00O00:31–58、93–104；OOO0O0:208–295、373–402 |
| HTTP-B 封面选择普通 B，GET 取服、POST 建角并移动 | 通过 | [画面](../captures/smoke/HTTP-B/run-vcrd5bdh/first/screens/019--4.png) | [GET](../captures/smoke/HTTP-B/run-vcrd5bdh/first/0001_http_listkd_idxkd_jsp.req.bin) · [#4](../captures/smoke/HTTP-B/run-vcrd5bdh/first/0010_http_p212_9edc025aaf_jsp.req.bin) | OO0O:568–586；OOO0O0:208–295、373–402 |

TCP 从探测服切换到游戏服时，原客户端有时会在日志中打印已捕获的 Socket closed。捕获位置为 OOO0O0.run 接收线程（OOO0O0.java:193–201）。本轮此日志之后仍有建角、选角与移动的真实请求，异常分类按任务书区分 crash 上报和未捕获异常。

## 复跑与解释

在项目根目录执行 `work/tests/smoke/run_all.sh`。每组会创建独立 RMS 与数据库。F3 在两个全新 JVM 及服务端进程间复用该组存档。日常启动入口为 `work/run.sh`，存档使用 `work/data/save.db`。

原包 SHA-256 为 `7dddaaca43354863e7d749d1fde7860fa97a8eb3c236eaa1eda5333c99061f2a`。逐成员比对通过，336 个原文件字节一致，差异精确匹配已登记的 7 个 class 与 t/list.dat，另有一个 LocalTransport.class。[比对断言](../tests/test_game.py)

占位试炼场为 21×25 格（336×400 像素），占位驿站为 10×11 格（160×176 像素）。前者铺满并滚动，后者露出原版星空和金边。任务窗口自身的绘制函数为空，接交状态由原生对话、名称标记和经验条呈现。所有场景、台词、菜单业务与伤害数值均为本地占位。[字段与行号](protocol_spec.md)
