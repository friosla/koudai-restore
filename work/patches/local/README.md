# 240×320 原客户端本地传输补丁

从项目根目录执行 `python3 work/patches/build_local.py`。脚本校验原包 SHA-256 为 7dddaaca43354863e7d749d1fde7860fa97a8eb3c236eaa1eda5333c99061f2a。产物为 work/build/kdjl_local.jar。JDK 17 自带的 ASM 负责改写调用点。原始 MANIFEST 和 Heart.class 按字节保留。

| 修改位置 | 原行为与证据（decompiled/vineflower） | 本地副本行为 |
|---|---|---|
| t/list.dat | 解码后第 126 行列出四个 TCP 端点、一个 HTTP 端点；128、152、154 行分别为相片、105 套接字和选服 URL | 替换五个主机及三个 URL 的 authority 为 127.0.0.1:15926，再按新总长作为首字节异或种子编码 |
| OOO0O0 | .O00OO 的 socket 分支 434、436；.O0O0O 的 HTTP 直连与 CMWAP 分支 215–249 | 两类地址均走本地 transport，保留 CONNECT 目标名、原始载荷、HTTP 路径和查询串 |
| O00OOOO、O00OO0O | 下载及拍照上传代理与直接请求见 O00OOOO:108–127、O00OO0O:163–175 | 代理常量 10.0.0.172:80 改成本地地址，抑制 X-Online-Host 代理头；动态 URL 仍由 transport 统一重定向 |
| O00O00 | 第 95 行 list.92le.com/listkd/idxkd.jsp | 改为 http://127.0.0.1:15926/listkd/idxkd.jsp |
| Heart2、OO0OO、OO0O | Heart2:18–25、OO0OO:33、OO0O:533 调用 platformRequest；OO0O:900–901 打开 sms:// | 外跳调用丢弃两个栈参数并返回 false；短信请求进入 transport 后抛出 IOException，原客户端处理失败 |
| LocalTransport | 新增宿主无关的 Java ME 传输适配类，仅依赖 CLDC/MIDP 接口 | socket:// 只访问本地端口；http:// 只保留路径与查询串；其余 scheme 抛出 IOException |

解包两份 JAR 后逐文件比较，变化范围为表内七个原始 class、t/list.dat，以及新增的 LocalTransport.class。原始 46 个 class 中另有 O0O0O 的开场公告富文本包含官方网站（O0O0O:1064），t/help.dat 解码后末尾有旧官网说明，两者仅供显示。LocalTransport 不提供网络输入以外的游戏逻辑。复跑时使用附带的模拟器启动脚本，Java 网络守卫亦会在解析外部域名前拒绝该请求。
