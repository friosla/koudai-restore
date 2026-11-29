# MicroEmulator 数字键映射说明（G1）

## 1. 根因分析

原版客户端在地图界面（`work/decompiled/cfr/OO00OO.java:348-371`，`work/decompiled/vineflower/OO00OO.java:381`）以及菜单/输入处理中，先按原始 MIDP 键码识别热键（`0/1/3/7/9`、`5`、`-6`、`-7`），再通过 `Canvas.getGameAction(keyCode)` 判断方向移动（`UP=1 / DOWN=6 / LEFT=2 / RIGHT=5`）。

MicroEmulator 原生 `--resizableDevice` 加载的是 `org/microemu/device/resizable/device.xml` 与 `org.microemu.device.j2se.J2SEInputMethod`。`J2SEInputMethod.getGameAction(int)` 通过 `ButtonDetaultDeviceKeyCodes.getGameAction(ButtonName)` 查表，而该表仅为 `UP/DOWN/LEFT/RIGHT/SELECT` 与 `KEY_NUM1/3/7/9`（`GAME_A/B/C/D`）注册了 game action，`KEY_NUM2/4/5/6/8` 全部返回 `0`。因此进入地图后只有方向键有效，按 `2/4/6/8` 角色无响应。

## 2. 改动位置

所有改动均限定在 `work/tools/emulator/`，**未改动**原版 `随手口袋.jar`、本地补丁 JAR 或 `work/工具/microemulator.jar`：

1. **`work/tools/emulator/kdjl/device.xml`**（新增）
   - 复制 MicroEmulator 内置 `org/microemu/device/resizable/device.xml` 的全部显示、字体、软键与按键定义（保留 `resizable="true"`，仅把 `normal.png` 改为绝对类路径 `/org/microemu/device/resizable/normal.png`）。
   - 添加 `<class-name>OriginalRunner$KdjlDevice</class-name>`，让 MicroEmulator 的 `DeviceImpl.create()` 实例化自定义设备类。
2. **`work/tools/emulator/OriginalRunner.java`**（修改）
   - 新增 `OriginalRunner.KdjlInputMethod extends J2SEInputMethod`，仅覆写 `getGameAction(int keyCode)`：
     - `Canvas.KEY_NUM2` (`50`) → `Canvas.UP` (`1`)
     - `Canvas.KEY_NUM8` (`56`) → `Canvas.DOWN` (`6`)
     - `Canvas.KEY_NUM4` (`52`) → `Canvas.LEFT` (`2`)
     - `Canvas.KEY_NUM6` (`54`) → `Canvas.RIGHT` (`5`)
     - `Canvas.KEY_NUM5` (`53`) → `Canvas.FIRE` (`8`)
     - 其余所有键码全部委托 `super.getGameAction(keyCode)`。
   - 新增 `OriginalRunner.KdjlDevice extends J2SEDevice`，覆写 `getInputMethod()` 返回单例 `KdjlInputMethod`。
   - 启动参数改为 `--rms file --resizableDevice 240 320 --device kdjl/device.xml <JAR>`。在 `Common.initParams()` 中，`--resizableDevice 240 320` 设定画布尺寸为 `240×320`，随后 `--device kdjl/device.xml` 替换设备描述符并保留 `240×320` 尺寸。
   - `gui` 模式（`Main.main(emulatorArgs)`）与 `capture` 模式（`Headless.main(emulatorArgs)`）共用同一套 `emulatorArgs`，因此两者完全一致生效。
3. **`work/tools/emulator/run.sh`**（修改）
   - 保持 `gui JAR | capture JAR SCREEN_DIR [...]` 命令行接口完全不变。
   - 仅在 `-cp` 末尾追加 `:tools/emulator`，使类加载器能定位 `kdjl/device.xml`。

## 3. 为什么不影响原包与既有热键

- **不改原包字节码**：`随手口袋.jar` 与 `work/build/kdjl_local.jar` 均未作任何修改；映射完全在宿主模拟器 `InputMethod` 层完成，符合 MIDP-2.0 规范中真机（如 Nokia S60）的 `Canvas.getGameAction()` 语义。
- **所有原始键码（keyCode）保持不变**：按下 `2/4/5/6/8` 送达客户端的 `keyPressed(int)` 仍是 `50/52/53/54/56`，并非改写成方向键 `-1/-2/-3/-4/-5`：
  - 地图界面 `OO00OO.java:355` 优先判断 `n - 48 == 5`，因此地图按 `5` 仍按原逻辑发送 `~5`；在菜单/确认界面调用 `getGameAction(53)` 时则可正常返回 `Canvas.FIRE`。
  - `1/3/7/9/0/*/#` 与左右软键 `-6/-7` 的原始键码和 `getGameAction()` 均未改变，客户端热键（如 `1` 人物菜单、`9` 任务菜单、`0/3/7` 组合热键）完全保留原样。
  - 原有方向键 `-1/-2/-3/-4`、确认键 `-5` 及反向查询 `getKeyCode(UP/DOWN/LEFT/RIGHT/FIRE)` 均走 `super`，保持原行为不变。
  - 文本输入框（`Form` / `TextBox`）依据按钮的 `ButtonName` 判断光标移动与字符输入；`kdjl/device.xml` 中 `2/4/5/6/8` 仍保持 `KEY_NUM2/4/5/6/8` 的功能名，不会干扰打字输入。

## 4. 验收结果

运行 `work/tests/emulator/test_keymap.sh`（使用全新空临时 `RMS_HOME`，通过 `work/run.sh` 走完冷启动→免注册→选服→建角→进图流程）：

- 依次按 `2` (`50`)、`8` (`56`)、`4` (`52`)、`6` (`54`)：
  - `work/captures/0176_socket.json` → `#7\n#1\n`（上）
  - `work/captures/0177_socket.json` → `#10\n#2\n`（下）
  - `work/captures/0178_socket.json` → `#13\n#3\n`（左）
  - `work/captures/0179_socket.json` → `#16\n#4\n`（右）
  - 对应截图 `work/tests/emulator/screens/012-50.png` ~ `015-54.png` 中角色朝向依次为上、下、左、右。
- 随后按物理方向键 `UP` (`-1`)、`DOWN` (`-2`)、`LEFT` (`-3`)、`RIGHT` (`-4`)（第二轮 R1-5 增补回归断言）：
  - 依次产生第二组 `#1`、`#2`、`#3`、`#4`（总移动指令序列精确断言为 `['#1', '#2', '#3', '#4', '#1', '#2', '#3', '#4']`），对应截图 `016--1.png` ~ `019--4.png`。
- 随后按 `1` (`49`)、`-7`、`9` (`57`)：
  - `020-49.png` 成功弹出原版 `人物【占位】` 菜单，`022-57.png` 成功弹出原版 `任务【占位】` 菜单。
- 24 项 `KdjlInputMethod` 单元测试（覆盖 `2/4/5/6/8`、方向键、`1/3/7/9/0/*/#`、软键与 `getKeyCode` 反向查询）全部通过。
