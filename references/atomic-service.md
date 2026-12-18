# 元服务接入沉浸光感（HarmonyOS SDK 26.0.1）

## 先确认包类型和版本

在目标产品的 `AppScope/app.json5` 查 `app.bundleType`。`atomicService` 表示元服务，缺省为 `app`。不要为了使用材质修改包类型。共享代码要按实际参与编译的源文件分别核对应用和元服务。

| 检查项 | 接入决定 |
|---|---|
| SDK 和构建产品 | 在工程级 `build-profile.json5` 核对实际产品。HarmonyOS 工程未写 `compileSdkVersion` 时查内置 SDK，`targetSdkVersion` 缺省跟随编译版本。API 26 起使用完整版本字符串，如 `"26.0.1"`。 |
| 元服务 API 集 | 逐项检查官方“元服务API”、SDK `@atomicservice`、起始版本和系统能力，覆盖导入、类型、属性、重载和依赖库。Stage 页面的支持范围与 ArkTS 卡片的 `@form` 分开核对。 |
| ArkUI 材质 | `@kit.ArkUI` 的 `uiMaterial`、`NavigationTitleOptions.systemMaterial` 和 `FloatingTabBarStyle.systemMaterial` 从 26.0.0 支持元服务。使用 Stage 模型和 `SystemCapability.ArkUI.ArkUI.Full`，目标版本至少为 26.0.0。 |
| 旧设备 | 保留项目的 `compatibleSdkVersion`。最低版本低于接口版本时，用 `deviceInfo.apiAvailable('26.0.0')` 或对应的新版本字面量保护调用和构造。版本通过后再判断设备支持、应用状态和组件位置。 |
| HDS | SDK 26.0.1.130 的 `hdsMaterial` 和 HDS `systemMaterialEffect` 声明未标注 `@atomicservice`。元服务使用 ArkUI 路径。将应用专属 HDS 依赖隔离在元服务构建图之外，仅加运行时 if 无法解决 API 集限制。 |

## 保留现有导航结构

- **已有 `AtomicServiceNavigation` / `AtomicServiceTabs`** 时保留封装和胶囊避让。26.0.1 的这两个组件没有直接暴露标准标题栏的 `systemMaterial` 或 `Tabs.barFloatingStyle` 参数。先在支持的弹窗、菜单或控件上接入，避免为材质额外嵌套导航容器。
- **已有 ArkUI `Navigation` / `NavDestination`** 时，标准标题栏的材质作用于系统返回键、非自定义菜单按钮等背板，不会改变右上角的元服务菜单胶囊。自定义按钮要在标题栏 builder 内按组件配置。普通内容区的 `Row`、`Button` 仍受生效范围限制。
- **标准 `Tabs`** 仅在横向、底部、重叠时为悬浮背板设置 `FloatingTabBarStyle.systemMaterial`。需要自适应侧栏时按[材质手册](hds-material.md)中的 26.0.1 分支处理。自绘底部 `Row` 没有标准 TabBar 的材质作用域。

### 标准标题栏示例

保留现有 `entry` 类型模块的 `module.metadata`。全局开关 `ohos.arkui.UIMaterial.state` 可省略，默认模式允许按组件显式接入。需要批量开启时才选择 `enable`。`disable` 会阻止组件级开启，不能靠给分包重复配置来覆盖。详见[开关与生效范围](hds-material.md)。

以下函数适用于具备 26.0.1 编译声明、目标版本至少为 26.0.0 的元服务。在组件初始化时用 `private readonly titleOptions: NavigationTitleOptions = createTitleOptions()` 缓存结果，再用 `.title('详情', this.titleOptions)`。已有标题配置时保留原字段，仅合并材质字段。

```ts
import { uiMaterial } from '@kit.ArkUI';
import { deviceInfo } from '@kit.BasicServicesKit';

function createTitleOptions(): NavigationTitleOptions {
  if (deviceInfo.apiAvailable('26.0.0')) {
    if (uiMaterial.isImmersiveMaterialSupported() &&
        uiMaterial.getMaterialInfo().state !== uiMaterial.MaterialState.DISABLE) {
      return {
        systemMaterial: new uiMaterial.ImmersiveMaterial({
          style: uiMaterial.ImmersiveStyle.ULTRA_THIN
        })
      };
    }
  }
  return {};
}
```

空配置沿用原生标题栏默认样式。若产品另有关闭开关，在支持此字段的版本上用 `uiMaterial.Material.empty` 显式关闭，并恢复可读的主题背景。动态开关改变时重算缓存。未显示返回键或菜单的首页可在详情页验证效果。

## 自定义顶栏如何避让菜单胶囊

先检查标准导航是否已经避让。自定义布局在内容加载完成后，使用当前窗口的 `UIContext` 获取 `AtomicServiceBar`。在每个窗口的布局控制器中调用以下函数一次。`update` 只更新当前窗口保存的矩形，页面在退出时取消对该状态的订阅。若对象不可用，保留原生避让或保守布局。

```ts
import { Frame, UIContext } from '@kit.ArkUI';
import { deviceInfo } from '@kit.BasicServicesKit';

function observeMenuBar(context: UIContext, update: (rect: Frame) => void): void {
  if (deviceInfo.apiAvailable(15)) {
    const bar = context.getAtomicServiceBar();
    if (bar) {
      update(bar.getBarRect());
      if (deviceInfo.apiAvailable('26.0.0')) {
        bar.onBarRectChange(update);
      }
    }
  }
}
```

- API 15 起 `getBarRect()` 返回相对窗口的 `Frame`，单位为 vp，已考虑左右 margin。API 26.0.0 起可监听大小和位置变化。SDK 26.0.1.130 没有对应的 `offBarRectChange`，避免反复注册或捕获短生命周期页面。支持 `getBarRect()` 但没有变化回调时，在窗口变化后重读矩形。低于 API 15 时使用支持自动避让的导航布局。
- 自绘顶栏与胶囊在垂直方向相交时，以窗口 vp 坐标计算右侧预留。整行铺满窗口时预留至少 `windowWidthVp - rect.x`，局部行使用 `Math.max(0, rowRightVp - rect.x)`，确保标题行位于胶囊左侧。检查矩形有效且与该行确实相交，避免在父层已经避让时重复扣减。
- 从窗口顶边绘制的顶栏背景应覆盖到 `rect.y + rect.height`，标题中心对齐 `rect.y + rect.height / 2`。长标题省略，胶囊左侧和下方热区留空，把搜索、更多等交互移到安全位置。不要用 `setVisible(false)` 或 `setBackgroundColor(...)` 隐藏、改色系统胶囊。
- 状态栏、挖孔和导航指示条另按[窗口避让区](immersive-window.md)计算。`window.Rect` 的 px 转 vp 后再与胶囊坐标合并，同边覆盖取最大值。测试冷启动、窗口缩放、旋转、长标题、从卡片进入详情、返回和再次进入时的菜单与关闭操作。

## 审计结果如何使用

`scripts/audit_hds_effects.py` 通过 `app.json5` 识别包类型，输出材质与胶囊相关调用位置。`ATOM001` 提醒复查元服务构建中可能引入的 HDS 材质，`ATOM002` 提醒检查无对应声明的胶囊注销方法。脚本不解析产品依赖图和组件树。混合仓库先确认代码确实编入该元服务，已自动避让的原生导航通常无需额外监听胶囊变化。

官方依据与本地声明路径见[来源索引](sources.md)。
