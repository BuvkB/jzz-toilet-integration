# 京东京造智能马桶 · Home Assistant 原生自定义集成（`jzz_toilet`）

> 仓库性质：**私有**。版本：`1.0.0`（与当前 HA 线上运行的 Python 后端集成代码一致；`static/` 前端卡片已拆分到独立仓库）。

这是京东京造「黑鲸 Ultra」智能马桶的 **Home Assistant 原生自定义集成**（`custom_components/jzz_toilet`），通过局域网 HTTP 轮询/下发连接自研蓝牙网关 APK。

## 架构三件套（严格区分，独立仓库）

| 层级 | 仓库 | 职责 |
|---|---|---|
| 蓝牙网关 APK | [`BuvkB/toilet-gateway`](https://github.com/BuvkB/toilet-gateway) | 常驻 Android 机顶盒，负责 BLE 握手、加解密与 `:8765` HTTP 接口 |
| **HA 自定义集成（本仓库）** | [`BuvkB/jzz-toilet-integration`](https://github.com/BuvkB/jzz-toilet-integration) | **47 个原生 HA 实体**（开关/按钮/下拉/传感器/二元传感器）+ `jzz_toilet.set_dp` 服务 + 配置界面 |
| 3D 视觉控制界面（前端卡片） | [`BuvkB/toilet-3d-panel`](https://github.com/BuvkB/toilet-3d-panel) | HA **左侧边导航栏「智能马桶」**独立仪表盘面板（`custom:toilet-card`，3D 渲染图与交互界面） |

**注意**：3D 控制界面不在本集成仓库里。本仓库只包含纯 Python 后端集成（设备、实体、配置流、服务），不包含前端卡片或 3D 渲染图。

## 安装步骤

### 前置条件
1. 网关 APK 已安装并在局域网常在线（例如机顶盒 `192.168.1.100:8765`），浏览器访问 `http://192.168.1.100:8765/status` 能返回 `"paired": true` 的状态 JSON。
2. 机顶盒网关常驻连接马桶 BLE 时，请关闭京东小家 App 或手机端同名网关 App，避免抢占 BLE 连接。

### 手动安装到 Home Assistant
1. 将本仓库的 `custom_components/jzz_toilet` 整个目录复制到 HA 配置目录下：
   ```
   /config/custom_components/jzz_toilet
   ```
   （HAOS 宿主机路径通常是 `/mnt/data/supervisor/homeassistant/custom_components/jzz_toilet` 或直接容器内 `/homeassistant/custom_components/jzz_toilet`。）
2. **重启 Home Assistant**（新增自定义集成域名需要重启 Core 才能加载，单纯 reload 不会重新导入新 Python 包）。
3. 打开 **设置 → 设备与服务 → 添加集成**，搜索 **「京东京造智能马桶」**（域名 `jzz_toilet`）。
4. 输入网关 IP（如 `192.168.1.100`）、端口（默认 `8765`）与刷新间隔（默认 `5` 秒，范围 `2~60`）。

也可以作为 HACS 自定义仓库添加（类别选择 **Integration**）。

## 实体清单（共 47 个，统一挂载在单一设备「京东京造 黑鲸 Ultra」下）

- **开关（15 个）**：开合上盖、开合座圈、泡沫盾、光感夜灯、提示音、陶瓷内杀菌、陶瓷内自洁、节电、自动除臭、自动发泡、烘干前冲水、自动润圈、四季温感、旋钮灯光、智慧冲
- **按钮（14 个）**：大冲、小冲、停止、臀洗、妇洗、童洗、脉冲洗、移动清洗、冷热按摩、暖风烘干、清洗后烘干、移动烘干、喷嘴清洗、自清洁
- **下拉选择（11 个）**：座圈温度、清洗水温、清洗强度、清洗位置、烘干风温、烘干强度、烘干位置、氛围灯颜色、离座关盖冲水、微波感应距离、自动除臭强度
- **传感器（4 个）+ 二元传感器（3 个）**：座圈当前温度（℃）、运行状态（清洗/烘干/冲水/空闲自动汇总）、滤芯剩余寿命、网关状态、落座感应、泡沫盾状态、网关在线
- 核心实体 ID 采用统一前缀：`switch.ma_tong_*`、`button.ma_tong_*`、`select.ma_tong_*`、`sensor.ma_tong_*`、`binary_sensor.ma_tong_*`

## 服务与选项

### `jzz_toilet.set_dp`
直接向网关透传任意 DP 指令（绕过预设实体封装，适合自动化/脚本调用原始功能码）：
```yaml
action: jzz_toilet.set_dp
data:
  name: 光感夜灯      # 或 DP code，如 light
  value: 1           # 开关传 1/0 或 true/false；档位传档位值或索引
```
下发成功后协调器会在约 0.8~1 秒后主动刷新状态。

### 集成选项（Options Flow）
在 **设置 → 设备与服务 → 京东京造智能马桶 → 配置** 中可修改状态刷新间隔（默认 5 秒）。

## 工作原理

- `api.py`：通过 `aiohttp` 请求网关 `http://<host>:<port>/status` 与 `/dp?name=...&v=...`。
- `coordinator.py`：`DataUpdateCoordinator` 定时轮询 `/status` 并缓存全部 DP 状态。
- `const.py`：47 个实体与网关 DP 字段、档位 range 的映射定义。
- 集成启动时若检测到自身目录内存在 `static/` 子目录，才会同步并注入前端卡片资源；本仓库已按职责分离**移除 `static/`**，前端界面由独立的 `toilet-3d-panel` 仓库负责。

## 旧版迁移说明

早期通过 `packages/toilet_bridge.yaml` + `input_text` + 定时自动化轮询建立的 template 实体方案已废弃，请改用本集成以避免实体重名和状态延迟。如果你曾使用过旧版 YAML 模板方案，迁移前请先备份并移除 `packages/toilet_bridge.yaml` 及对应的 `input_text` 与旧自动化，重启 HA 后再添加本集成。

## License

MIT License
