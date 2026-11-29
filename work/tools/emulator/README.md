# 运行原版引擎

执行项目根目录的 `work/run_original.sh` 打开原版 240×320 模拟器。工具读取 Heart 的真实屏幕，用 JDK 17 运行。WMA 桩的方法来自 OO0O.class 常量池 #260–263，桩只负责类型链接，没有短信实现。

```sh
cd work
RMS_HOME="$PWD/build/recheck-home" tools/emulator/run.sh capture "$PWD/../随手口袋.jar" "$PWD/captures/screens/recheck" 53 -6 -6 wait=3000
```

此命令按 5 关闭公告，左软键选择免注册，再次左软键确认连接方式。每一步把模拟器的 240×320 帧缓冲以 PNG 保存，并把实际 MIDlet 和显示类写到终端。已有实测在 captures/screens/original-network。使用独立 RMS_HOME 可复现冷启动。

数字参数为 MIDP 键码。text=名称 填充当前原生文本框，field0=值、field1=值 可填写表单的第一个、第二个文本字段，command=确定 触发当前界面已有的确定命令。文本与命令都操作客户端显示的输入控件。等号中的文本不会出现在截图文件名。JDK 17 安全管理器只允许字面地址 127.0.0.1，系统代理关闭。遇到外部地址时会在 DNS 查询或建立连接前拦截并写日志。
