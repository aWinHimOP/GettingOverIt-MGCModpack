# 03 · Assembly-CSharp.dll API 参考

> 游戏本体程序集（**冻结层**，随 APK 走，不能热更）。mod 引用它来读游戏状态、操作玩家/相机、读存档、拿 UI 引用。
> 本文只覆盖**游戏自己的类**（`GOI.GameAPI.*`、`Narrator`、`PlayerControl`、`Saviour` 等）。
> 第三方的 `I2.Loc.*`（本地化）、`FogVolume*`、`FxPro*`、`DigitalOpus.MB.*`（纹理烘焙）、`Noodle.*`、`TapticPlugin.*` 不在覆盖范围——它们与 mod 开发基本无关。

## 关键警告

- **`Assembly-CSharp.dll` 不能打包进 modpack**（游戏自带，版本必须一致）。
- 字段大多是 Unity 序列化字段（`public`），运行时可通过引用直接读写，但**改游戏对象状态可能导致存档/成绩异常**，谨慎。
-  freezing layer：游戏本体改动要重打 APK，走热更推不上去。

## 目录

- [1. References 全局引用](#1-goigameapireferences-全局引用入口最常用) — 拿 Player/Canvas/Narrator/PlayerControl/Saviour 等
- [2. MGCBridge 插桩桥](#2-goigameapimgcbridge-插桩桥) — 框架与游戏的底层通道
- [3. Narrator 计时/对话/样条](#3-narrator-计时-对话-山体样条) — 计时数据源 `timePlayedThisGame`
- [4. PlayerControl 输入/灵敏度](#4-playercontrol-玩家输入-灵敏度) — 灵敏度/输入/锤子
- [5. Saviour / SaveState 存档](#5-saviour-savestate-存档) — 读写存档快照
- [6. 相机/姿态/场景](#6-相机-姿态-场景) — `CameraControl` / `PoseControl` / `ScreenFader` / `GravityControl`
- [7. 碰撞/物理](#7-碰撞-物理) — `HammerCollisions` / `IndexedCollision` / 地面碰撞
- [8. 其他游戏类](#8-其他游戏类按需查) — 设置/对话/进度/卡住/场景物件/触发器/背景/录屏
- [9. 附录：完整类型签名索引](#9-附录完整类型签名索引) — 261 个类型逐类签名

> 附录里还有大量第三方类型（`FogVolume*`、`I2.*`、`DigitalOpus.MB.*`、`Noodle.*`、`TapticPlugin.*` 等）——与 mod 开发基本无关，只在附录备查。

---

## 1. GOI.GameAPI.References —— 全局引用入口（最常用）

```csharp
using GOI.GameAPI;

GameObject player   = References.Player;
GameObject canvas   = References.Canvas;
Narrator narrator   = References.Narrator;      // 计时/对话/样条
PlayerControl pc    = References.PlayerControl; // 灵敏度/输入
Saviour saviour     = References.Saviour;       // 存档
CameraControl cam   = References.CameraControl; // 相机
PoseControl pose    = References.PoseControl;   // 姿态/双手
SettingsManager set = References.SettingsManager;
ScreenFader fader   = References.ScreenFader;
```

静态字段（全部 `public static`）：`Player` / `Canvas` / `SettingsManager` / `PlayerControl` / `Narrator` / `ScreenFader` / `Saviour` / `CameraControl` / `PoseControl`。

方法：`Initialize()` / `Invalidate()`（框架内部用，mod 别调）。

**坑**：这些引用在场景切换/加载期可能为 null，用前判空；跨场景缓存引用要在 `OnSceneLoaded` 里重新取。

---

## 2. GOI.GameAPI.MGCBridge —— 插桩桥

MGC 在游戏里预埋的双向桥（字段/方法按名字注册、hook 站点接收器）。普通 mod 很少直接用——它是框架与游戏之间的底层通道。

```csharp
// 注册一个可被桥访问的字段/方法
MGCBridge.Field("my.value", () => myValue, v => myValue = (int)v);
MGCBridge.Method("my.call", args => { return null; });

// 读取/设置/调用
object v = MGCBridge.Get("my.value");
MGCBridge.Set("my.value", 42);
MGCBridge.Call("my.call", new object[0]);
```

API：

| 方法 | 用途 |
|---|---|
| `Field(name, getter, setter)` / `Method(name, call)` | 注册 |
| `Has(name)` / `Get(name)` / `Get<T>(name)` / `Set(name, value)` | 访问 |
| `Call(name, args)` / `Call<T>(name, args)` | 调用 |
| `GetString/GetBool/GetFloat(name)` | 类型化读取 |
| `SetHookSink` / `Hook` / `SetHookValueSink` / `HookValue` | hook 站点桥接（框架内部） |

** Hook 订阅请用 `MGC.Hooks.HookBus`（见 [02](02-MGCModpack-API.md#hook-系统)），不要直接操作 MGCBridge 的 sink。**

---

## 3. Narrator —— 计时 / 对话 / 山体样条

游戏叙述者，也是**分段计时的数据源**。

关键字段：

| 字段 | 用途 |
|---|---|
| `timePlayedThisGame` | 本局已玩时间（秒）——计时 mod 的核心数据源 |
| `speedrun` | 是否 speedrun 模式 |
| `levelSpline` | 山体样条（算进度） |
| `Subtitles` | 字幕 TextMeshProUGUI |
| `DJ` / `VO` / `Piano` | 音频源 |
| `static ActiveInstance` | 当前活动实例 |

关键方法：`Pause()` / `UnPause()`、`SetLanguage(int)`、`ToggleSubtitles(bool)`、`SayDialog(DialogBit)`、`UpdateDistance(float)`、`SlowProgress()` / `FastRetreat()`、`StuckOnAntenna()`。

**坑**：`timePlayedThisGame` 在暂停时不增长——计时要用它而非 `Time.time`。

---

## 4. PlayerControl —— 玩家输入 / 灵敏度

关键字段：`hj`（HingeJoint2D）、`sj`（SliderJoint2D）、`tip`（锤头 Transform）、`potMesh`、`fakeCursor`、`mouseSensitivity`、`mobileCurve`/`mobileCurve60`/`mouseCurve`/`stickCurve`（灵敏度曲线）、`AttachedRigidBodies`。

关键方法：

```csharp
pc.SetSensitivity(1.5f);        // 改灵敏度
pc.PauseInput(0.5f);            // 暂停输入 0.5 秒
pc.HammerReturn();              // 锤子归位
pc.Pause() / UnPause();
pc.PlayOpeningAnimation();
pc.setHighCurve() / setStandardCurve() / setLowCurve() / setNoCurve();
```

静态：`AdjustScreenResolution(float resRatio)`（改分辨率，性能优化 mod 用）。

---

## 5. Saviour / SaveState —— 存档

### `Saviour`（存档管理器）

关键字段：`narrator` / `hammer` / `slider` / `hinge` / `cursor` / `playerTransform` / `pc` / `sf` / `gc`（GravityControl）/ `spine1` / `spine2`。

方法：

```csharp
Saviour s = References.Saviour;
SaveState st = s.Save();              // 拿当前存档快照
s.SaveGameNow(true);                  // 立即写盘
s.Load(st);                           // 读指定快照
s.LoadNewestSave();                   // 读最新存档
s.ResetPlayerButNotDialogue();        // 重置玩家（保留对话）
```

### `SaveState`（存档数据）

属性：`hingePos` / `hingeVel` / `sliderPos` / `sliderVel` / `camPos` / `playerPos` / `playerRot` / `rbLinearVelocities[]` / `rbAngularVelocities[]` / `rbPositions[]` / `rbAngles[]` / `saveNum` / `timePlayed` / `speedrun` / `version` / 对话完成标志等。

**坑**：
- saviour 的 SaveGame0/1 是**双重 URL 编码**且尾部会追加垃圾 —— 框架 `SaveGameGuard` 已自动修复，别自己解析原始文件。
- 改存档结构可能破坏兼容性，写存档前先备份。

---

## 6. 相机 / 姿态 / 场景

### `CameraControl`

字段：`player` / `spline` / `fader` / `static Velocity` / `static CenterView`。方法：`Teleport(Vector3)` / `Reteleport()` / `Tp(Vector3)` / `EnableBlur(bool)`。

### `PoseControl`

双手/锤子姿态：`leftHand` / `rightHand` / `leftElbow` / `rightElbow` / `handle` / `tip` / `anim` / `potAnim` 等。方法：`EnableHammer(bool)` / `StopAnimator()` / `StartAnimator()` / `PlayOpeningAnimation()`。

### `ScreenFader`

场景渐变：`StartScene()` / `EndScene(ScreenFaderExitType)` / `EndSceneRoutine(...)`。

### `GravityControl`

`gravityWells[]` / `winVerified` / `narrator`；方法 `Win(float WinTime)`——通关判定挂这里（`win.check` hook 站点相关）。

---

## 7. 碰撞 / 物理

| 类 | 用途 |
|---|---|
| `HammerCollisions` | 锤头碰撞：`collisionPoints`（Collider2D→IndexedCollision）、`staticFriction`/`slidingFriction` 材质、粒子/音效 |
| `IndexedCollision` | 带索引的碰撞点 |
| `GroundCol` / `CustomGroundCol` | 地面碰撞 |
| `SliderJoint2D` / `HingeJoint2D`（Unity） | 玩家关节 |

碰撞箱显示 mod 的画框逻辑基于这些类，见 [02 地图系统](02-MGCModpack-API.md#地图系统)。

---

## 8. 其他游戏类（按需查）

按用途细分，全部来自附录的真实签名。字段多为 Unity 序列化字段，运行时可读；**改它们可能影响存档/成绩**。

### 设置与对话

| 类 | 用途与关键成员 |
|---|---|
| `SettingsManager` | 游戏设置菜单（音量/灵敏度/语言的 Toggle/Slider 字段），`References.SettingsManager` 拿引用 |
| `DialogLine` | 对话行组件 |
| `Narrator.DialogBit` | 一条对话数据（样条位置 + 字幕 + 音频），`Narrator.SayDialog(DialogBit)` 播放 |
| `FillTextWithFPS` | 游戏内 FPS 文本填充（性能监控 mod 参考） |

### 进度与判定

| 类 | 用途与关键成员 |
|---|---|
| `ProgressMeter` | 进度条（山体进度） |
| `StuckDetector` | 卡住检测（长时间无进展判定） |
| `GravityControl` | 见 [§6](#6-相机-姿态-场景)；`Win(WinTime)` 是通关判定入口，`winVerified` 标志 |
| `ReplayKitManager` | 录屏（平台相关，一般不用） |

### 场景物件行为

| 类 | 用途与关键成员 |
|---|---|
| `Teleporter` | 传送点 |
| `CraneMove` | 吊车移动 |
| `BatControl` / `BatGen` | 蝙蝠行为/生成（`mainCam` / `batPrefab` / `batCam`） |
| `ExplorationCamera` | 探索模式相机 |
| `FakeCursor` | 假光标（触摸可视化参考） |
| `AnimCallbacks` | 开场动画回调，`EndIntroAnim()` |

### 触发器与碰撞相关

| 类 | 用途与关键成员 |
|---|---|
| `CustomTrigger` | 自定义触发器（进入区域触发） |
| `RestartOnContact` | 触碰重开 |
| `OpenGift` | 开礼盒 |
| `CustomGroundCol` | 自定义地面碰撞（见 [§7](#7-碰撞-物理)） |
| `CustomHitSound` / `CustomHitSoundProvider` | 自定义命中音效 |
| `CustomScriptSupport` / `CustomScriptSupportManager` | 自定义脚本支持（地图自定义逻辑） |

### 背景 / 视觉

| 类 | 用途与关键成员 |
|---|---|
| `Parallax` | 视差背景 |
| `FogControl` | 雾效控制（地图可配 `Fog` / `Farplane`） |
| `ConformBackground` / `ConformTerrain` | 背景/地形贴合 |
| `ColorSet` | 颜色集（`sun / sky / fog / exposure / saturation / contrast`） |
| `ColorAnimation` | 颜色动画（`_ColorSpeed`） |
| `EnableDepthInForwardCamera` | 相机深度（渲染相关） |

### 工具类

| 类 | 用途与关键成员 |
|---|---|
| `ComponentHelper` | `Instance` / `player` / `cursor` / `camera`；`EnsureInstance()` / `Teleport(location)` |
| `CheatDragControl` / `CheatDragRuntime` | 拖拽调试（`Power` / `isDragging`） |
| `DebugPanel` / `DebugSpawn` | 游戏调试面板 / 生成点 |
| `FindLarge` | 大型物体查找 |
| `BatGen` / `BatControl` | 见上 |

> 完整的 261 个类型（含上面未列的第三方类）逐类签名见[附录](#9-附录完整类型签名索引)。

---

## 9. 附录：完整类型签名索引

> 由 Mono.Cecil 从 `Assembly-CSharp.dll` 反射导出，共 261 个类型。游戏自己的类在前文已讲；下面索引含第三方类型，便于查某个类型到底有什么字段。


ASSEMBLY: Assembly-CSharp 0.0.0.0
SOURCE: F:/OpenCode/Project/GettingOverIt-MGCModpack/01_源码/程序集/Assembly-CSharp.dll
TYPES: 265
### AnimCallbacks [public class] base=MonoBehaviour

```text
  FIELD public GameObject loader
  FIELD public ParticleSystem rocks
  METHOD public void .ctor()
  METHOD public void EndIntroAnim()
```

### BatControl [public class] base=MonoBehaviour

```text
  FIELD public Camera mainCam
  METHOD public void .ctor()
```

### BatGen [public class] base=MonoBehaviour

```text
  FIELD public GameObject batPrefab
  FIELD public Camera batCam
  METHOD public void .ctor()
```

### CameraControl [public class] base=MonoBehaviour

```text
  FIELD public GameObject water
  FIELD public GameObject player
  FIELD public ScreenFader fader
  FIELD public float lastTFValue
  FIELD public CurvySpline spline
  FIELD public static Vector3 Velocity
  FIELD public static bool CenterView
  METHOD public void .ctor()
  METHOD public void EnableBlur(bool enable)
  METHOD public void Teleport(Vector3 newPosition)
  METHOD public void Reteleport()
  METHOD public void Tp(Vector3 newPosition)
```

### CheatDragControl [public class] base=MonoBehaviour

```text
  implements: IPointerClickHandler, IEventSystemHandler
  FIELD public CheatDragRuntime cheatDragRuntime
  METHOD public void .ctor()
  METHOD public virtual void OnPointerClick(PointerEventData eventData)
```

### CheatDragRuntime [public class] base=MonoBehaviour

```text
  FIELD public PlayerControl player
  FIELD public float Power
  FIELD public bool isDragging
  METHOD public void .ctor()
```

### ColorAnimation [public class] base=MonoBehaviour

```text
  FIELD public float _ColorSpeed
  METHOD public void .ctor()
```

### ColorSet [public class] base=MonoBehaviour

```text
  FIELD public Color sun
  FIELD public Gradient sky
  FIELD public Color fog
  FIELD public float exposure
  FIELD public float saturation
  FIELD public float contrast
  METHOD public void .ctor()
```

### ComponentHelper [public class] base=MonoBehaviour

```text
  PROP public ComponentHelper Instance {get/set}
  PROP public GameObject player {get/set}
  PROP public Transform cursor {get/set}
  PROP public Transform camera {get/set}
  METHOD public void .ctor()
  METHOD public static void EnsureInstance()
  METHOD public void Teleport(Vector3 location)
  METHOD public void Teleport(Vector3 location, bool moveCamera)
```

### ConformBackground [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### ConformTerrain [public class] base=MonoBehaviour

```text
  FIELD public PhysicsMaterial2D pmaterial
  METHOD public void .ctor()
```

### CraneMove [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### CustomGroundCol [public class] base=MonoBehaviour

```text
  FIELD public Color groundCol
  FIELD public string material
  FIELD public bool isSolid
  METHOD public void .ctor()
```

### CustomHitSound [public class] base=object

```text
  FIELD public string name
  FIELD public List<AudioClip> hits
  FIELD public List<AudioClip> hardHits
  FIELD public List<AudioClip> scrapes
  METHOD public AudioClip GetHit()
  METHOD public AudioClip GetHardHit()
  METHOD public AudioClip GetScrape()
  METHOD public void .ctor()
```

### CustomHitSoundProvider [public class] base=MonoBehaviour

```text
  FIELD public CustomHitSound[] hitSounds
  FIELD public Dictionary<string,CustomHitSound> hitDict
  METHOD public AudioClip GetHit(string mat)
  METHOD public AudioClip GetHardHit(string mat)
  METHOD public AudioClip GetScrape(string mat)
  METHOD public void .ctor()
```

### CustomScriptSupport [public class] base=MonoBehaviour

```text
  FIELD public int ScriptCount
  METHOD public void .ctor()
```

### CustomScriptSupportManager [public class] base=MonoBehaviour

```text
  FIELD public static string path
  FIELD public static string selectedlevel
  FIELD public int Basecount
  METHOD public void Update()
  METHOD public void FixedUpdate()
  METHOD public void ApplyCodes(int num)
  METHOD public void .ctor()
```

### CustomTrigger [public class] base=MonoBehaviour

```text
  FIELD public DetectMode Detect
  FIELD public Trigger TriggerType
  FIELD public bool Mode
  FIELD public Vector3 Destination
  FIELD public AudioClip Sound
  FIELD public Transform[] GravityAtractors
  FIELD public Animation animation
  FIELD public string anim
  FIELD public UnityEvent TriggerEvent
  FIELD public GameObject[] TargetProp
  FIELD public AudioSource source
  FIELD public bool creditsUp
  FIELD public GameObject starNest
  METHOD public void .ctor()
```

### DebugPanel [public class] base=MonoBehaviour

```text
  FIELD public PlayerControl player
  FIELD public Slider velocityToWorldSlider
  FIELD public Text velocityToWorldValue
  FIELD public Slider rawInputSlider
  FIELD public Text rawInputValue
  FIELD public Toggle expInputToggle
  FIELD public Toggle smoothInputToggle
  FIELD public Toggle smoothOutputToggle
  FIELD public Toggle multOutputVelocityAverage
  FIELD public Toggle multOutputTimeDelta
  FIELD public Text sensitivityValue
  METHOD public void .ctor()
```

### DebugSpawn [public class] base=MonoBehaviour

```text
  FIELD public GameObject player
  METHOD public void .ctor()
  METHOD public void GoLeft()
  METHOD public void GoRight()
```

### DialogLine [public class] base=MonoBehaviour

```text
  FIELD public float splinePosition
  FIELD public string subtitles
  FIELD public AudioClip clip
  FIELD public CurvySpline spline
  METHOD public void .ctor()
```

### DidDismissCreative [public sealed class] base=MulticastDelegate

```text
  METHOD public void .ctor(object object, IntPtr method)
  METHOD public virtual void Invoke(bool positiveActionTaken)
  METHOD public virtual IAsyncResult BeginInvoke(bool positiveActionTaken, AsyncCallback callback, object object)
  METHOD public virtual void EndInvoke(IAsyncResult result)
```

### DidDismissMoreGames [public sealed class] base=MulticastDelegate

```text
  METHOD public void .ctor(object object, IntPtr method)
  METHOD public virtual void Invoke()
  METHOD public virtual IAsyncResult BeginInvoke(AsyncCallback callback, object object)
  METHOD public virtual void EndInvoke(IAsyncResult result)
```

### EFogVolumeLightType [public enum] base=Enum

```text
  ENUM None = 0
  ENUM FogVolumePointLight = 1
  ENUM FogVolumeSpotLight = 2
  ENUM PointLight = 3
  ENUM SpotLight = 4
```

### EFogVolumePrimitiveType [public enum] base=Enum

```text
  ENUM Box = 0
  ENUM Sphere = 1
  ENUM None = 2
```

### EnableDepthInForwardCamera [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### ExplorationCamera [public class] base=MonoBehaviour

```text
  FIELD public float sensitivity
  FIELD public float smoothing
  FIELD public float Speed
  FIELD public float InitialSpeed
  FIELD public float FOV
  FIELD public float MaxAcceleration
  FIELD public float AccelerationSmoothing
  FIELD public float SpeedSmooth
  FIELD public bool HideCursor
  FIELD public bool ConstantMove
  FIELD public float tilt
  FIELD public float tiltSmoothing
  FIELD public float FOVTransitionSpeed
  FIELD public float inclination
  FIELD public bool ApplyGravity
  FIELD public float gravityAccelerationScale
  METHOD public void .ctor()
```

### FakeCursor [public class] base=MonoBehaviour

```text
  FIELD public Rigidbody2D tip
  FIELD public Rigidbody2D rb
  METHOD public void .ctor()
```

### FillTextWithFPS [public class] base=MonoBehaviour

```text
  FIELD public MobileManager mobileManager
  METHOD public void .ctor()
```

### FindLarge [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### FogControl [public class] base=MonoBehaviour

```text
  FIELD public MeshRenderer sky
  FIELD public Light sun
  FIELD public AnimationCurve blendCurve
  FIELD public ColorSet[] colorSets
  METHOD public void .ctor()
```

### FogVolume [public class] base=MonoBehaviour

```text
  FIELD public FogType _FogType
  FIELD public bool RenderableInSceneView
  FIELD public FogVolume ShadowCaster
  FIELD public Texture2D _PerformanceLUT
  FIELD public Vector3 fogVolumeScale
  FIELD public Color FogMainColor
  FIELD public Color _FogColor
  FIELD public bool _AmbientAffectsFogColor
  FIELD public float Exposure
  FIELD public float Offset
  FIELD public float Gamma
  FIELD public bool Tonemap
  FIELD public float Visibility
  FIELD public bool ColorAdjust
  FIELD public int _SelfShadowSteps
  FIELD public int ShadowCameraSkippedFrames
  FIELD public Color _SelfShadowColor
  FIELD public float VolumeFogInscatteringAnisotropy
  FIELD public float VolumeFogInscatteringIntensity
  FIELD public float VolumeFogInscatteringStartDistance
  FIELD public float VolumeFogInscatteringTransitionWideness
  FIELD public Color VolumeFogInscatteringColor
  FIELD public bool VolumeFogInscattering
  FIELD public float HeightAbsorption
  FIELD public float HeightAbsorptionMin
  FIELD public float HeightAbsorptionMax
  FIELD public bool SunAttached
  FIELD public Light Sun
  FIELD public bool _ShadeNoise
  FIELD public bool _DirectionalLighting
  FIELD public float _DirectionalLightingDistance
  FIELD public float DirectLightingShadowDensity
  FIELD public Color LightExtinctionColor
  FIELD public int DirectLightingShadowSteps
  FIELD public bool bAbsorption
  FIELD public float Absorption
  FIELD public float _LightExposure
  FIELD public bool Lambert
  FIELD public float LambertianBias
  FIELD public float NormalDistance
  FIELD public float DirectLightingAmount
  FIELD public float DirectLightingDistance
  FIELD public float ShadowBrightness
  FIELD public Color _AmbientColor
  FIELD public float ShadowShift
  FIELD public float PointLightsIntensity
  FIELD public float PointLightingDistance
  FIELD public float PointLightingDistance2Camera
  FIELD public float PointLightCullSizeMultiplier
  FIELD public bool PointLightsActive
  FIELD public bool EnableInscattering
  FIELD public Color InscatteringColor
  FIELD public Texture2D _LightHaloTexture
  FIELD public Texture2D CoverageTex
  FIELD public bool LightHalo
  FIELD public float _HaloWidth
  FIELD public float _HaloOpticalDispersion
  FIELD public float _HaloRadius
  FIELD public float _HaloIntensity
  FIELD public float _HaloAbsorption
  FIELD public float InscatteringShape
  FIELD public float InscatteringIntensity
  FIELD public float InscatteringStartDistance
  FIELD public float InscatteringTransitionWideness
  FIELD public bool EnableNoise
  FIELD public int Octaves
  FIELD public float _DetailMaskingThreshold
  FIELD public bool bSphericalFade
  FIELD public float SphericalFadeDistance
  FIELD public float DetailDistance
  FIELD public float DetailTiling
  FIELD public float _DetailRelativeSpeed
  FIELD public float _BaseRelativeSpeed
  FIELD public float _NoiseDetailRange
  FIELD public float _Curl
  FIELD public float BaseTiling
  FIELD public float Coverage
  FIELD public float NoiseDensity
  FIELD public float _3DNoiseScale
  FIELD public int Iterations
  FIELD public BlendMode _BlendMode
  FIELD public float IterationStep
  FIELD public float _OptimizationFactor
  FIELD public SamplingMethod _SamplingMethod
  FIELD public bool _VisibleByReflectionProbeStatic
  FIELD public GameObject GameCameraGO
  FIELD public DebugMode _DebugMode
  FIELD public bool useHeightGradient
  FIELD public float GradMin
  FIELD public float GradMax
  FIELD public float GradMin2
  FIELD public float GradMax2
  FIELD public Texture3D _NoiseVolume2
  FIELD public Texture3D _NoiseVolume
  FIELD public float NoiseIntensity
  FIELD public float NoiseContrast
  FIELD public float FadeDistance
  FIELD public float Vortex
  FIELD public VortexAxis _VortexAxis
  FIELD public bool bVolumeFog
  FIELD public bool VolumeFogInscatterColorAffectedWithFogColor
  FIELD public LightScatterMethod _LightScatterMethod
  FIELD public float rotation
  FIELD public float RotationSpeed
  FIELD public Vector4 Speed
  FIELD public Vector4 Stretch
  FIELD public bool SceneCollision
  FIELD public bool ShowPrimitives
  FIELD public bool EnableDistanceFields
  FIELD public float _PrimitiveEdgeSoftener
  FIELD public float _PrimitiveCutout
  FIELD public float Constrain
  FIELD public float _SceneIntersectionSoftness
  FIELD public float _jitter
  FIELD public MeshRenderer FogRenderer
  FIELD public Texture2D[] _InspectorBackground
  FIELD public int _InspectorBackgroundIndex
  FIELD public string Description
  FIELD public bool EnableGradient
  FIELD public Texture2D Gradient
  FIELD public bool HideWireframe
  FIELD public bool SaveMaterials
  FIELD public bool RequestSavingMaterials
  FIELD public int DrawOrder
  FIELD public bool ShowDebugGizmos
  FIELD public RenderTexture RT_Opacity
  FIELD public RenderTexture RT_OpacityBlur
  FIELD public float ShadowCutoff
  FIELD public bool CastShadows
  FIELD public GameObject ShadowCameraGO
  FIELD public int shadowCameraPosition
  FIELD public ShadowCamera _ShadowCamera
  FIELD public float _PushAlpha
  FIELD public Shader FogVolumeShader
  FIELD public Mesh ShadowProjectorMesh
  FIELD public Color ShadowColor
  FIELD public CompareFunction _ztest
  FIELD public FogVolumeData _FogVolumeData
  FIELD public bool ExcludeFromLowRes
  FIELD public float PointLightCPUMaxDistance
  FIELD public float PointLightScreenMargin
  FIELD public bool PointLightsRealTimeUpdate
  FIELD public bool PointLightBoxCheck
  FIELD public bool PrimitivesRealTimeUpdate
  FIELD public bool IsVisible
  FIELD public bool CreateSurrogate
  FIELD public bool InjectCustomDepthBuffer
  FIELD public bool UseConvolvedLightshafts
  PROP public int ShadowCameraPosition {get/set}
  PROP public Material FogMaterial {get}
  PROP public bool HasUpdatedBoxMesh {get}
  METHOD public void .ctor()
  METHOD public void setNoiseIntensity(float value)
  METHOD public float GetVisibility()
  METHOD public void FindFogVolumeData()
  METHOD public void AssignCamera()
  METHOD public bool PointIsInsideVolume(Vector3 PointPosition)
  METHOD public static void Wireframe(GameObject obj, bool Enable)
  METHOD public void RenderSurrogate()
  METHOD public void UpdateBoxMesh()
  METHOD public int GetVisibleLightCount()
  METHOD public int GetTotalLightCount()
  METHOD public int GetVisiblePrimitiveCount()
  METHOD public int GetTotalPrimitiveCount()
```

### FogVolumeCamera [public class] base=MonoBehaviour

```text
  FIELD public string FogVolumeResolution
  FIELD public RenderTexture RT_FogVolume
  FIELD public RenderTexture RT_FogVolumeR
  FIELD public int _Downsample
  FIELD public Camera ThisCamera
  FIELD public Camera SceneCamera
  FIELD public LayerMask DepthMask
  FIELD public RenderTexture RT_Depth
  FIELD public RenderTexture RT_DepthR
  FIELD public float upsampleDepthThreshold
  FIELD public RenderTexture[] lowProfileDepthRT
  PROP public int screenX {get}
  PROP public int screenY {get}
  PROP public UpsampleMode upsampleMode {get/set}
  PROP public bool useBilateralUpsampling {get/set}
  PROP public bool showBilateralEdge {get/set}
  METHOD public void .ctor()
  METHOD public static bool BilateralUpsamplingEnabled()
  METHOD public void ShowBilateralEdge(bool b)
  METHOD public RenderTextureReadWrite GetRTReadWrite()
  METHOD public RenderTextureFormat GetRTFormat()
  METHOD protected void GetRT(RenderTexture& rt, int2 size, string name)
  METHOD public void ReleaseRT(RenderTexture rt)
  METHOD protected void Get_RT_Depth(RenderTexture& rt, int2 size, string name)
  METHOD public void RenderDepth()
  METHOD public void Render()
```

### FogVolumeData [public class] base=MonoBehaviour

```text
  PROP public bool ForceNoRenderer {get/set}
  PROP public Camera GameCamera {get/set}
  PROP public Camera GetFogVolumeCamera {get}
  METHOD public void .ctor()
  METHOD public void setDownsample(int val)
  METHOD public void FindFogVolumes()
  METHOD public void FindCamera()
```

### FogVolumeDirectionalLight [public class] base=MonoBehaviour

```text
  FIELD public FogVolume[] _TargetFogVolumes
  FIELD public Vector2 MiniaturePosition
  FIELD public FogVolume _ProminentFogVolume
  FIELD public Material FogVolumeMaterial
  FIELD public float _CameraVerticalPosition
  FIELD public Antialiasing _Antialiasing
  FIELD public Resolution Size
  FIELD public Camera ShadowCamera
  FIELD public float _FogVolumeShadowMapEdgeSoftness
  FIELD public ScaleMode _ScaleMode
  FIELD public LayerMask LayersToRender
  FIELD public Shader outputDepth
  FIELD public GameObject GOShadowCamera
  FIELD public bool CameraVisible
  FIELD public UpdateMode _UpdateMode
  FIELD public float Scale
  FIELD public int SkipFrames
  FIELD public bool ShowMiniature
  FIELD public Material DebugViewMaterial
  FIELD public Transform _GameObjectFocus
  FIELD public FocusMode _FocusMode
  FIELD public Shader quadShader
  PROP public Material QuadMaterial {get}
  METHOD public void .ctor()
  METHOD public void Refresh()
  METHOD public void Render()
  METHOD public void AddAllFogVolumesToThisLight()
  METHOD public void RemoveAllFogVolumesFromThisLight()
```

### FogVolumeLight [public class] base=MonoBehaviour

```text
  FIELD public bool IsAddedToNormalLight
  FIELD public bool IsPointLight
  FIELD public bool Enabled
  FIELD public Color Color
  FIELD public float Intensity
  FIELD public float Range
  FIELD public float Angle
  METHOD public void .ctor()
```

### FogVolumeLightManager [public class] base=MonoBehaviour

```text
  PROP public int CurrentLightCount {get/set}
  PROP public int VisibleLightCount {get/set}
  PROP public bool DrawDebugData {get/set}
  PROP public bool AlreadyUsesTransformForPoI {get}
  METHOD public void .ctor()
  METHOD public void FindLightsInScene()
  METHOD public void FindLightsInFogVolume()
  METHOD public bool AddSimulatedPointLight(FogVolumeLight _light)
  METHOD public bool AddSimulatedSpotLight(FogVolumeLight _light)
  METHOD public bool AddPointLight(Light _light)
  METHOD public bool AddSpotLight(Light _light)
  METHOD public bool RemoveLight(Transform _lightToRemove)
  METHOD public void ManualUpdate(Plane[]& _frustumPlanes)
  METHOD public void OnDrawGizmos()
  METHOD public void SetPointLightCullSizeMultiplier(float _cullSizeMultiplier)
  METHOD public void SetPointOfInterest(Vector3 _pointOfInterest)
  METHOD public void SetPointOfInterest(Transform _pointOfInterest)
  METHOD public Vector4[] GetLightPositionArray()
  METHOD public Vector4[] GetLightRotationArray()
  METHOD public Color[] GetLightColorArray()
  METHOD public Vector4[] GetLightData()
  METHOD public void Initialize()
  METHOD public void Deinitialize()
  METHOD public void SetFrustumPlanes(Plane[]& _frustumPlanes)
```

### FogVolumePrimitive [public class] base=MonoBehaviour

```text
  FIELD public BoxCollider BoxColl
  FIELD public SphereCollider SphereColl
  FIELD public bool IsPersistent
  FIELD public EFogVolumePrimitiveType Type
  FIELD public bool IsSubtractive
  FIELD public Material PrimitiveMaterial
  PROP public Transform GetTransform {get}
  PROP public Vector3 GetPrimitiveScale {get}
  PROP public Bounds Bounds {get}
  METHOD public void .ctor()
  METHOD public void AddColliderIfNeccessary(EFogVolumePrimitiveType _type)
```

### FogVolumePrimitiveManager [public class] base=MonoBehaviour

```text
  PROP public int CurrentPrimitiveCount {get/set}
  PROP public int VisiblePrimitiveCount {get/set}
  PROP public bool AlreadyUsesTransformForPoI {get}
  METHOD public void .ctor()
  METHOD public void FindPrimitivesInFogVolume()
  METHOD public bool AddPrimitiveBox(FogVolumePrimitive _box)
  METHOD public bool AddPrimitiveSphere(FogVolumePrimitive _sphere)
  METHOD public bool RemovePrimitive(Transform _primitiveToRemove)
  METHOD public void SetPointOfInterest(Vector3 _pointOfInterest)
  METHOD public void SetPointOfInterest(Transform _pointOfInterest)
  METHOD public void OnDrawGizmos()
  METHOD public void ManualUpdate(Plane[]& _frustumPlanes)
  METHOD public void SetVisibility(bool _enabled)
  METHOD public void Initialize()
  METHOD public void Deinitialize()
  METHOD public Vector4[] GetPrimitivePositionArray()
  METHOD public Vector4[] GetPrimitiveScaleArray()
  METHOD public Matrix4x4[] GetPrimitiveTransformArray()
  METHOD public Vector4[] GetPrimitiveDataArray()
```

### FogVolumePriority [public class] base=MonoBehaviour

```text
  FIELD public Camera GameCamera
  FIELD public int FogOrderCameraAbove
  FIELD public int FogOrderCameraBelow
  FIELD public float HeightThreshold
  FIELD public FogVolume thisFog
  FIELD public float CurrentHeight
  FIELD public GameObject Horizon
  METHOD public void .ctor()
```

### FogVolumeRenderer [public class] base=MonoBehaviour

```text
  FIELD public string FogVolumeResolution
  FIELD public BlendMode _BlendMode
  FIELD public bool GenerateDepth
  FIELD public int _Downsample
  FIELD public bool BilateralUpsampling
  FIELD public bool ShowBilateralEdge
  FIELD public UpsampleMode USMode
  FIELD public Camera ThisCamera
  FIELD public FogVolumeCamera _FogVolumeCamera
  FIELD public float upsampleDepthThreshold
  FIELD public bool HDR
  FIELD public bool TAA
  FIELD public FogVolumeTAA _TAA
  FIELD public int DepthLayer2
  FIELD public bool SceneBlur
  METHOD public void .ctor()
  METHOD public void setDownsample(int val)
```

### FogVolumeRenderManager [public class] base=MonoBehaviour

```text
  FIELD public Camera SceneCamera
  FIELD public Camera SecondaryCamera
  METHOD public void .ctor()
  METHOD public void RenderEye(RenderTexture targetTexture, Vector3 camPosition, Quaternion camRotation, Matrix4x4 camProjectionMatrix, Shader CameraShader)
```

### FogVolumeScreen [public class] base=MonoBehaviour

```text
  FIELD public int Downsample
  FIELD public Camera SceneCamera
  FIELD public int FogVolumeLayer
  FIELD public int iterations
  FIELD public float blurSpread
  FIELD public int _BloomDowsample
  FIELD public float threshold
  FIELD public float intensity
  FIELD public float _Saturation
  FIELD public float blurSize
  FIELD public int blurIterations
  FIELD public bool SceneBloom
  PROP public int screenX {get}
  PROP public int screenY {get}
  PROP public string FogVolumeLayerName {get/set}
  PROP public FogVolumeScreen instance {get}
  METHOD public void .ctor()
  METHOD protected void OnDisable()
  METHOD public void FourTapCone(RenderTexture source, RenderTexture dest, int iteration)
  METHOD public RenderTextureFormat GetRTFormat()
  METHOD public void ReleaseRT(RenderTexture rt)
  METHOD public RenderTextureReadWrite GetRTReadWrite()
  METHOD protected void GetRT(RenderTexture& rt, int2 size, string name)
  METHOD public void ConvolveFogVolume()
```

### FogVolumeTAA [public class] base=EffectBase

```text
  FIELD public Shader reprojectionShader
  FIELD public Neighborhood neighborhood
  FIELD public bool unjitterColorSamples
  FIELD public bool unjitterNeighborhood
  FIELD public bool unjitterReprojection
  FIELD public bool useYCoCg
  FIELD public bool useClipping
  FIELD public bool useDilation
  FIELD public bool useMotionBlur
  FIELD public bool useOptimizations
  FIELD public float feedbackMin
  FIELD public float feedbackMax
  FIELD public float motionBlurStrength
  FIELD public bool motionBlurIgnoreFF
  METHOD public void .ctor()
  METHOD public void TAA(RenderTexture& source)
```

### follow [public class] base=MonoBehaviour

```text
  FIELD public Transform target
  METHOD public void .ctor()
```

### FxPro [public class] base=MonoBehaviour

```text
  FIELD public EffectsQuality Quality
  FIELD public Texture2D LensDirtTexture
  FIELD public float LensDirtIntensity
  FIELD public bool ChromaticAberration
  FIELD public bool ChromaticAberrationPrecise
  FIELD public float ChromaticAberrationOffset
  FIELD public float SCurveIntensity
  FIELD public bool LensCurvatureEnabled
  FIELD public float LensCurvaturePower
  FIELD public bool LensCurvaturePrecise
  FIELD public float FilmGrainIntensity
  FIELD public float FilmGrainTiling
  FIELD public float VignettingIntensity
  FIELD public bool DOFEnabled
  FIELD public bool BlurCOCTexture
  FIELD public DOFHelperParams DOFParams
  FIELD public bool VisualizeCOC
  FIELD public bool ColorEffectsEnabled
  FIELD public Color CloseTint
  FIELD public Color FarTint
  FIELD public float CloseTintStrength
  FIELD public float FarTintStrength
  FIELD public float DesaturateDarksStrength
  FIELD public float DesaturateFarObjsStrength
  FIELD public Color FogTint
  FIELD public float FogStrength
  FIELD public bool HalfResolution
  PROP public Material Mat {get}
  METHOD public void .ctor()
  METHOD public void Start()
  METHOD public void Init(bool searchForNonDepthmapAlphaObjects=False)
  METHOD public void OnEnable()
  METHOD public void OnDisable()
  METHOD public void OnValidate()
  METHOD public static RenderTexture DownsampleTex(RenderTexture input, float downsampleBy)
  METHOD public void OnRenderImage(RenderTexture source, RenderTexture destination)
```

### GamecenterManager [public class] base=MonoBehaviour

```text
  FIELD public GameObject leaderboardsButton
  FIELD public GameObject gamecenterButton
  FIELD public bool loggedIn
  FIELD public bool tryingToLogin
  FIELD public int nClimbersAtTop
  FIELD public int numberOfWinsLocal
  FIELD public int numberOfWinsRemote
  METHOD public void .ctor()
  METHOD public void InitializeGameCenter()
  METHOD public void reportScore()
  METHOD public void showLeaderboards()
```

### GiftSpawner [public class] base=MonoBehaviour

```text
  FIELD public GameObject gift
  FIELD public Transform player
  FIELD public Transform spawn1
  FIELD public Transform spawn2
  METHOD public void .ctor()
```

### GravityControl [public class] base=MonoBehaviour

```text
  FIELD public Transform[] gravityWells
  FIELD public GameObject creditsPrefab
  FIELD public Transform creditsParent
  FIELD public bool creditsUp
  FIELD public ProgressMeter progressMeter
  FIELD public GameObject starNest
  FIELD public Narrator narrator
  FIELD public SettingsManager settingsMenu
  FIELD public Camera fgCam
  FIELD public bool winVerified
  METHOD public void .ctor()
  METHOD public void Win(float WinTime)
```

### GravityControlLite [public class] base=MonoBehaviour

```text
  FIELD public Attractors[] gravityWells
  METHOD public void .ctor()
```

### GroundCol [public class] base=MonoBehaviour

```text
  FIELD public Color groundCol
  FIELD public SoundMaterial material
  METHOD public void .ctor()
```

### HammerCollisions [public class] base=MonoBehaviour

```text
  FIELD public ImpactBlur impactBlur
  FIELD public Dictionary<Collider2D,IndexedCollision> collisionPoints
  FIELD public PhysicsMaterial2D staticFriction
  FIELD public PhysicsMaterial2D slidingFriction
  FIELD public MeshRenderer headMesh
  FIELD public ParticleSystem debris
  FIELD public ParticleSystem sparks
  FIELD public ParticleSystem dust
  FIELD public AudioClip[] whooshes
  FIELD public GameObject player
  FIELD public HitSoundProvider hs
  METHOD public void .ctor()
```

### HideBelowIOSVersion [public class] base=MonoBehaviour

```text
  FIELD public int majorV
  FIELD public int minorV
  METHOD public void .ctor()
```

### HitSoundProvider [public class] base=MonoBehaviour

```text
  FIELD public List<AudioClip> rockhits
  FIELD public List<AudioClip> woodhits
  FIELD public List<AudioClip> metalhits
  FIELD public List<AudioClip> plastichits
  FIELD public List<AudioClip> furniturehits
  FIELD public List<AudioClip> snowhits
  FIELD public List<AudioClip> cardboardhits
  FIELD public List<AudioClip> snakehits
  FIELD public List<AudioClip> solidmetalhits
  FIELD public List<AudioClip> rockhardhits
  FIELD public List<AudioClip> woodhardhits
  FIELD public List<AudioClip> metalhardhits
  FIELD public List<AudioClip> plastichardhits
  FIELD public List<AudioClip> furniturehardhits
  FIELD public List<AudioClip> snowhardhits
  FIELD public List<AudioClip> cardboardhardhits
  FIELD public List<AudioClip> snakehardhits
  FIELD public List<AudioClip> solidmetalhardhits
  FIELD public List<AudioClip> rockscrapes
  FIELD public List<AudioClip> woodscrapes
  FIELD public List<AudioClip> metalscrapes
  FIELD public List<AudioClip> plasticscrapes
  FIELD public List<AudioClip> furniturescrapes
  FIELD public List<AudioClip> snowscrapes
  FIELD public List<AudioClip> cardboardscrapes
  FIELD public List<AudioClip> snakescrapes
  FIELD public List<AudioClip> solidmetalscrapes
  METHOD public void .ctor()
  METHOD public AudioClip GetHit(SoundMaterial mat)
  METHOD public AudioClip GetHardHit(SoundMaterial mat)
  METHOD public AudioClip GetScrape(SoundMaterial mat)
```

### ImpactBlur [public class] base=MonoBehaviour

```text
  FIELD public GameObject[] sprites
  FIELD public float shrinkTime
  METHOD public void .ctor()
  METHOD public void Impact(Vector2 pos, float size)
```

### IndexedCollision [public class] base=object

```text
  FIELD public ContactPoint2D[] Colliders
  FIELD public int Count
  METHOD public void .ctor()
```

### LightmapDefaults [public class] base=MonoBehaviour

```text
  FIELD public Color top
  FIELD public Color middle
  FIELD public Color bottom
  METHOD public void .ctor()
```

### Loader [public class] base=MonoBehaviour

```text
  FIELD public Image humble
  FIELD public Button continueButton
  FIELD public Button newgameButton
  FIELD public Image continueBar
  FIELD public Image newgameBar
  FIELD public Gradient loadingGradient
  FIELD public Image fader
  FIELD public ParticleSystem scrapeParticles
  FIELD public Animator hammerAnim
  FIELD public RectTransform menu
  FIELD public AnimationCurve appearCurve
  FIELD public RectTransform titleMask
  FIELD public Transform rock
  FIELD public Transform hammer
  FIELD public GameObject fog
  FIELD public AudioClip attachSound
  FIELD public AudioClip releaseSound
  FIELD public GameObject settingsMenuLeft
  FIELD public GameObject settingsMenuRight
  FIELD public GameObject mouseQuery
  METHOD public void .ctor()
  METHOD public void Resume()
  METHOD public void SaveTrackpadSetting(bool trackpad)
  METHOD public void QuitGame()
  METHOD public void ShowSettings()
  METHOD public void HideSettings()
  METHOD public void ShowCredits()
  METHOD public void DoCredits()
  METHOD public void ContinueGame()
  METHOD public void StartGame()
  METHOD public void DoQuit()
  METHOD public void EndIntroAnim()
  METHOD public void SetLanguage(int newLang)
```

### LoadingIndicatorFadeout [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### Match2DTransform [public class] base=MonoBehaviour

```text
  FIELD public Transform target
  METHOD public void .ctor()
```

### MB_AtlasesAndRects [public class] base=object

```text
  FIELD public Texture2D[] atlases
  FIELD public List<MB_MaterialAndUVRect> mat2rect_map
  FIELD public string[] texPropertyNames
  METHOD public void .ctor()
```

### MB_MaterialAndUVRect [public class] base=object

```text
  FIELD public Material material
  FIELD public Rect atlasRect
  FIELD public string srcObjName
  FIELD public Rect samplingRectMatAndUVTiling
  FIELD public Rect sourceMaterialTiling
  FIELD public Rect samplingEncapsulatinRect
  METHOD public void .ctor(Material m, Rect destRect, Rect samplingRectMatAndUVTiling, Rect sourceMaterialTiling, Rect samplingEncapsulatinRect, string objName)
  METHOD public override int GetHashCode()
  METHOD public override bool Equals(object obj)
```

### MB_MultiMaterial [public class] base=object

```text
  FIELD public Material combinedMaterial
  FIELD public bool considerMeshUVs
  FIELD public List<Material> sourceMaterials
  METHOD public void .ctor()
```

### MB_TextureCombinerRenderTexture [public class] base=object

```text
  FIELD public MB2_LogLevel LOG_LEVEL
  METHOD public void .ctor()
  METHOD public Texture2D DoRenderAtlas(GameObject gameObject, int width, int height, int padding, Rect[] rss, List<MB_TexSet> textureSetss, int indexOfTexSetToRenders, ShaderTextureProperty texPropertyname, TextureBlender resultMaterialTextureBlender, bool isNormalMap, bool fixOutOfBoundsUVs, bool considerNonTextureProperties, MB3_TextureCombiner texCombiner, MB2_LogLevel LOG_LEV)
  METHOD public void OnRenderObject()
```

### MB2_TestShowHide [public class] base=MonoBehaviour

```text
  FIELD public MB3_MeshBaker mb
  FIELD public GameObject[] objs
  METHOD public void .ctor()
```

### MB2_TestUpdate [public class] base=MonoBehaviour

```text
  FIELD public MB3_MeshBaker meshbaker
  FIELD public MB3_MultiMeshBaker multiMeshBaker
  FIELD public GameObject[] objsToMove
  FIELD public GameObject objWithChangingUVs
  METHOD public void .ctor()
```

### MB2_TextureBakeResults [public class] base=ScriptableObject

```text
  FIELD public int version
  FIELD public MB_MaterialAndUVRect[] materialsAndUVRects
  FIELD public MB_MultiMaterial[] resultMaterials
  FIELD public bool doMultiMaterial
  FIELD public Material[] materials
  FIELD public bool fixOutOfBoundsUVs
  FIELD public Material resultMaterial
  METHOD public void .ctor()
  METHOD public static MB2_TextureBakeResults CreateForMaterialsOnRenderer(GameObject[] gos, List<Material> matsOnTargetRenderer)
  METHOD public bool DoAnyResultMatsUseConsiderMeshUVs()
  METHOD public bool ContainsMaterial(Material m)
  METHOD public string GetDescription()
  METHOD public static bool IsMeshAndMaterialRectEnclosedByAtlasRect(Rect uvR, Rect sourceMaterialTiling, Rect samplingEncapsulatinRect, MB2_LogLevel logLevel)
```

### MB2_UpdateSkinnedMeshBoundsFromBones [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### MB2_UpdateSkinnedMeshBoundsFromBounds [public class] base=MonoBehaviour

```text
  FIELD public List<GameObject> objects
  METHOD public void .ctor()
```

### MB3_AtlasPackerRenderTexture [public class] base=MonoBehaviour

```text
  FIELD public int width
  FIELD public int height
  FIELD public int padding
  FIELD public bool isNormalMap
  FIELD public bool fixOutOfBoundsUVs
  FIELD public bool considerNonTextureProperties
  FIELD public TextureBlender resultMaterialTextureBlender
  FIELD public Rect[] rects
  FIELD public Texture2D tex1
  FIELD public List<MB_TexSet> textureSets
  FIELD public int indexOfTexSetToRender
  FIELD public ShaderTextureProperty texPropertyName
  FIELD public MB2_LogLevel LOG_LEVEL
  FIELD public Texture2D testTex
  FIELD public Material testMat
  METHOD public void .ctor()
  METHOD public Texture2D OnRenderAtlas(MB3_TextureCombiner combiner)
```

### MB3_BatchPrefabBaker [public class] base=MonoBehaviour

```text
  FIELD public MB3_PrefabBakerRow[] prefabRows
  FIELD public string outputPrefabFolder
  METHOD public void .ctor()
```

### MB3_BoneWeightCopier [public class] base=MonoBehaviour

```text
  FIELD public GameObject inputGameObject
  FIELD public GameObject outputPrefab
  FIELD public float radius
  FIELD public SkinnedMeshRenderer seamMesh
  FIELD public string outputFolder
  METHOD public void .ctor()
```

### MB3_DisableHiddenAnimations [public class] base=MonoBehaviour

```text
  FIELD public List<Animation> animationsToCull
  METHOD public void .ctor()
```

### MB3_KMeansClustering [public class] base=object

```text
  METHOD public void .ctor(List<GameObject> gos, int numClusters)
  METHOD public List<Renderer> GetCluster(int idx, Vector3& mean, float& size)
  METHOD public void Cluster()
```

### MB3_MeshBaker [public class] base=MB3_MeshBakerCommon

```text
  FIELD protected MB3_MeshCombinerSingle _meshCombiner
  PROP public MB3_MeshCombiner meshCombiner {get}
  METHOD public void .ctor()
  METHOD public void BuildSceneMeshObject()
  METHOD public virtual bool ShowHide(GameObject[] gos, GameObject[] deleteGOs)
  METHOD public virtual void ApplyShowHide()
  METHOD public override bool AddDeleteGameObjects(GameObject[] gos, GameObject[] deleteGOs, bool disableRendererInSource)
  METHOD public override bool AddDeleteGameObjectsByID(GameObject[] gos, int[] deleteGOinstanceIDs, bool disableRendererInSource)
```

### MB3_MeshBakerCommon [public abstract class] base=MB3_MeshBakerRoot

```text
  FIELD public List<GameObject> objsToMesh
  FIELD public bool useObjsToMeshFromTexBaker
  FIELD public bool clearBuffersAfterBake
  FIELD public string bakeAssetsInPlaceFolderPath
  FIELD public GameObject resultPrefab
  PROP public MB3_MeshCombiner meshCombiner {get}
  PROP public MB2_TextureBakeResults textureBakeResults {get/set}
  METHOD protected void .ctor()
  METHOD public override List<GameObject> GetObjectsToCombine()
  METHOD public void EnableDisableSourceObjectRenderers(bool show)
  METHOD public virtual void ClearMesh()
  METHOD public virtual void DestroyMesh()
  METHOD public virtual void DestroyMeshEditor(MB2_EditorMethodsInterface editorMethods)
  METHOD public virtual int GetNumObjectsInCombined()
  METHOD public virtual int GetNumVerticesFor(GameObject go)
  METHOD public MB3_TextureBaker GetTextureBaker()
  METHOD public virtual abstract bool AddDeleteGameObjects(GameObject[] gos, GameObject[] deleteGOs, bool disableRendererInSource=True)
  METHOD public virtual abstract bool AddDeleteGameObjectsByID(GameObject[] gos, int[] deleteGOinstanceIDs, bool disableRendererInSource=True)
  METHOD public virtual void Apply(GenerateUV2Delegate uv2GenerationMethod=)
  METHOD public virtual void Apply(bool triangles, bool vertices, bool normals, bool tangents, bool uvs, bool uv2, bool uv3, bool uv4, bool colors, bool bones=False, bool blendShapesFlag=False, GenerateUV2Delegate uv2GenerationMethod=)
  METHOD public virtual bool CombinedMeshContains(GameObject go)
  METHOD public virtual void UpdateGameObjects(GameObject[] gos, bool recalcBounds=True, bool updateVertices=True, bool updateNormals=True, bool updateTangents=True, bool updateUV=False, bool updateUV1=False, bool updateUV2=False, bool updateColors=False, bool updateSkinningInfo=False)
  METHOD public virtual void UpdateSkinnedMeshApproximateBounds()
  METHOD public virtual void UpdateSkinnedMeshApproximateBoundsFromBones()
  METHOD public virtual void UpdateSkinnedMeshApproximateBoundsFromBounds()
  METHOD protected virtual bool _ValidateForUpdateSkinnedMeshBounds()
```

### MB3_MeshBakerGrouper [public class] base=MonoBehaviour

```text
  FIELD public MB3_MeshBakerGrouperCore grouper
  FIELD public ClusterType clusterType
  FIELD public GrouperData data
  FIELD public Bounds sourceObjectBounds
  METHOD public void .ctor()
  METHOD public MB3_MeshBakerGrouperCore CreateGrouper(ClusterType t, GrouperData data)
```

### MB3_MeshBakerRoot [public abstract class] base=MonoBehaviour

```text
  FIELD public static bool DO_INTEGRITY_CHECKS
  FIELD public Vector3 sortAxis
  PROP public MB2_TextureBakeResults textureBakeResults {get/set}
  METHOD protected void .ctor()
  METHOD public virtual List<GameObject> GetObjectsToCombine()
  METHOD public static bool DoCombinedValidate(MB3_MeshBakerRoot mom, MB_ObjsToCombineTypes objToCombineType, MB2_EditorMethodsInterface editorMethods, MB2_ValidationLevel validationLevel)
```

### MB3_MultiMeshBaker [public class] base=MB3_MeshBakerCommon

```text
  FIELD protected MB3_MultiMeshCombiner _meshCombiner
  PROP public MB3_MeshCombiner meshCombiner {get}
  METHOD public void .ctor()
  METHOD public override bool AddDeleteGameObjects(GameObject[] gos, GameObject[] deleteGOs, bool disableRendererInSource)
  METHOD public override bool AddDeleteGameObjectsByID(GameObject[] gos, int[] deleteGOs, bool disableRendererInSource)
```

### MB3_TestAddingRemovingSkinnedMeshes [public class] base=MonoBehaviour

```text
  FIELD public MB3_MeshBaker meshBaker
  FIELD public GameObject[] g
  METHOD public void .ctor()
```

### MB3_TestBakeAllWithSameMaterial [public class] base=MonoBehaviour

```text
  FIELD public GameObject[] listOfObjsToCombineGood
  FIELD public GameObject[] listOfObjsToCombineBad
  METHOD public void .ctor()
```

### MB3_TestRenderTextureTestHarness [public class] base=MonoBehaviour

```text
  FIELD public Texture2D input
  FIELD public bool doColor
  FIELD public Color32 color
  METHOD public void .ctor()
  METHOD public Texture2D Create3x3Tex()
  METHOD public Texture2D Create3x3Clone()
  METHOD public static void TestRender(Texture2D input, Texture2D output)
```

### MB3_TestTexturePacker [public class] base=MonoBehaviour

```text
  FIELD public int numTex
  FIELD public int min
  FIELD public int max
  FIELD public float xMult
  FIELD public float yMult
  FIELD public bool imgsMustBePowerOfTwo
  FIELD public List<Vector2> imgsToAdd
  FIELD public int padding
  FIELD public int maxDim
  FIELD public bool doPowerOfTwoTextures
  FIELD public bool doMultiAtlas
  FIELD public MB2_LogLevel logLevel
  FIELD public string res
  FIELD public AtlasPackingResult[] rs
  METHOD public void .ctor()
  METHOD public void GenerateListOfImagesToAdd()
  METHOD public void RunTestHarness()
```

### MB3_TextureBaker [public class] base=MB3_MeshBakerRoot

```text
  FIELD public MB2_LogLevel LOG_LEVEL
  FIELD protected MB2_TextureBakeResults _textureBakeResults
  FIELD protected int _atlasPadding
  FIELD protected int _maxAtlasSize
  FIELD protected bool _resizePowerOfTwoTextures
  FIELD protected bool _fixOutOfBoundsUVs
  FIELD protected int _maxTilingBakeSize
  FIELD protected MB2_PackingAlgorithmEnum _packingAlgorithm
  FIELD protected bool _meshBakerTexturePackerForcePowerOfTwo
  FIELD protected List<ShaderTextureProperty> _customShaderProperties
  FIELD protected List<string> _customShaderPropNames_Depricated
  FIELD protected bool _doMultiMaterial
  FIELD protected bool _doMultiMaterialSplitAtlasesIfTooBig
  FIELD protected bool _doMultiMaterialSplitAtlasesIfOBUVs
  FIELD protected Material _resultMaterial
  FIELD protected bool _considerNonTextureProperties
  FIELD protected bool _doSuggestTreatment
  FIELD public MB_MultiMaterial[] resultMaterials
  FIELD public List<GameObject> objsToMesh
  FIELD public OnCombinedTexturesCoroutineSuccess onBuiltAtlasesSuccess
  FIELD public OnCombinedTexturesCoroutineFail onBuiltAtlasesFail
  FIELD public MB_AtlasesAndRects[] OnCombinedTexturesCoroutineAtlasesAndRects
  PROP public MB2_TextureBakeResults textureBakeResults {get/set}
  PROP public int atlasPadding {get/set}
  PROP public int maxAtlasSize {get/set}
  PROP public bool resizePowerOfTwoTextures {get/set}
  PROP public bool fixOutOfBoundsUVs {get/set}
  PROP public int maxTilingBakeSize {get/set}
  PROP public MB2_PackingAlgorithmEnum packingAlgorithm {get/set}
  PROP public bool meshBakerTexturePackerForcePowerOfTwo {get/set}
  PROP public List<ShaderTextureProperty> customShaderProperties {get/set}
  PROP public List<string> customShaderPropNames {get/set}
  PROP public bool doMultiMaterial {get/set}
  PROP public bool doMultiMaterialSplitAtlasesIfTooBig {get/set}
  PROP public bool doMultiMaterialSplitAtlasesIfOBUVs {get/set}
  PROP public Material resultMaterial {get/set}
  PROP public bool considerNonTextureProperties {get/set}
  PROP public bool doSuggestTreatment {get/set}
  PROP public CreateAtlasesCoroutineResult CoroutineResult {get}
  METHOD public void .ctor()
  METHOD public override List<GameObject> GetObjectsToCombine()
  METHOD public MB_AtlasesAndRects[] CreateAtlases()
  METHOD public IEnumerator CreateAtlasesCoroutine(ProgressUpdateDelegate progressInfo, CreateAtlasesCoroutineResult coroutineResult, bool saveAtlasesAsAssets=False, MB2_EditorMethodsInterface editorMethods=, float maxTimePerFrame=0.01)
  METHOD public MB_AtlasesAndRects[] CreateAtlases(ProgressUpdateDelegate progressInfo, bool saveAtlasesAsAssets=False, MB2_EditorMethodsInterface editorMethods=)
  METHOD public MB3_TextureCombiner CreateAndConfigureTextureCombiner()
  METHOD public static void ConfigureNewMaterialToMatchOld(Material newMat, Material original)
```

### MipmapBias [public class] base=MonoBehaviour

```text
  FIELD public Texture[] textures
  METHOD public void .ctor()
```

### MobileManager [public class] base=MonoBehaviour

```text
  FIELD public static List<List<string>> DeviceIDsbyDeviceNameList
  FIELD public List<string> ScalePtFifty
  FIELD public List<string> ScalePtSeventyFive
  FIELD public List<string> ScaleOne
  FIELD public bool BuildBool
  FIELD public bool BuildBool1
  FIELD public bool BuildBool2
  FIELD public bool BuildBool3
  FIELD public bool BuildBool4
  FIELD public bool BuildBool5
  FIELD public List<MobileQualitySettings> AllMobileQualitySettings
  FIELD public GameObject blendProbe
  FIELD public RectTransform rect
  FIELD public GameObject PrettyButton
  FIELD public GameObject SixtyFPSButton
  FIELD public GameObject BatterySaverButton
  FIELD public GameObject StreamingButton
  FIELD public float m_CurrentFps
  FIELD public int hysteresis
  FIELD public Camera BatCam
  FIELD public Camera TreeCam
  FIELD public Camera UICam
  FIELD public DisplayMode myDisplayMode
  FIELD public GamecenterManager gcMan
  FIELD public bool Ready
  FIELD public GameObject[] Trees
  METHOD public void .ctor(MobileQualitySettings qs)
  METHOD public void .ctor()
  METHOD public MobileQualitySettings getMobileQualitySettings()
  METHOD public MobileScale getDeviceScale()
  METHOD public void ToggleClouds(bool enabled)
  METHOD public IEnumerator EnableClouds()
  METHOD public void TogglePostProc(bool enabled)
  METHOD public void RefreshCloudSettings()
  METHOD public void BeautifulOn()
  METHOD public void SixtyFramesOn()
  METHOD public void BatterySaverOn()
  METHOD public void StreamingOn()
  METHOD public void StreamingOff()
  METHOD public void SetNewQualitySettings(int SettingsInt)
```

### Narrator [public class] base=MonoBehaviour

```text
  FIELD public TextMeshProUGUI Subtitles
  FIELD public List<DialogBit> Condolences2
  FIELD public List<DialogBit> Observations2
  FIELD public CurvySpline levelSpline
  FIELD public Transform keyDialogContainer
  FIELD public int lang
  FIELD public AudioSource DJ
  FIELD public AudioSource VO
  FIELD public AudioSource Piano
  FIELD public float timePlayedThisGame
  FIELD public AudioClip mouseClip
  FIELD public AudioClip antennaClip
  FIELD public bool speedrun
  FIELD public static Narrator ActiveInstance
  METHOD public void .ctor()
  METHOD public void Pause()
  METHOD public void UnPause()
  METHOD public void setDialogDoneLists(byte[] keyDialogDone, byte[] observationDialogDone, byte[] condolenceDialogDone)
  METHOD public byte[] getKeyDialogDoneList()
  METHOD public byte[] getObservationDialogDoneList()
  METHOD public byte[] getCondolenceDialogDoneList()
  METHOD public void SetLanguage(int newlang)
  METHOD public void ToggleSubtitles(bool show)
  METHOD public void SayDialog(DialogBit bit)
  METHOD public void SlowProgress()
  METHOD public void FastRetreat()
  METHOD public void StuckOnAntenna()
  METHOD public void UpdateDistance(float d)
```

### NoodleControlsTest [public class] base=MonoBehaviour

```text
  FIELD public Text label
  FIELD public Text dpiLabel
  METHOD public void .ctor()
```

### NoodleNewsClient [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
  METHOD public static void StartSession(string platform)
  METHOD public static void SetDebugLoggingEnabled(bool enabled)
  METHOD public static void InternalWillShowCreativeCallback(bool shouldMuteAudio)
  METHOD public static void InternalDidDismissCreativeCallback(bool positiveActionTaken)
  METHOD public static void InternalWillShowMoreGamesCallback()
  METHOD public static void InternalDidDismissMoreGamesCallback()
  METHOD public static void ShowCreative()
  METHOD public static void ShowCreative(bool explicitRequest)
  METHOD public static void ShowMoreGames()
  METHOD public static bool ShowPushCampaign()
  METHOD public static string GetSupportIdentifier()
  METHOD public static string GetSupportResponseContent(int id)
  METHOD public static int GetSupportResponseId()
  METHOD public static void AcknowledgeSupportResponse(int id)
  METHOD public static bool HasPendingCreative()
  METHOD public static bool HasPendingCreative(bool explicitRequest)
  METHOD public static bool HasPushCampaign()
  METHOD public static int AvailableCampaignCount()
  METHOD public static string GetNativeCreative()
  METHOD public static void HitNativeCreative(int creativeId)
  METHOD public static void DismissedNativeCreative(int creativeId)
  METHOD public static void ResetCreativeViews()
```

### NoodlePermissionGranter [public class] base=MonoBehaviour

```text
  FIELD public static Action<bool> PermissionRequestCallback
  METHOD public void .ctor()
  METHOD public static void GrantPermission(NoodleAndroidPermission permission)
  METHOD public void Awake()
```

### OpenGift [public class] base=MonoBehaviour

```text
  FIELD public GameObject batPrefab
  FIELD public AudioSource source
  FIELD public Camera batCam
  METHOD public void .ctor()
```

### Parallax [public class] base=MonoBehaviour

```text
  FIELD public float distance
  FIELD public Color fogColor
  FIELD public Vector3 AbsolutePos
  METHOD public void .ctor()
  METHOD public void StartParallaxing()
  METHOD public void StopParallaxing()
```

### PauseButton [public class] base=MonoBehaviour

```text
  FIELD public SettingsManager settingsMan
  METHOD public void .ctor()
```

### PlayerControl [public class] base=MonoBehaviour

```text
  FIELD public HingeJoint2D hj
  FIELD public SliderJoint2D sj
  FIELD public Transform tip
  FIELD public float deadzone
  FIELD public Transform fakeCursor
  FIELD public Transform potMesh
  FIELD public float mouseSensitivity
  FIELD public bool trackpad
  FIELD public AnimationCurve trackpadCurve
  FIELD public AnimationCurve mouseCurve
  FIELD public AnimationCurve mobileCurve
  FIELD public AnimationCurve mobileCurve60
  FIELD public AnimationCurve stickCurve
  FIELD public bool loadedFromSave
  FIELD public float rawInputScaling
  FIELD public float cursorVelocityToWorldUnits
  FIELD public GameObject highAccel
  FIELD public GameObject stdAccel
  FIELD public GameObject lowAccel
  FIELD public GameObject noAccel
  FIELD public Rigidbody2D[] AttachedRigidBodies
  PROP public bool IsInputIdle {get}
  METHOD public void .ctor()
  METHOD public static IEnumerator AdjustScreenResolution(float resRatio)
  METHOD public void SetSensitivity(float newSensitivity)
  METHOD public void PauseInput(float timeToPause)
  METHOD public void StopAnimator()
  METHOD public void StartAnimator()
  METHOD public void PlayOpeningAnimation()
  METHOD public void HammerReturn()
  METHOD public void Pause()
  METHOD public void UnPause()
  METHOD public void setHighCurve()
  METHOD public void setStandardCurve()
  METHOD public void setLowCurve()
  METHOD public void setNoCurve()
```

### PlayerSounds [public class] base=MonoBehaviour

```text
  FIELD public AudioClip[] hardStrainSounds
  FIELD public AudioClip[] strainSounds
  FIELD public AudioClip[] releaseSounds
  FIELD public AudioClip[] painSounds
  FIELD public AudioClip[] impactSounds
  FIELD public AudioClip[] sadSounds
  FIELD public AudioClip[] grunts
  FIELD public AudioClip[] jumpSounds
  FIELD public AudioClip[] whuSounds
  FIELD public HingeJoint2D hj
  FIELD public SliderJoint2D sj
  FIELD public Transform hammerTransform
  FIELD public LayerMask fallLayer
  FIELD public Image strainbar
  FIELD public Image deltaStrainbar
  FIELD public Image fallBar
  FIELD public Image jerkBar
  FIELD public bool isTouching
  FIELD public SkinnedMeshRenderer skin
  FIELD public Transform neck
  FIELD public PoseControl pose
  METHOD public void .ctor()
```

### PlayerStart [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### PoseControl [public class] base=MonoBehaviour

```text
  FIELD public AnimationClip wakeup
  FIELD public Animator anim
  FIELD public Animator potAnim
  FIELD public Transform leftHand
  FIELD public Transform rightHand
  FIELD public Transform leftElbow
  FIELD public Transform rightElbow
  FIELD public Transform center
  FIELD public Transform handle
  FIELD public Transform gripCenterLeft
  FIELD public Transform gripCenterRight
  FIELD public Transform rightHandGripCenter
  FIELD public Transform leftHandGripCenter
  FIELD public SliderJoint2D slider
  FIELD public HingeJoint2D hinge
  FIELD public Vector3 off
  FIELD public Transform lookTarget
  FIELD public Transform interestingItemParent
  FIELD public float blendAmt
  FIELD public float handBlend
  FIELD public PlayerControl pc
  FIELD public CurvySpline spline
  FIELD public Transform dudeMeshHub
  FIELD public Transform hammerMeshHub
  FIELD public Transform potMeshHub
  FIELD public Transform tip
  METHOD public void .ctor()
  METHOD public void StopAnimator()
  METHOD public void StartAnimator()
  METHOD public void PlayOpeningAnimation()
  METHOD public void EnableHammer(bool enable)
```

### PotSounds [public class] base=MonoBehaviour

```text
  FIELD public AudioClip[] scrapes
  FIELD public AudioClip[] clunks
  FIELD public AudioClip[] hardclunks
  FIELD public AudioClip[] rolls
  FIELD public AudioClip[] splashes
  FIELD public PhysicsMaterial2D staticFriction
  FIELD public PhysicsMaterial2D slidingFriction
  FIELD public ParticleSystem sparks
  FIELD public ParticleSystem debris
  FIELD public ParticleSystem water
  FIELD public PolygonCollider2D bottomCol
  FIELD public Rigidbody2D potRB
  METHOD public void .ctor()
```

### ProgressMeter [public class] base=MonoBehaviour

```text
  FIELD public Transform player
  FIELD public CameraControl camControl
  FIELD public float progress
  FIELD public Narrator narrator
  FIELD public DateTimeOffset LastSeriousLossTimestamp
  METHOD public void .ctor()
  METHOD public void Pause(bool shouldPause)
```

### PropSound [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
  METHOD public void OnCollisionEnter2D(Collision2D coll)
```

### RatePopup [public class] base=MonoBehaviour

```text
  FIELD public ProgressMeter progressMeter
  FIELD public float minProgressForRating
  METHOD public void .ctor()
  METHOD public bool ShouldPrompt()
  METHOD public void ReviewGame()
```

### RattlePot [public class] base=MonoBehaviour

```text
  FIELD public AudioClip rattle1
  FIELD public AudioClip rattle2
  FIELD public AudioClip groan
  METHOD public void .ctor()
  METHOD public void Rattle1()
  METHOD public void Rattle2()
  METHOD public void Groan()
```

### ReplayKitManager [public class] base=MonoBehaviour

```text
  FIELD public Button StartStreamButton
  FIELD public Button StopStreamButton
  FIELD public Toggle camToggle
  FIELD public Toggle micToggle
  FIELD public GameObject shareURL
  FIELD public TextMeshProUGUI URLText
  FIELD public bool CamEnabled
  FIELD public bool MicEnabled
  METHOD public void .ctor()
```

### ReportContact [public class] base=MonoBehaviour

```text
  FIELD public StuckDetector detector
  FIELD public int detectorNum
  METHOD public void .ctor()
```

### RestartOnContact [public class] base=MonoBehaviour

```text
  FIELD public ScreenFader ScreenFader
  METHOD public void .ctor()
```

### RewardLogic [public class] base=MonoBehaviour

```text
  FIELD public GameObject browserMenu
  FIELD public GameObject nameMenu
  FIELD public GameObject gatePanel
  FIELD public Toggle disclaimer
  FIELD public Button yes
  FIELD public TextMeshProUGUI timeText
  FIELD public Image fader
  METHOD public void .ctor()
  METHOD public void saveBestTime()
  METHOD public void No()
  METHOD public void NoMobile()
  METHOD public void SendEmail()
  METHOD public void ReviewThisGame()
  METHOD public void EnableYes(bool shouldEnable)
  METHOD public void GiftShop()
```

### Rotator [public class] base=MonoBehaviour

```text
  FIELD public float SpinSpeed
  FIELD public Vector3 Axis
  FIELD public bool rotateSky
  METHOD public void .ctor()
```

### RSA [internal class] base=object

```text
  METHOD public void .ctor()
  METHOD public static void SimpleParseASN1(string publicKey, byte[]& modulus, byte[]& exponent)
```

### SaveState [public class] base=object

```text
  PROP public float hingePos {get/set}
  PROP public float hingeVel {get/set}
  PROP public float sliderPos {get/set}
  PROP public float sliderVel {get/set}
  PROP public Vector3 camPos {get/set}
  PROP public Vector3 playerPos {get/set}
  PROP public Quaternion playerRot {get/set}
  PROP public Vector2[] rbLinearVelocities {get/set}
  PROP public float[] rbAngularVelocities {get/set}
  PROP public Vector2[] rbPositions {get/set}
  PROP public float[] rbAngles {get/set}
  PROP public int saveNum {get/set}
  PROP public int currentCondolence {get/set}
  PROP public int currentObservation {get/set}
  PROP public string keyDialogDone {get/set}
  PROP public string condolenceDialogDone {get/set}
  PROP public string observationDialogDone {get/set}
  PROP public float timePlayed {get/set}
  PROP public string version {get/set}
  PROP public bool speedrun {get/set}
  METHOD public void .ctor()
```

### Saviour [public class] base=MonoBehaviour

```text
  FIELD public Narrator narrator
  FIELD public Rigidbody2D hammer
  FIELD public SliderJoint2D slider
  FIELD public HingeJoint2D hinge
  FIELD public Rigidbody2D cursor
  FIELD public HingeJoint2D hubJoint
  FIELD public Transform playerTransform
  FIELD public string ApplicationVersion
  FIELD public PlayerControl pc
  FIELD public ScreenFader sf
  FIELD public GravityControl gc
  FIELD public Transform spine1
  FIELD public Transform spine2
  METHOD public void .ctor()
  METHOD public void ResetPlayerButNotDialogue()
  METHOD public void SaveGameNow(bool writeToDisk)
  METHOD public SaveState Save()
  METHOD public bool LoadNewestSave()
  METHOD public void Load(SaveState loadedSave)
```

### Screener [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### ScreenFader [public class] base=MonoBehaviour

```text
  FIELD public MeshRenderer rend
  FIELD public TitleFade Title
  FIELD public Saviour saveManager
  FIELD public float fadeDuration
  METHOD public void .ctor()
  METHOD public void StartScene()
  METHOD public IEnumerator EndSceneRoutine(ScreenFaderExitType exit)
  METHOD public void EndScene(ScreenFaderExitType exit)
```

### Scroller [public class] base=MonoBehaviour

```text
  FIELD public bool inGame
  FIELD public Texture2D fadeTex
  FIELD public Narrator narrator
  FIELD public AudioClip endgameClip
  FIELD public AudioClip menuClip
  METHOD public void .ctor()
```

### SetFogQuality [public class] base=MonoBehaviour

```text
  FIELD public int[] sampleAmounts
  METHOD public void .ctor()
  METHOD public void SetQuality(int quality)
```

### SetLanguageFont [public class] base=MonoBehaviour

```text
  FIELD public TextFont[] Fonts
  METHOD public void .ctor()
```

### SettingsManager [public class] base=MonoBehaviour

```text
  FIELD public GameObject menu
  FIELD public Toggle subtitleToggle
  FIELD public Slider mouseSensitivitySlider
  FIELD public Slider SFXVolumeSlider
  FIELD public Slider MusicVolumeSlider
  FIELD public Slider VOVolumeSlider
  FIELD public GameObject player
  FIELD public GameObject cursor
  FIELD public Narrator narrator
  FIELD public GameObject menuMobile
  FIELD public Toggle subtitleToggleMobile
  FIELD public Slider mouseSensitivitySliderMobile
  FIELD public Slider SFXVolumeSliderMobile
  FIELD public Slider MusicVolumeSliderMobile
  FIELD public Slider VOVolumeSliderMobile
  FIELD public TMP_Dropdown LanguageDropdown
  FIELD public AudioMixer mixer
  FIELD public GameObject resetGame1
  FIELD public GameObject resetGame2
  FIELD public TextMeshProUGUI progressLabel
  FIELD public ProgressMeter progressMeter
  FIELD public Camera fgCam
  FIELD public Camera bgCam
  FIELD public bool canMenu
  FIELD public Toggle[] languageToggles
  FIELD public TextMeshProUGUI inputText
  FIELD public TextMeshProUGUI AVText
  FIELD public TextMeshProUGUI streamingText
  FIELD public GameObject inputPanel
  FIELD public GameObject AVPanel
  FIELD public GameObject streamingPanel
  FIELD public GameObject SkipCreditsButton
  FIELD public GameObject TrySkipCreditsButton
  FIELD public Toggle camToggle
  FIELD public Toggle micToggle
  FIELD public ReplayKitManager replayKit
  FIELD public TextMeshProUGUI URLText
  FIELD public GamecenterManager gcManager
  FIELD public Button QuitButton
  FIELD public GameObject QuitConfirmationWindow
  FIELD public GameObject ResetGameConfirmationWindow
  FIELD public RatePopup RatePopupWindow
  FIELD public TextMeshProUGUI BestTime
  FIELD public GameObject BestTimeLabel
  FIELD public TextMeshProUGUI NumberOfWins
  FIELD public GameObject NumberOfWinsLabel
  FIELD public GameObject WaitOverlay
  FIELD public ProceduralMaterial potMat
  PROP public bool IsMenuActive {get}
  PROP public bool IsQuitConfirmationWindowOpen {get}
  PROP public bool IsResetGameConfirmationWindowOpen {get}
  PROP public bool IsRatePopupWindowOpen {get}
  METHOD public void .ctor()
  METHOD public void SetLanguage(int newLang)
  METHOD public void OnLanguageChanged(int newLanguage)
  METHOD public void UpdateGoldPot()
  METHOD public void SetSFXVolume(float newVolume)
  METHOD public void SetVoiceoverVolume(float newVolume)
  METHOD public void SetMusicVolume(float newVolume)
  METHOD public void showReset1()
  METHOD public void showReset2()
  METHOD public void newGame()
  METHOD public void SetMouseSensitivity(float newSensitivity)
  METHOD public void ToggleMenu()
  METHOD public void ToggleSubtitles()
  METHOD public void OpenQuitConfirmationWindow()
  METHOD public void CloseQuitConfirmationWindow()
  METHOD public void QuitGame()
  METHOD public void OpenResetGameConfirmationWindow()
  METHOD public void CloseResetGameConfirmationWindow()
  METHOD public void ResetGame()
  METHOD public void CloseRatePopupWindow()
  METHOD public void EnableSkipCredits()
  METHOD public void DisableSkipCredits()
  METHOD public void TrySkipCredits()
  METHOD public void SkipCredits()
  METHOD public void goToInput()
  METHOD public void goToAV()
  METHOD public void goToStreaming()
  METHOD public void setBeautiful()
  METHOD public void setSixty()
  METHOD public void setBatterySave()
  METHOD public void toggleCamera(bool camera)
  METHOD public void toggleMicrophone(bool microphone)
  METHOD public void startStreaming()
  METHOD public void stopStreaming()
  METHOD public void shareURL()
  METHOD public void showLeaderboards()
```

### ShaderTour [public class] base=MonoBehaviour

```text
  FIELD public bool doTour
  METHOD public void .ctor()
```

### ShadowCamera [public class] base=MonoBehaviour

```text
  FIELD public RenderTexture RT_Opacity
  FIELD public RenderTexture RT_OpacityBlur
  FIELD public RenderTexture RT_PostProcess
  FIELD public TextureSize textureSize
  FIELD public int iterations
  FIELD public float blurSpread
  FIELD public int Downsampling
  PROP public TextureSize SetTextureSize {get/set}
  PROP protected Material BlurMaterial {get}
  PROP protected Material PostProcessMaterial {get}
  METHOD public void .ctor()
  METHOD public RenderTexture GetOpacityRT()
  METHOD public RenderTexture GetOpacityBlurRT()
  METHOD protected void GetRT(RenderTexture& rt, int size, string name)
  METHOD public void ReleaseRT(RenderTexture rt)
  METHOD public void FourTapCone(RenderTexture source, RenderTexture dest, int iteration)
  METHOD public void CameraTransform()
```

### ShadowRaycaster [public class] base=MonoBehaviour

```text
  FIELD public CurvySpline spline
  METHOD public void .ctor()
```

### SortingLayerExposed [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### SortWithSprite [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### SplashControl [public class] base=MonoBehaviour

```text
  FIELD public ParticleSystem smallSplash
  FIELD public ParticleSystem largeSplash
  FIELD public AudioClip smallSplashSound
  FIELD public AudioClip largeSplashSound
  FIELD public AudioSource aud
  METHOD public void .ctor()
```

### SplineSnapper [public class] base=MonoBehaviour

```text
  FIELD public CurvySpline levelSpline
  METHOD public void .ctor()
```

### StuckDetector [public class] base=MonoBehaviour

```text
  FIELD public bool[] triggers
  FIELD public Narrator narrator
  METHOD public void .ctor()
```

### SwitchOffOnPlay [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### Teleporter [public class] base=MonoBehaviour

```text
  FIELD public Transform targetX
  FIELD public GameObject player
  FIELD public bool shouldTeleport
  FIELD public bool shouldEnable
  FIELD public bool enableTeleport
  FIELD public Transform cursor
  METHOD public void .ctor()
```

### TitleFade [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
  METHOD public void Restart()
```

### ToggleChildren [public class] base=MonoBehaviour

```text
  FIELD public KeyCode Key
  METHOD public void .ctor()
```

### VersionReadout [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### WellDone [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### WillShowCreative [public sealed class] base=MulticastDelegate

```text
  METHOD public void .ctor(object object, IntPtr method)
  METHOD public virtual void Invoke(bool shouldMuteAudio)
  METHOD public virtual IAsyncResult BeginInvoke(bool shouldMuteAudio, AsyncCallback callback, object object)
  METHOD public virtual void EndInvoke(IAsyncResult result)
```

### WillShowMoreGames [public sealed class] base=MulticastDelegate

```text
  METHOD public void .ctor(object object, IntPtr method)
  METHOD public virtual void Invoke()
  METHOD public virtual IAsyncResult BeginInvoke(AsyncCallback callback, object object)
  METHOD public virtual void EndInvoke(IAsyncResult result)
```

### YPbPr [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### BlackfireStudio.Frost [public class] base=MonoBehaviour

```text
  FIELD public Shader shader
  FIELD public Color color
  FIELD public Texture2D diffuseTex
  FIELD public Texture2D bumpTex
  FIELD public Texture2D coverageTex
  FIELD public float transparency
  FIELD public float refraction
  FIELD public float coverage
  FIELD public float smooth
  PROP protected Material material {get}
  METHOD public void .ctor()
```

### DigitalOpus.MB.Core.AtlasPackingResult [public class] base=object

```text
  FIELD public int atlasX
  FIELD public int atlasY
  FIELD public int usedW
  FIELD public int usedH
  FIELD public Rect[] rects
  FIELD public int[] srcImgIdxs
  FIELD public object data
  METHOD public void .ctor()
```

### DigitalOpus.MB.Core.DRect [public struct] base=ValueType

```text
  FIELD public double x
  FIELD public double y
  FIELD public double width
  FIELD public double height
  PROP public Vector2 min {get}
  PROP public Vector2 max {get}
  PROP public Vector2 size {get}
  METHOD public void .ctor(Rect r)
  METHOD public void .ctor(Vector2 o, Vector2 s)
  METHOD public void .ctor(float xx, float yy, float w, float h)
  METHOD public void .ctor(double xx, double yy, double w, double h)
  METHOD public Rect GetRect()
  METHOD public override bool Equals(object obj)
  METHOD public static bool op_Equality(DRect a, DRect b)
  METHOD public static bool op_Inequality(DRect a, DRect b)
  METHOD public override string ToString()
  METHOD public bool Encloses(DRect smallToTestIfFits)
  METHOD public override int GetHashCode()
```

### DigitalOpus.MB.Core.GrouperData [public class] base=object

```text
  FIELD public bool clusterOnLMIndex
  FIELD public bool clusterByLODLevel
  FIELD public Vector3 origin
  FIELD public Vector3 cellSize
  FIELD public int pieNumSegments
  FIELD public Vector3 pieAxis
  FIELD public int height
  FIELD public float maxDistBetweenClusters
  FIELD public bool includeCellsWithOnlyOneRenderer
  METHOD public void .ctor()
```

### DigitalOpus.MB.Core.MB_ObjsToCombineTypes [public enum] base=Enum

```text
  ENUM prefabOnly = 0
  ENUM sceneObjOnly = 1
  ENUM dontCare = 2
```

### DigitalOpus.MB.Core.MB_OutputOptions [public enum] base=Enum

```text
  ENUM bakeIntoPrefab = 0
  ENUM bakeMeshsInPlace = 1
  ENUM bakeTextureAtlasesOnly = 2
  ENUM bakeIntoSceneObject = 3
```

### DigitalOpus.MB.Core.MB_RenderType [public enum] base=Enum

```text
  ENUM meshRenderer = 0
  ENUM skinnedMeshRenderer = 1
```

### DigitalOpus.MB.Core.MB_TGAWriter [public abstract class] base=object

```text
  METHOD public static void Write(Color[] pixels, int width, int height, string path)
  METHOD public static void Write(Color[] pixels, int width, int height, Stream output)
```

### DigitalOpus.MB.Core.MB_Utility [public class] base=object

```text
  METHOD public void .ctor()
  METHOD public static Texture2D createTextureCopy(Texture2D source)
  METHOD public static bool ArrayBIsSubsetOfA(object[] a, object[] b)
  METHOD public static Material[] GetGOMaterials(GameObject go)
  METHOD public static Mesh GetMesh(GameObject go)
  METHOD public static void SetMesh(GameObject go, Mesh m)
  METHOD public static Renderer GetRenderer(GameObject go)
  METHOD public static void DisableRendererInSource(GameObject go)
  METHOD public static bool hasOutOfBoundsUVs(Mesh m, Rect& uvBounds)
  METHOD public static bool hasOutOfBoundsUVs(Mesh m, MeshAnalysisResult& putResultHere, int submeshIndex=-1, int uvChannel=0)
  METHOD public static bool hasOutOfBoundsUVs(Vector2[] uvs, Mesh m, MeshAnalysisResult& putResultHere, int submeshIndex=-1)
  METHOD public static void setSolidColor(Texture2D t, Color c)
  METHOD public static Texture2D resampleTexture(Texture2D source, int newWidth, int newHeight)
  METHOD public static bool AreAllSharedMaterialsDistinct(Material[] sharedMaterials)
  METHOD public static int doSubmeshesShareVertsOrTris(Mesh m, MeshAnalysisResult& mar)
  METHOD public static bool GetBounds(GameObject go, Bounds& b)
  METHOD public static void Destroy(object o)
```

### DigitalOpus.MB.Core.MB2_EditorMethodsInterface [public interface] base=-

```text
  METHOD public virtual abstract void Clear()
  METHOD public virtual abstract void RestoreReadFlagsAndFormats(ProgressUpdateDelegate progressInfo)
  METHOD public virtual abstract void SetReadWriteFlag(Texture2D tx, bool isReadable, bool addToList)
  METHOD public virtual abstract void AddTextureFormat(Texture2D tx, bool isNormalMap)
  METHOD public virtual abstract void SaveAtlasToAssetDatabase(Texture2D atlas, ShaderTextureProperty texPropertyName, int atlasNum, Material resMat)
  METHOD public virtual abstract void SetMaterialTextureProperty(Material target, ShaderTextureProperty texPropName, string texturePath)
  METHOD public virtual abstract void SetNormalMap(Texture2D tx)
  METHOD public virtual abstract bool IsNormalMap(Texture2D tx)
  METHOD public virtual abstract string GetPlatformString()
  METHOD public virtual abstract void SetTextureSize(Texture2D tx, int size)
  METHOD public virtual abstract bool IsCompressed(Texture2D tx)
  METHOD public virtual abstract void CheckBuildSettings(long estimatedAtlasSize)
  METHOD public virtual abstract bool CheckPrefabTypes(MB_ObjsToCombineTypes prefabType, List<GameObject> gos)
  METHOD public virtual abstract bool ValidateSkinnedMeshes(List<GameObject> mom)
  METHOD public virtual abstract void CommitChangesToAssets()
  METHOD public virtual abstract void OnPreTextureBake()
  METHOD public virtual abstract void OnPostTextureBake()
  METHOD public virtual abstract void Destroy(object o)
```

### DigitalOpus.MB.Core.MB2_LightmapOptions [public enum] base=Enum

```text
  ENUM preserve_current_lightmapping = 0
  ENUM ignore_UV2 = 1
  ENUM copy_UV2_unchanged = 2
  ENUM generate_new_UV2_layout = 3
  ENUM copy_UV2_unchanged_to_separate_rects = 4
```

### DigitalOpus.MB.Core.MB2_Log [public class] base=object

```text
  METHOD public void .ctor()
  METHOD public static void Log(MB2_LogLevel l, string msg, MB2_LogLevel currentThreshold)
  METHOD public static string Error(string msg, object[] args)
  METHOD public static string Warn(string msg, object[] args)
  METHOD public static string Info(string msg, object[] args)
  METHOD public static string LogDebug(string msg, object[] args)
  METHOD public static string Trace(string msg, object[] args)
```

### DigitalOpus.MB.Core.MB2_LogLevel [public enum] base=Enum

```text
  ENUM none = 0
  ENUM error = 1
  ENUM warn = 2
  ENUM info = 3
  ENUM debug = 4
  ENUM trace = 5
```

### DigitalOpus.MB.Core.MB2_OutputOptions [public enum] base=Enum

```text
  ENUM bakeIntoSceneObject = 0
  ENUM bakeMeshAssetsInPlace = 1
  ENUM bakeIntoPrefab = 2
```

### DigitalOpus.MB.Core.MB2_PackingAlgorithmEnum [public enum] base=Enum

```text
  ENUM UnitysPackTextures = 0
  ENUM MeshBakerTexturePacker = 1
  ENUM MeshBakerTexturePacker_Fast = 2
```

### DigitalOpus.MB.Core.MB2_TexturePacker [public class] base=object

```text
  FIELD public MB2_LogLevel LOG_LEVEL
  FIELD public int atlasY
  FIELD public bool doPowerOfTwoTextures
  METHOD public void .ctor()
  METHOD public void DrawGizmos()
  METHOD public static int RoundToNearestPositivePowerOfTwo(int x)
  METHOD public static int CeilToNearestPowerOfTwo(int x)
  METHOD public AtlasPackingResult[] GetRects(List<Vector2> imgWidthHeights, int maxDimension, int padding)
  METHOD public AtlasPackingResult[] GetRects(List<Vector2> imgWidthHeights, int maxDimension, int padding, bool doMultiAtlas)
```

### DigitalOpus.MB.Core.MB2_ValidationLevel [public enum] base=Enum

```text
  ENUM none = 0
  ENUM quick = 1
  ENUM robust = 2
```

### DigitalOpus.MB.Core.MB3_AgglomerativeClustering [public class] base=object

```text
  FIELD public List<item_s> items
  FIELD public ClusterNode[] clusters
  FIELD public bool wasCanceled
  METHOD public void .ctor()
  METHOD public bool agglomerate(ProgressUpdateCancelableDelegate progFunc)
  METHOD public int TestRun(List<GameObject> gos)
  METHOD public static void Main()
  METHOD public static T NthSmallestElement(List<T> array, int n)
```

### DigitalOpus.MB.Core.MB3_CopyBoneWeights [public class] base=object

```text
  METHOD public void .ctor()
  METHOD public static void CopyBoneWeightsFromSeamMeshToOtherMeshes(float radius, Mesh seamMesh, Mesh[] targetMeshes)
```

### DigitalOpus.MB.Core.MB3_MeshBakerGrouperCluster [public class] base=MB3_MeshBakerGrouperCore

```text
  FIELD public MB3_AgglomerativeClustering cluster
  FIELD public float _ObjsExtents
  FIELD public float _minDistBetweenClusters
  METHOD public void .ctor(GrouperData data, List<GameObject> gos)
  METHOD public override Dictionary<string,List<Renderer>> FilterIntoGroups(List<GameObject> selection)
  METHOD public void BuildClusters(List<GameObject> gos, ProgressUpdateCancelableDelegate progFunc)
  METHOD public override void DrawGizmos(Bounds sceneObjectBounds)
```

### DigitalOpus.MB.Core.MB3_MeshBakerGrouperCore [public abstract class] base=object

```text
  FIELD public GrouperData d
  METHOD protected void .ctor()
  METHOD public virtual abstract Dictionary<string,List<Renderer>> FilterIntoGroups(List<GameObject> selection)
  METHOD public virtual abstract void DrawGizmos(Bounds sourceObjectBounds)
  METHOD public void DoClustering(MB3_TextureBaker tb, MB3_MeshBakerGrouper grouper)
```

### DigitalOpus.MB.Core.MB3_MeshBakerGrouperGrid [public class] base=MB3_MeshBakerGrouperCore

```text
  METHOD public void .ctor(GrouperData d)
  METHOD public override Dictionary<string,List<Renderer>> FilterIntoGroups(List<GameObject> selection)
  METHOD public override void DrawGizmos(Bounds sourceObjectBounds)
```

### DigitalOpus.MB.Core.MB3_MeshBakerGrouperKMeans [public class] base=MB3_MeshBakerGrouperCore

```text
  FIELD public int numClusters
  FIELD public Vector3[] clusterCenters
  FIELD public float[] clusterSizes
  METHOD public void .ctor(GrouperData data)
  METHOD public override Dictionary<string,List<Renderer>> FilterIntoGroups(List<GameObject> selection)
  METHOD public override void DrawGizmos(Bounds sceneObjectBounds)
```

### DigitalOpus.MB.Core.MB3_MeshBakerGrouperNone [public class] base=MB3_MeshBakerGrouperCore

```text
  METHOD public void .ctor(GrouperData d)
  METHOD public override Dictionary<string,List<Renderer>> FilterIntoGroups(List<GameObject> selection)
  METHOD public override void DrawGizmos(Bounds sourceObjectBounds)
```

### DigitalOpus.MB.Core.MB3_MeshBakerGrouperPie [public class] base=MB3_MeshBakerGrouperCore

```text
  METHOD public void .ctor(GrouperData data)
  METHOD public override Dictionary<string,List<Renderer>> FilterIntoGroups(List<GameObject> selection)
  METHOD public override void DrawGizmos(Bounds sourceObjectBounds)
  METHOD public static void DrawCircle(Vector3 axis, Vector3 center, float radius, int subdiv)
```

### DigitalOpus.MB.Core.MB3_MeshCombiner [public abstract class] base=object

```text
  FIELD protected MB2_LogLevel _LOG_LEVEL
  FIELD protected MB2_ValidationLevel _validationLevel
  FIELD protected string _name
  FIELD protected MB2_TextureBakeResults _textureBakeResults
  FIELD protected GameObject _resultSceneObject
  FIELD protected Renderer _targetRenderer
  FIELD protected MB_RenderType _renderType
  FIELD protected MB2_OutputOptions _outputOption
  FIELD protected MB2_LightmapOptions _lightmapOption
  FIELD protected bool _doNorm
  FIELD protected bool _doTan
  FIELD protected bool _doCol
  FIELD protected bool _doUV
  FIELD protected bool _doUV3
  FIELD protected bool _doUV4
  FIELD protected bool _doBlendShapes
  FIELD protected bool _recenterVertsToBoundsCenter
  FIELD public bool _optimizeAfterBake
  FIELD public float uv2UnwrappingParamsHardAngle
  FIELD public float uv2UnwrappingParamsPackMargin
  FIELD protected bool _usingTemporaryTextureBakeResult
  PROP public bool EVAL_VERSION {get}
  PROP public MB2_LogLevel LOG_LEVEL {get/set}
  PROP public MB2_ValidationLevel validationLevel {get/set}
  PROP public string name {get/set}
  PROP public MB2_TextureBakeResults textureBakeResults {get/set}
  PROP public GameObject resultSceneObject {get/set}
  PROP public Renderer targetRenderer {get/set}
  PROP public MB_RenderType renderType {get/set}
  PROP public MB2_OutputOptions outputOption {get/set}
  PROP public MB2_LightmapOptions lightmapOption {get/set}
  PROP public bool doNorm {get/set}
  PROP public bool doTan {get/set}
  PROP public bool doCol {get/set}
  PROP public bool doUV {get/set}
  PROP public bool doUV1 {get/set}
  PROP public bool doUV3 {get/set}
  PROP public bool doUV4 {get/set}
  PROP public bool doBlendShapes {get/set}
  PROP public bool recenterVertsToBoundsCenter {get/set}
  PROP public bool optimizeAfterBake {get/set}
  METHOD protected void .ctor()
  METHOD public virtual bool doUV2()
  METHOD public virtual abstract int GetLightmapIndex()
  METHOD public virtual abstract void ClearBuffers()
  METHOD public virtual abstract void ClearMesh()
  METHOD public virtual abstract void DestroyMesh()
  METHOD public virtual abstract void DestroyMeshEditor(MB2_EditorMethodsInterface editorMethods)
  METHOD public virtual abstract List<GameObject> GetObjectsInCombined()
  METHOD public virtual abstract int GetNumObjectsInCombined()
  METHOD public virtual abstract int GetNumVerticesFor(GameObject go)
  METHOD public virtual abstract int GetNumVerticesFor(int instanceID)
  METHOD public virtual abstract Dictionary<MBBlendShapeKey,MBBlendShapeValue> BuildSourceBlendShapeToCombinedIndexMap()
  METHOD public virtual void Apply()
  METHOD public virtual abstract void Apply(GenerateUV2Delegate uv2GenerationMethod)
  METHOD public virtual abstract void Apply(bool triangles, bool vertices, bool normals, bool tangents, bool uvs, bool uv2, bool uv3, bool uv4, bool colors, bool bones=False, bool blendShapeFlag=False, GenerateUV2Delegate uv2GenerationMethod=)
  METHOD public virtual abstract void UpdateGameObjects(GameObject[] gos, bool recalcBounds=True, bool updateVertices=True, bool updateNormals=True, bool updateTangents=True, bool updateUV=False, bool updateUV2=False, bool updateUV3=False, bool updateUV4=False, bool updateColors=False, bool updateSkinningInfo=False)
  METHOD public virtual abstract bool AddDeleteGameObjects(GameObject[] gos, GameObject[] deleteGOs, bool disableRendererInSource=True)
  METHOD public virtual abstract bool AddDeleteGameObjectsByID(GameObject[] gos, int[] deleteGOinstanceIDs, bool disableRendererInSource)
  METHOD public virtual abstract bool CombinedMeshContains(GameObject go)
  METHOD public virtual abstract void UpdateSkinnedMeshApproximateBounds()
  METHOD public virtual abstract void UpdateSkinnedMeshApproximateBoundsFromBones()
  METHOD public virtual abstract void CheckIntegrity()
  METHOD public virtual abstract void UpdateSkinnedMeshApproximateBoundsFromBounds()
  METHOD public static void UpdateSkinnedMeshApproximateBoundsFromBonesStatic(Transform[] bs, SkinnedMeshRenderer smr)
  METHOD public static void UpdateSkinnedMeshApproximateBoundsFromBoundsStatic(List<GameObject> objectsInCombined, SkinnedMeshRenderer smr)
  METHOD protected virtual bool _CreateTemporaryTextrueBakeResult(GameObject[] gos, List<Material> matsOnTargetRenderer)
  METHOD public virtual abstract List<Material> GetMaterialsOnTargetRenderer()
```

### DigitalOpus.MB.Core.MB3_MeshCombinerSingle [public class] base=MB3_MeshCombiner

```text
  FIELD protected List<GameObject> objectsInCombinedMesh
  PROP public MB2_TextureBakeResults textureBakeResults {set}
  PROP public MB_RenderType renderType {set}
  PROP public GameObject resultSceneObject {set}
  METHOD public void .ctor()
  METHOD public override int GetNumObjectsInCombined()
  METHOD public override List<GameObject> GetObjectsInCombined()
  METHOD public Mesh GetMesh()
  METHOD public Transform[] GetBones()
  METHOD public override int GetLightmapIndex()
  METHOD public override int GetNumVerticesFor(GameObject go)
  METHOD public override int GetNumVerticesFor(int instanceID)
  METHOD public override Dictionary<MBBlendShapeKey,MBBlendShapeValue> BuildSourceBlendShapeToCombinedIndexMap()
  METHOD public override void UpdateSkinnedMeshApproximateBounds()
  METHOD public override void UpdateSkinnedMeshApproximateBoundsFromBones()
  METHOD public override void UpdateSkinnedMeshApproximateBoundsFromBounds()
  METHOD public override void Apply(GenerateUV2Delegate uv2GenerationMethod)
  METHOD public virtual void ApplyShowHide()
  METHOD public override void Apply(bool triangles, bool vertices, bool normals, bool tangents, bool uvs, bool uv2, bool uv3, bool uv4, bool colors, bool bones=False, bool blendShapesFlag=False, GenerateUV2Delegate uv2GenerationMethod=)
  METHOD public SerializableIntArray[] GetSubmeshTrisWithShowHideApplied()
  METHOD public override void UpdateGameObjects(GameObject[] gos, bool recalcBounds=True, bool updateVertices=True, bool updateNormals=True, bool updateTangents=True, bool updateUV=False, bool updateUV2=False, bool updateUV3=False, bool updateUV4=False, bool updateColors=False, bool updateSkinningInfo=False)
  METHOD public bool ShowHideGameObjects(GameObject[] toShow, GameObject[] toHide)
  METHOD public override bool AddDeleteGameObjects(GameObject[] gos, GameObject[] deleteGOs, bool disableRendererInSource=True)
  METHOD public override bool AddDeleteGameObjectsByID(GameObject[] gos, int[] deleteGOinstanceIDs, bool disableRendererInSource)
  METHOD public override bool CombinedMeshContains(GameObject go)
  METHOD public override void ClearBuffers()
  METHOD public override void ClearMesh()
  METHOD public override void DestroyMesh()
  METHOD public override void DestroyMeshEditor(MB2_EditorMethodsInterface editorMethods)
  METHOD public bool ValidateTargRendererAndMeshAndResultSceneObj()
  METHOD public static void BuildPrefabHierarchy(MB3_MeshCombinerSingle mom, GameObject instantiatedPrefabRoot, Mesh m, bool createNewChild=False, GameObject[] objsToBeAdded=)
  METHOD public void BuildSceneMeshObject(GameObject[] gos=, bool createNewChild=False)
  METHOD public override void CheckIntegrity()
  METHOD public override List<Material> GetMaterialsOnTargetRenderer()
```

### DigitalOpus.MB.Core.MB3_MultiMeshCombiner [public class] base=MB3_MeshCombiner

```text
  FIELD public Dictionary<int,CombinedMesh> obj2MeshCombinerMap
  FIELD public List<CombinedMesh> meshCombiners
  PROP public MB2_LogLevel LOG_LEVEL {get/set}
  PROP public MB2_ValidationLevel validationLevel {get/set}
  PROP public int maxVertsInMesh {get/set}
  METHOD public void .ctor()
  METHOD public override int GetNumObjectsInCombined()
  METHOD public override int GetNumVerticesFor(GameObject go)
  METHOD public override int GetNumVerticesFor(int gameObjectID)
  METHOD public override List<GameObject> GetObjectsInCombined()
  METHOD public override int GetLightmapIndex()
  METHOD public override bool CombinedMeshContains(GameObject go)
  METHOD public override void Apply(GenerateUV2Delegate uv2GenerationMethod)
  METHOD public override void Apply(bool triangles, bool vertices, bool normals, bool tangents, bool uvs, bool uv2, bool uv3, bool uv4, bool colors, bool bones=False, bool blendShapesFlag=False, GenerateUV2Delegate uv2GenerationMethod=)
  METHOD public override void UpdateSkinnedMeshApproximateBounds()
  METHOD public override void UpdateSkinnedMeshApproximateBoundsFromBones()
  METHOD public override void UpdateSkinnedMeshApproximateBoundsFromBounds()
  METHOD public override void UpdateGameObjects(GameObject[] gos, bool recalcBounds=True, bool updateVertices=True, bool updateNormals=True, bool updateTangents=True, bool updateUV=False, bool updateUV2=False, bool updateUV3=False, bool updateUV4=False, bool updateColors=False, bool updateSkinningInfo=False)
  METHOD public override bool AddDeleteGameObjects(GameObject[] gos, GameObject[] deleteGOs, bool disableRendererInSource=True)
  METHOD public override bool AddDeleteGameObjectsByID(GameObject[] gos, int[] deleteGOinstanceIDs, bool disableRendererInSource=True)
  METHOD public override Dictionary<MBBlendShapeKey,MBBlendShapeValue> BuildSourceBlendShapeToCombinedIndexMap()
  METHOD public override void ClearBuffers()
  METHOD public override void ClearMesh()
  METHOD public override void DestroyMesh()
  METHOD public override void DestroyMeshEditor(MB2_EditorMethodsInterface editorMethods)
  METHOD public override List<Material> GetMaterialsOnTargetRenderer()
  METHOD public override void CheckIntegrity()
```

### DigitalOpus.MB.Core.MB3_TextureCombiner [public class] base=object

```text
  FIELD public MB2_LogLevel LOG_LEVEL
  FIELD public static ShaderTextureProperty[] shaderTexPropertyNames
  FIELD protected MB2_TextureBakeResults _textureBakeResults
  FIELD protected int _atlasPadding
  FIELD protected int _maxAtlasSize
  FIELD protected bool _resizePowerOfTwoTextures
  FIELD protected bool _fixOutOfBoundsUVs
  FIELD protected int _maxTilingBakeSize
  FIELD protected bool _saveAtlasesAsAssets
  FIELD protected MB2_PackingAlgorithmEnum _packingAlgorithm
  FIELD protected bool _meshBakerTexturePackerForcePowerOfTwo
  FIELD protected List<ShaderTextureProperty> _customShaderPropNames
  FIELD protected bool _normalizeTexelDensity
  FIELD protected bool _considerNonTextureProperties
  FIELD protected TextureBlender resultMaterialTextureBlender
  FIELD protected TextureBlender[] textureBlenders
  FIELD protected List<Texture2D> _temporaryTextures
  FIELD public static bool _RunCorutineWithoutPauseIsRunning
  PROP public MB2_TextureBakeResults textureBakeResults {get/set}
  PROP public int atlasPadding {get/set}
  PROP public int maxAtlasSize {get/set}
  PROP public bool resizePowerOfTwoTextures {get/set}
  PROP public bool fixOutOfBoundsUVs {get/set}
  PROP public int maxTilingBakeSize {get/set}
  PROP public bool saveAtlasesAsAssets {get/set}
  PROP public MB2_PackingAlgorithmEnum packingAlgorithm {get/set}
  PROP public bool meshBakerTexturePackerForcePowerOfTwo {get/set}
  PROP public List<ShaderTextureProperty> customShaderPropNames {get/set}
  PROP public bool considerNonTextureProperties {get/set}
  METHOD public void .ctor()
  METHOD public static void RunCorutineWithoutPause(IEnumerator cor, int recursionDepth)
  METHOD public bool CombineTexturesIntoAtlases(ProgressUpdateDelegate progressInfo, MB_AtlasesAndRects resultAtlasesAndRects, Material resultMaterial, List<GameObject> objsToMesh, List<Material> allowedMaterialsFilter, MB2_EditorMethodsInterface textureEditorMethods=, List<AtlasPackingResult> packingResults=, bool onlyPackRects=False)
  METHOD public IEnumerator CombineTexturesIntoAtlasesCoroutine(ProgressUpdateDelegate progressInfo, MB_AtlasesAndRects resultAtlasesAndRects, Material resultMaterial, List<GameObject> objsToMesh, List<Material> allowedMaterialsFilter, MB2_EditorMethodsInterface textureEditorMethods=, CombineTexturesIntoAtlasesCoroutineResult coroutineResult=, float maxTimePerFrame=0.01, List<AtlasPackingResult> packingResults=, bool onlyPackRects=False)
  METHOD public Texture2D GetAdjustedForScaleAndOffset2(MeshBakerMaterialTexture source, Vector2 obUVoffset, Vector2 obUVscale)
  METHOD public IEnumerator CopyScaledAndTiledToAtlas(MeshBakerMaterialTexture source, MB_TexSet sourceMaterial, ShaderTextureProperty shaderPropertyName, DRect srcSamplingRect, int targX, int targY, int targW, int targH, bool _fixOutOfBoundsUVs, int maxSize, Color[][] atlasPixels, int atlasWidth, bool isNormalMap, ProgressUpdateDelegate progressInfo=)
  METHOD public Texture2D _createTemporaryTexture(int w, int h, TextureFormat texFormat, bool mipMaps)
  METHOD public void SuggestTreatment(List<GameObject> objsToMesh, Material[] resultMaterials, List<ShaderTextureProperty> _customShaderPropNames)
  METHOD public static Color GetColorIfNoTexture(ShaderTextureProperty texProperty)
```

### DigitalOpus.MB.Core.MB3_UVTransformUtility [public class] base=object

```text
  METHOD public void .ctor()
  METHOD public static void Test()
  METHOD public static float TransformX(DRect r, double x)
  METHOD public static DRect CombineTransforms(DRect& r1, DRect& r2)
  METHOD public static Rect CombineTransforms(Rect& r1, Rect& r2)
  METHOD public static void Canonicalize(DRect& r, double minX, double minY)
  METHOD public static void Canonicalize(Rect& r, float minX, float minY)
  METHOD public static DRect InverseTransform(DRect& t)
  METHOD public static DRect GetEncapsulatingRect(DRect& uvRect1, DRect& uvRect2)
  METHOD public static bool RectContains(DRect& bigRect, DRect& smallToTestIfFits)
  METHOD public static bool RectContains(Rect& bigRect, Rect& smallToTestIfFits)
```

### DigitalOpus.MB.Core.MBVersion [public class] base=object

```text
  METHOD public void .ctor()
  METHOD public static string version()
  METHOD public static int GetMajorVersion()
  METHOD public static int GetMinorVersion()
  METHOD public static bool GetActive(GameObject go)
  METHOD public static void SetActive(GameObject go, bool isActive)
  METHOD public static void SetActiveRecursively(GameObject go, bool isActive)
  METHOD public static object[] FindSceneObjectsOfType(Type t)
  METHOD public static bool IsRunningAndMeshNotReadWriteable(Mesh m)
  METHOD public static Vector2[] GetMeshUV3orUV4(Mesh m, bool get3, MB2_LogLevel LOG_LEVEL)
  METHOD public static void MeshClear(Mesh m, bool t)
  METHOD public static void MeshAssignUV3(Mesh m, Vector2[] uv3s)
  METHOD public static void MeshAssignUV4(Mesh m, Vector2[] uv4s)
  METHOD public static Vector4 GetLightmapTilingOffset(Renderer r)
  METHOD public static Transform[] GetBones(Renderer r)
  METHOD public static void OptimizeMesh(Mesh m)
  METHOD public static int GetBlendShapeFrameCount(Mesh m, int shapeIndex)
  METHOD public static float GetBlendShapeFrameWeight(Mesh m, int shapeIndex, int frameIndex)
  METHOD public static void GetBlendShapeFrameVertices(Mesh m, int shapeIndex, int frameIndex, Vector3[] vs, Vector3[] ns, Vector3[] ts)
  METHOD public static void ClearBlendShapes(Mesh m)
  METHOD public static void AddBlendShapeFrame(Mesh m, string nm, float wt, Vector3[] vs, Vector3[] ns, Vector3[] ts)
```

### DigitalOpus.MB.Core.MBVersionConcrete [public class] base=object

```text
  implements: MBVersionInterface
  METHOD public void .ctor()
  METHOD public virtual string version()
  METHOD public virtual int GetMajorVersion()
  METHOD public virtual int GetMinorVersion()
  METHOD public virtual bool GetActive(GameObject go)
  METHOD public virtual void SetActive(GameObject go, bool isActive)
  METHOD public virtual void SetActiveRecursively(GameObject go, bool isActive)
  METHOD public virtual object[] FindSceneObjectsOfType(Type t)
  METHOD public virtual void OptimizeMesh(Mesh m)
  METHOD public virtual bool IsRunningAndMeshNotReadWriteable(Mesh m)
  METHOD public Vector2[] GetMeshUV1s(Mesh m, MB2_LogLevel LOG_LEVEL)
  METHOD public virtual Vector2[] GetMeshUV3orUV4(Mesh m, bool get3, MB2_LogLevel LOG_LEVEL)
  METHOD public virtual void MeshClear(Mesh m, bool t)
  METHOD public virtual void MeshAssignUV3(Mesh m, Vector2[] uv3s)
  METHOD public virtual void MeshAssignUV4(Mesh m, Vector2[] uv4s)
  METHOD public virtual Vector4 GetLightmapTilingOffset(Renderer r)
  METHOD public virtual Transform[] GetBones(Renderer r)
  METHOD public virtual int GetBlendShapeFrameCount(Mesh m, int shapeIndex)
  METHOD public virtual float GetBlendShapeFrameWeight(Mesh m, int shapeIndex, int frameIndex)
  METHOD public virtual void GetBlendShapeFrameVertices(Mesh m, int shapeIndex, int frameIndex, Vector3[] vs, Vector3[] ns, Vector3[] ts)
  METHOD public virtual void ClearBlendShapes(Mesh m)
  METHOD public virtual void AddBlendShapeFrame(Mesh m, string nm, float wt, Vector3[] vs, Vector3[] ns, Vector3[] ts)
```

### DigitalOpus.MB.Core.MBVersionInterface [public interface] base=-

```text
  METHOD public virtual abstract string version()
  METHOD public virtual abstract int GetMajorVersion()
  METHOD public virtual abstract int GetMinorVersion()
  METHOD public virtual abstract bool GetActive(GameObject go)
  METHOD public virtual abstract void SetActive(GameObject go, bool isActive)
  METHOD public virtual abstract void SetActiveRecursively(GameObject go, bool isActive)
  METHOD public virtual abstract object[] FindSceneObjectsOfType(Type t)
  METHOD public virtual abstract bool IsRunningAndMeshNotReadWriteable(Mesh m)
  METHOD public virtual abstract Vector2[] GetMeshUV3orUV4(Mesh m, bool get3, MB2_LogLevel LOG_LEVEL)
  METHOD public virtual abstract void MeshClear(Mesh m, bool t)
  METHOD public virtual abstract void MeshAssignUV3(Mesh m, Vector2[] uv3s)
  METHOD public virtual abstract void MeshAssignUV4(Mesh m, Vector2[] uv4s)
  METHOD public virtual abstract Vector4 GetLightmapTilingOffset(Renderer r)
  METHOD public virtual abstract Transform[] GetBones(Renderer r)
  METHOD public virtual abstract void OptimizeMesh(Mesh m)
  METHOD public virtual abstract int GetBlendShapeFrameCount(Mesh m, int shapeIndex)
  METHOD public virtual abstract float GetBlendShapeFrameWeight(Mesh m, int shapeIndex, int frameIndex)
  METHOD public virtual abstract void GetBlendShapeFrameVertices(Mesh m, int shapeIndex, int frameIndex, Vector3[] vs, Vector3[] ns, Vector3[] ts)
  METHOD public virtual abstract void ClearBlendShapes(Mesh m)
  METHOD public virtual abstract void AddBlendShapeFrame(Mesh m, string nm, float wt, Vector3[] vs, Vector3[] ns, Vector3[] ts)
```

### DigitalOpus.MB.Core.ObjectLog [public class] base=object

```text
  METHOD public void .ctor(Int16 bufferSize)
  METHOD public void Log(MB2_LogLevel l, string msg, MB2_LogLevel currentThreshold)
  METHOD public void Error(string msg, object[] args)
  METHOD public void Warn(string msg, object[] args)
  METHOD public void Info(string msg, object[] args)
  METHOD public void LogDebug(string msg, object[] args)
  METHOD public void Trace(string msg, object[] args)
  METHOD public string Dump()
```

### DigitalOpus.MB.Core.PriorityQueue`2 [public class] base=object

```text
  implements: ICollection<KeyValuePair<TPriority,TValue>>, IEnumerable<KeyValuePair<TPriority,TValue>>, IEnumerable
  FIELD public List<KeyValuePair<TPriority,TValue>> _baseHeap
  PROP public bool IsEmpty {get}
  PROP public int Count {get}
  PROP public bool IsReadOnly {get}
  METHOD public void .ctor()
  METHOD public void .ctor(int capacity)
  METHOD public void .ctor(int capacity, IComparer<TPriority> comparer)
  METHOD public void .ctor(IComparer<TPriority> comparer)
  METHOD public void .ctor(IEnumerable<KeyValuePair<TPriority,TValue>> data)
  METHOD public void .ctor(IEnumerable<KeyValuePair<TPriority,TValue>> data, IComparer<TPriority> comparer)
  METHOD public static PriorityQueue<TPriority,TValue> MergeQueues(PriorityQueue<TPriority,TValue> pq1, PriorityQueue<TPriority,TValue> pq2)
  METHOD public static PriorityQueue<TPriority,TValue> MergeQueues(PriorityQueue<TPriority,TValue> pq1, PriorityQueue<TPriority,TValue> pq2, IComparer<TPriority> comparer)
  METHOD public void Enqueue(TPriority priority, TValue value)
  METHOD public KeyValuePair<TPriority,TValue> Dequeue()
  METHOD public TValue DequeueValue()
  METHOD public KeyValuePair<TPriority,TValue> Peek()
  METHOD public TValue PeekValue()
  METHOD public virtual void Add(KeyValuePair<TPriority,TValue> item)
  METHOD public virtual void Clear()
  METHOD public virtual bool Contains(KeyValuePair<TPriority,TValue> item)
  METHOD public bool TryFindValue(TPriority item, TValue& foundVersion)
  METHOD public virtual void CopyTo(KeyValuePair<TPriority,TValue>[] array, int arrayIndex)
  METHOD public virtual bool Remove(KeyValuePair<TPriority,TValue> item)
  METHOD public virtual IEnumerator<KeyValuePair<TPriority,TValue>> GetEnumerator()
```

### DigitalOpus.MB.Core.ProgressUpdateCancelableDelegate [public sealed class] base=MulticastDelegate

```text
  METHOD public void .ctor(object object, IntPtr method)
  METHOD public virtual bool Invoke(string msg, float progress)
  METHOD public virtual IAsyncResult BeginInvoke(string msg, float progress, AsyncCallback callback, object object)
  METHOD public virtual bool EndInvoke(IAsyncResult result)
```

### DigitalOpus.MB.Core.ProgressUpdateDelegate [public sealed class] base=MulticastDelegate

```text
  METHOD public void .ctor(object object, IntPtr method)
  METHOD public virtual void Invoke(string msg, float progress)
  METHOD public virtual IAsyncResult BeginInvoke(string msg, float progress, AsyncCallback callback, object object)
  METHOD public virtual void EndInvoke(IAsyncResult result)
```

### DigitalOpus.MB.Core.ShaderTextureProperty [public class] base=object

```text
  FIELD public string name
  FIELD public bool isNormalMap
  METHOD public void .ctor(string n, bool norm)
  METHOD public static string[] GetNames(List<ShaderTextureProperty> props)
```

### DigitalOpus.MB.Core.TextureBlender [public interface] base=-

```text
  METHOD public virtual abstract bool DoesShaderNameMatch(string shaderName)
  METHOD public virtual abstract void OnBeforeTintTexture(Material sourceMat, string shaderTexturePropertyName)
  METHOD public virtual abstract Color OnBlendTexturePixel(string shaderPropertyName, Color pixelColor)
  METHOD public virtual abstract bool NonTexturePropertiesAreEqual(Material a, Material b)
  METHOD public virtual abstract void SetNonTexturePropertyValuesOnResultMaterial(Material resultMaterial)
  METHOD public virtual abstract Color GetColorIfNoTexture(Material m, ShaderTextureProperty texPropertyName)
```

### DigitalOpus.MB.Core.TextureBlenderFallback [public class] base=object

```text
  implements: TextureBlender
  METHOD public void .ctor()
  METHOD public virtual bool DoesShaderNameMatch(string shaderName)
  METHOD public virtual void OnBeforeTintTexture(Material sourceMat, string shaderTexturePropertyName)
  METHOD public virtual Color OnBlendTexturePixel(string shaderPropertyName, Color pixelColor)
  METHOD public virtual bool NonTexturePropertiesAreEqual(Material a, Material b)
  METHOD public virtual void SetNonTexturePropertyValuesOnResultMaterial(Material resultMaterial)
  METHOD public virtual Color GetColorIfNoTexture(Material mat, ShaderTextureProperty texProperty)
  METHOD public static bool _compareColor(Material a, Material b, Color defaultVal, string propertyName)
  METHOD public static bool _compareFloat(Material a, Material b, float defaultVal, string propertyName)
```

### DigitalOpus.MB.Core.TextureBlenderLegacyBumpDiffuse [public class] base=object

```text
  implements: TextureBlender
  METHOD public void .ctor()
  METHOD public virtual bool DoesShaderNameMatch(string shaderName)
  METHOD public virtual void OnBeforeTintTexture(Material sourceMat, string shaderTexturePropertyName)
  METHOD public virtual Color OnBlendTexturePixel(string propertyToDoshaderPropertyName, Color pixelColor)
  METHOD public virtual bool NonTexturePropertiesAreEqual(Material a, Material b)
  METHOD public virtual void SetNonTexturePropertyValuesOnResultMaterial(Material resultMaterial)
  METHOD public virtual Color GetColorIfNoTexture(Material m, ShaderTextureProperty texPropertyName)
```

### DigitalOpus.MB.Core.TextureBlenderLegacyDiffuse [public class] base=object

```text
  implements: TextureBlender
  METHOD public void .ctor()
  METHOD public virtual bool DoesShaderNameMatch(string shaderName)
  METHOD public virtual void OnBeforeTintTexture(Material sourceMat, string shaderTexturePropertyName)
  METHOD public virtual Color OnBlendTexturePixel(string propertyToDoshaderPropertyName, Color pixelColor)
  METHOD public virtual bool NonTexturePropertiesAreEqual(Material a, Material b)
  METHOD public virtual void SetNonTexturePropertyValuesOnResultMaterial(Material resultMaterial)
  METHOD public virtual Color GetColorIfNoTexture(Material m, ShaderTextureProperty texPropertyName)
```

### DigitalOpus.MB.Core.TextureBlenderStandardMetallic [public class] base=object

```text
  implements: TextureBlender
  METHOD public void .ctor()
  METHOD public virtual bool DoesShaderNameMatch(string shaderName)
  METHOD public virtual void OnBeforeTintTexture(Material sourceMat, string shaderTexturePropertyName)
  METHOD public virtual Color OnBlendTexturePixel(string propertyToDoshaderPropertyName, Color pixelColor)
  METHOD public virtual bool NonTexturePropertiesAreEqual(Material a, Material b)
  METHOD public virtual void SetNonTexturePropertyValuesOnResultMaterial(Material resultMaterial)
  METHOD public virtual Color GetColorIfNoTexture(Material mat, ShaderTextureProperty texPropertyName)
```

### DigitalOpus.MB.Core.TextureBlenderStandardSpecular [public class] base=object

```text
  implements: TextureBlender
  METHOD public void .ctor()
  METHOD public virtual bool DoesShaderNameMatch(string shaderName)
  METHOD public virtual void OnBeforeTintTexture(Material sourceMat, string shaderTexturePropertyName)
  METHOD public virtual Color OnBlendTexturePixel(string propertyToDoshaderPropertyName, Color pixelColor)
  METHOD public virtual bool NonTexturePropertiesAreEqual(Material a, Material b)
  METHOD public virtual void SetNonTexturePropertyValuesOnResultMaterial(Material resultMaterial)
  METHOD public virtual Color GetColorIfNoTexture(Material mat, ShaderTextureProperty texPropertyName)
```

### FogVolumePlaydeadTAA.CameraExtension [public abstract class] base=object

```text
  METHOD public static Vector4 GetProjectionExtents(Camera camera)
  METHOD public static Vector4 GetProjectionExtents(Camera camera, float texelOffsetX, float texelOffsetY)
  METHOD public static Vector4 GetProjectionExtents(Camera camera, StereoscopicEye eye)
  METHOD public static Vector4 GetProjectionExtents(Camera camera, StereoscopicEye eye, float texelOffsetX, float texelOffsetY)
  METHOD public static Matrix4x4 GetProjectionMatrix(Camera camera)
  METHOD public static Matrix4x4 GetProjectionMatrix(Camera camera, float texelOffsetX, float texelOffsetY)
```

### FogVolumePlaydeadTAA.EffectBase [public abstract class] base=MonoBehaviour

```text
  METHOD protected void .ctor()
  METHOD public void EnsureArray(T[]& array, int size, T initialValue=)
  METHOD public void EnsureArray(T[]& array, int size0, int size1, T defaultValue=)
  METHOD public void EnsureMaterial(Material& material, Shader shader)
  METHOD public void EnsureDepthTexture(Camera camera)
  METHOD public void EnsureKeyword(Material material, string name, bool enabled)
  METHOD public bool EnsureRenderTarget(RenderTexture& rt, int width, int height, RenderTextureFormat format, FilterMode filterMode, int depthBits=0, int antiAliasing=1)
  METHOD public void ReleaseRenderTarget(RenderTexture& rt)
  METHOD public void DrawFullscreenQuad()
```

### FogVolumePlaydeadTAA.FrustumJitter [public class] base=MonoBehaviour

```text
  FIELD public Pattern pattern
  FIELD public float patternScale
  FIELD public Vector4 activeSample
  FIELD public int activeIndex
  METHOD public void .ctor()
  METHOD public static int AccessLength(Pattern pattern)
  METHOD public Vector2 Sample(Pattern pattern, int index)
```

### FogVolumePlaydeadTAA.Matrix4x4Extension [public abstract class] base=object

```text
  METHOD public static Matrix4x4 GetPerspectiveProjection(float left, float right, float bottom, float top, float near, float far)
  METHOD public static Matrix4x4 GetOrthographicProjection(float left, float right, float bottom, float top, float near, float far)
```

### FogVolumePlaydeadTAA.Vector2Extension [public abstract class] base=object

```text
  METHOD public static float SignedAngle(Vector2 v1, Vector2 v2)
  METHOD public static Vector2 Rotate(Vector2 v, float theta)
```

### FogVolumePlaydeadTAA.Vector3Extension [public abstract class] base=object

```text
  METHOD public static Vector3 WithX(Vector3 v, float x)
  METHOD public static Vector3 WithY(Vector3 v, float y)
  METHOD public static Vector3 WithZ(Vector3 v, float z)
```

### FogVolumePlaydeadTAA.VelocityBuffer [public class] base=EffectBase

```text
  FIELD public Shader velocityShader
  FIELD public bool neighborMaxGen
  FIELD public NeighborMaxSupport neighborMaxSupport
  PROP public RenderTexture activeVelocityBuffer {get}
  PROP public RenderTexture activeVelocityNeighborMax {get}
  METHOD public void .ctor()
  METHOD public void GenerateVelocityBuffer()
```

### FogVolumeRenderPriority.RenderPriority [public class] base=MonoBehaviour

```text
  FIELD public int DrawOrder
  FIELD public bool UpdateRealTime
  METHOD public void .ctor()
```

### FogVolumeUtilities.ExtensionMethods [public abstract class] base=object

```text
  METHOD public static float Remap(float value, float from1, float to1, float from2, float to2)
  METHOD public static bool TimeSnap(int Frames)
  METHOD public static void Swap(T& lhs, T& rhs)
```

### FogVolumeUtilities.int2 [public struct] base=ValueType

```text
  FIELD public int x
  FIELD public int y
  METHOD public void .ctor(int x, int y)
```

### FogVolumeUtilities.Rendering [public class] base=object

```text
  METHOD public void .ctor()
  METHOD public static void EnsureKeyword(Material material, string name, bool enabled)
```

### FogVolumeUtils.FPSCounter.FPSCounter [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### FxProNS.BloomHelper [public class] base=Singleton<BloomHelper>

```text
  implements: IDisposable
  PROP public Material Mat {get}
  METHOD public void .ctor()
  METHOD public void SetParams(BloomHelperParams _p)
  METHOD public void Init()
  METHOD public void RenderBloomTexture(RenderTexture source, RenderTexture dest)
  METHOD public RenderTexture BlurTex(RenderTexture _input, float _spread)
  METHOD public virtual void Dispose()
```

### FxProNS.BloomHelperParams [public class] base=object

```text
  FIELD public EffectsQuality Quality
  FIELD public Color BloomTint
  FIELD public float BloomThreshold
  FIELD public float BloomIntensity
  FIELD public float BloomSoftness
  METHOD public void .ctor()
```

### FxProNS.DOFHelper [public class] base=Singleton<DOFHelper>

```text
  implements: IDisposable
  PROP public Material Mat {get}
  METHOD public void .ctor()
  METHOD public void SetParams(DOFHelperParams p)
  METHOD public void Init(bool searchForNonDepthmapAlphaObjects)
  METHOD public void SetBlurRadius(int radius)
  METHOD public void RenderCOCTexture(RenderTexture src, RenderTexture dest, float blurScale)
  METHOD public void RenderDOFBlur(RenderTexture src, RenderTexture dest, RenderTexture cocTexture)
  METHOD public void RenderEffect(RenderTexture src, RenderTexture dest)
  METHOD public void RenderEffect(RenderTexture src, RenderTexture dest, bool visualizeCOC)
  METHOD public static GameObject[] GetNonDepthmapAlphaObjects()
  METHOD public static string GetFullPath(GameObject obj)
  METHOD public virtual void Dispose()
```

### FxProNS.DOFHelperParams [public class] base=object

```text
  FIELD public bool UseUnityDepthBuffer
  FIELD public bool AutoFocus
  FIELD public LayerMask AutoFocusLayerMask
  FIELD public float AutoFocusSpeed
  FIELD public float FocalLengthMultiplier
  FIELD public float FocalDistMultiplier
  FIELD public float DOFBlurSize
  FIELD public bool BokehEnabled
  FIELD public float DepthCompression
  FIELD public Camera EffectCamera
  FIELD public Transform Target
  FIELD public float BokehThreshold
  FIELD public float BokehGain
  FIELD public float BokehBias
  FIELD public bool DoubleIntensityBlur
  METHOD public void .ctor()
```

### FxProNS.EffectsQuality [public enum] base=Enum

```text
  ENUM High = 0
  ENUM Normal = 1
  ENUM Fast = 2
  ENUM Fastest = 3
```

### FxProNS.RenderTextureManager [public class] base=object

```text
  implements: IDisposable
  PROP public RenderTextureManager Instance {get}
  METHOD public void .ctor()
  METHOD public RenderTexture RequestRenderTexture(int _width, int _height, int _depth, RenderTextureFormat _format)
  METHOD public RenderTexture ReleaseRenderTexture(RenderTexture _tex)
  METHOD public void SafeAssign(RenderTexture& a, RenderTexture b)
  METHOD public void MakeRenderTextureNonAvailable(RenderTexture _tex)
  METHOD public void PrintRenderTextureStats()
  METHOD public void ReleaseAllRenderTextures()
  METHOD public void PrintBalance()
  METHOD public virtual void Dispose()
```

### FxProNS.Singleton`1 [public abstract class] base=object

```text
  PROP public T Instance {get}
  METHOD protected void .ctor()
```

### GOI.GameAPI.MGCBridge [public abstract class] base=object

```text
  PROP public bool HasHookSink {get}
  PROP public bool HasHookValueSink {get}
  METHOD public static void Field(string name, Func<object> getter, Action<object> setter)
  METHOD public static void Method(string name, Func<object[],object> call)
  METHOD public static bool Has(string name)
  METHOD public static object Get(string name)
  METHOD public static T Get(string name)
  METHOD public static bool Set(string name, object value)
  METHOD public static object Call(string name, object[] args)
  METHOD public static T Call(string name, object[] args)
  METHOD public static string GetString(string name)
  METHOD public static bool GetBool(string name)
  METHOD public static float GetFloat(string name)
  METHOD public static void SetHookSink(HookSink sink)
  METHOD public static bool Hook(string site, object target)
  METHOD public static void SetHookValueSink(HookValueSink sink)
  METHOD public static bool HookValue(string site, object target, float& f1)
  METHOD public static bool HookValue(string site, object target, float& f1, float& f2)
  METHOD public static bool HookValue(string site, object target, float& f1, float& f2, float& f3)
```

### GOI.GameAPI.References [public abstract class] base=object

```text
  FIELD public static GameObject Player
  FIELD public static GameObject Canvas
  FIELD public static SettingsManager SettingsManager
  FIELD public static PlayerControl PlayerControl
  FIELD public static Narrator Narrator
  FIELD public static ScreenFader ScreenFader
  FIELD public static Saviour Saviour
  FIELD public static CameraControl CameraControl
  FIELD public static PoseControl PoseControl
  METHOD public static void Initialize()
  METHOD public static void Invalidate()
```

### I2.CoroutineManager [public class] base=MonoBehaviour

```text
  PROP public CoroutineManager pInstance {get}
  METHOD public void .ctor()
  METHOD public static Coroutine Start(IEnumerator coroutine)
```

### I2.Loc.AutoChangeCultureInfo [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
  METHOD public void Start()
```

### I2.Loc.eLanguageDataFlags [public enum] base=Enum

```text
  ENUM DISABLED = 1
  ENUM KEEP_LOADED = 2
  ENUM NOT_LOADED = 4
```

### I2.Loc.eSpreadsheetUpdateMode [public enum] base=Enum

```text
  ENUM None = 0
  ENUM Replace = 1
  ENUM Merge = 2
  ENUM AddNewTerms = 3
```

### I2.Loc.eTermType [public enum] base=Enum

```text
  ENUM Text = 0
  ENUM Font = 1
  ENUM Texture = 2
  ENUM AudioClip = 3
  ENUM GameObject = 4
  ENUM Sprite = 5
  ENUM Material = 6
  ENUM TextMeshPFont = 7
  ENUM Object = 8
```

### I2.Loc.eTransTag_Input [public enum] base=Enum

```text
  ENUM Any = 0
  ENUM PC = 1
  ENUM Touch = 2
```

### I2.Loc.eTransTag_Plural [public enum] base=Enum

```text
  ENUM Any = 0
  ENUM Zero = 1
  ENUM One = 2
  ENUM Many = 3
```

### I2.Loc.EventCallback [public class] base=object

```text
  FIELD public MonoBehaviour Target
  FIELD public string MethodName
  METHOD public void .ctor()
  METHOD public void Execute(object Sender=)
  METHOD public bool HasCallback()
```

### I2.Loc.GoogleLanguages [public abstract class] base=object

```text
  FIELD public static Dictionary<string,LanguageCodeDef> mLanguageDef
  METHOD public static string GetLanguageCode(string Filter, bool ShowWarnings=False)
  METHOD public static List<string> GetLanguagesForDropdown(string Filter, string CodesToExclude)
  METHOD public static string GetClosestLanguage(string Filter)
  METHOD public static string GetFormatedLanguageName(string Language)
  METHOD public static string GetCodedLanguage(string Language, string code)
  METHOD public static void UnPackCodeFromLanguageName(string CodedLanguage, string& Language, string& code)
  METHOD public static string GetGoogleLanguageCode(string InternationalCode)
  METHOD public static List<string> GetAllInternationalCodes()
```

### I2.Loc.GoogleTranslation [public abstract class] base=object

```text
  METHOD public static bool CanTranslate()
  METHOD public static void Translate(string text, string LanguageCodeFrom, string LanguageCodeTo, Action<string> OnTranslationReady)
  METHOD public static WWW GetTranslationWWW(string text, string LanguageCodeFrom, string LanguageCodeTo)
  METHOD public static string ParseTranslationResult(string html, string OriginalText)
  METHOD public static void Translate(List<TranslationRequest> requests, Action<List<TranslationRequest>> OnTranslationReady)
  METHOD public static WWW GetTranslationWWW(List<TranslationRequest> requests)
  METHOD public static string ParseTranslationResult(string html, List<TranslationRequest> requests)
  METHOD public static string UppercaseFirst(string s)
  METHOD public static string TitleCase(string s)
```

### I2.Loc.ILocalizationParamsManager [public interface] base=-

```text
  METHOD public virtual abstract string GetParameterValue(string Param)
```

### I2.Loc.ILocalizeTarget [public abstract class] base=object

```text
  METHOD protected void .ctor()
  METHOD public virtual abstract bool FindTarget(Localize cmp)
  METHOD public virtual abstract void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public virtual abstract void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
  METHOD public virtual abstract ILocalizeTarget Clone(Localize cmp)
  METHOD public virtual abstract string GetName()
  METHOD public virtual abstract bool CanLocalize(Localize cmp)
  METHOD public virtual abstract bool CanUseSecondaryTerm()
  METHOD public virtual abstract bool AllowMainTermToBeRTL()
  METHOD public virtual abstract bool AllowSecondTermToBeRTL()
  METHOD public virtual abstract bool HasTarget(Localize cmp)
```

### I2.Loc.IResourceManager_Bundles [public interface] base=-

```text
  METHOD public virtual abstract T LoadFromBundle(string path)
```

### I2.Loc.LanguageData [public class] base=object

```text
  FIELD public string Name
  FIELD public string Code
  FIELD public byte Flags
  FIELD public bool Compressed
  METHOD public void .ctor()
  METHOD public bool IsEnabled()
  METHOD public bool IsLoaded()
  METHOD public bool CanBeUnloaded()
  METHOD public void SetLoaded(bool loaded)
```

### I2.Loc.LanguageSource [public class] base=MonoBehaviour

```text
  FIELD public string Google_WebServiceURL
  FIELD public string Google_SpreadsheetKey
  FIELD public string Google_SpreadsheetName
  FIELD public string Google_LastUpdatedVersion
  FIELD public eGoogleUpdateFrequency GoogleUpdateFrequency
  FIELD public float GoogleUpdateDelay
  FIELD public static string EmptyCategory
  FIELD public static char[] CategorySeparators
  FIELD public List<TermData> mTerms
  FIELD public List<LanguageData> mLanguages
  FIELD public bool CaseInsensitiveTerms
  FIELD public Dictionary<string,TermData> mDictionary
  FIELD public object[] Assets
  FIELD public bool NeverDestroy
  FIELD public bool UserAgreesToHaveItOnTheScene
  FIELD public bool UserAgreesToHaveItInsideThePluginsFolder
  FIELD public MissingTranslationAction OnMissingTranslation
  FIELD public string mTerm_AppName
  METHOD public void .ctor()
  METHOD public string Export_I2CSV(string Category, char Separator=,)
  METHOD public string Export_CSV(string Category, char Separator=,)
  METHOD public WWW Export_Google_CreateWWWcall(eSpreadsheetUpdateMode UpdateMode=1)
  METHOD public string Import_CSV(string Category, string CSVstring, eSpreadsheetUpdateMode UpdateMode=1, char Separator=,)
  METHOD public string Import_I2CSV(string Category, string I2CSVstring, eSpreadsheetUpdateMode UpdateMode=1)
  METHOD public string Import_CSV(string Category, List<string[]> CSV, eSpreadsheetUpdateMode UpdateMode=1)
  METHOD public static eTermType GetTermType(string type)
  METHOD public static void FreeUnusedLanguages()
  METHOD public void Import_Google_FromCache()
  METHOD public void Import_Google(bool ForceUpdate=False)
  METHOD public WWW Import_Google_CreateWWWcall(bool ForceUpdate=False)
  METHOD public bool HasGoogleSpreadsheet()
  METHOD public string Import_Google_Result(string JsonString, eSpreadsheetUpdateMode UpdateMode, bool saveInPlayerPrefs=False)
  METHOD public List<string> GetCategories(bool OnlyMainCategory=False, List<string> Categories=)
  METHOD public static string GetKeyFromFullTerm(string FullTerm, bool OnlyMainCategory=False)
  METHOD public static string GetCategoryFromFullTerm(string FullTerm, bool OnlyMainCategory=False)
  METHOD public static void DeserializeFullTerm(string FullTerm, string& Key, string& Category, bool OnlyMainCategory=False)
  METHOD public static eInputSpecialization GetCurrentInputType()
  METHOD public void UpdateDictionary(bool force=False)
  METHOD public string GetSourceName()
  METHOD public int GetLanguageIndex(string language, bool AllowDiscartingRegion=True, bool SkipDisabled=True)
  METHOD public int GetLanguageIndexFromCode(string Code, bool exactMatch=True)
  METHOD public static int GetCommonWordInLanguageNames(string Language1, string Language2)
  METHOD public static bool AreTheSameLanguage(string Language1, string Language2)
  METHOD public static string GetLanguageWithoutRegion(string Language)
  METHOD public void AddLanguage(string LanguageName, string LanguageCode)
  METHOD public void RemoveLanguage(string LanguageName)
  METHOD public List<string> GetLanguages(bool skipDisabled=True)
  METHOD public List<string> GetLanguagesCode(bool allowRegions=True, bool skipDisabled=True)
  METHOD public bool IsLanguageEnabled(string Language)
  METHOD public void LoadLanguage(int languageIndex, bool UnloadOtherLanguages)
  METHOD public string GetTranslation(string term)
  METHOD public bool TryGetTranslation(string term, string& Translation, string overrideLanguage=)
  METHOD public TermData AddTerm(string term)
  METHOD public TermData GetTermData(string term, bool allowCategoryMistmatch=False)
  METHOD public bool ContainsTerm(string term)
  METHOD public List<string> GetTermsList(string Category=)
  METHOD public TermData AddTerm(string NewTerm, eTermType termType, bool SaveSource=True)
  METHOD public void RemoveTerm(string term)
  METHOD public static void ValidateFullTerm(string& Term)
  METHOD public bool IsEqualTo(LanguageSource Source)
  METHOD public void ClearAllData()
  METHOD public object FindAsset(string Name)
  METHOD public bool HasAsset(object Obj)
  METHOD public void AddAsset(object Obj)
```

### I2.Loc.LocalizationManager [public abstract class] base=object

```text
  FIELD public static bool IsRight2Left
  FIELD public static List<LanguageSource> Sources
  FIELD public static string[] GlobalSources
  FIELD public static List<ILocalizationParamsManager> ParamManagers
  FIELD public static ILocalizeTarget[] mLocalizeTargets
  PROP public string CurrentLanguage {get/set}
  PROP public string CurrentLanguageCode {get/set}
  PROP public string CurrentRegion {get/set}
  PROP public string CurrentRegionCode {get/set}
  METHOD public static void SetLanguageAndCode(string LanguageName, string LanguageCode, bool RememberLanguage=True, bool Force=False)
  METHOD public static void EnableChangingCultureInfo(bool bEnable)
  METHOD public static string GetTranslation(string Term, bool FixForRTL=True, int maxLineLengthForRTL=0, bool ignoreRTLnumbers=True, bool applyParameters=False, GameObject localParametersRoot=, string overrideLanguage=)
  METHOD public static bool TryGetTranslation(string Term, string& Translation, bool FixForRTL=True, int maxLineLengthForRTL=0, bool ignoreRTLnumbers=True, bool applyParameters=False, GameObject localParametersRoot=, string overrideLanguage=)
  METHOD public static string GetAppName(string languageCode)
  METHOD public static string ApplyRTLfix(string line)
  METHOD public static string ApplyRTLfix(string line, int maxCharacters, bool ignoreNumbers)
  METHOD public static string ApplyRTLfix1(string line, int maxCharacters, bool ignoreNumbers)
  METHOD public static string RemoveNonASCII(string text, bool allowCategory=False)
  METHOD public static string FixRTL_IfNeeded(string text, int maxCharacters=0, bool ignoreNumber=False)
  METHOD public static void LocalizeAll(bool Force=False)
  METHOD public static bool UpdateSources()
  METHOD public static bool IsGlobalSource(string SourceName)
  METHOD public static bool HasLanguage(string Language, bool AllowDiscartingRegion=True, bool Initialize=True, bool SkipDisabled=True)
  METHOD public static string GetSupportedLanguage(string Language)
  METHOD public static string GetLanguageCode(string Language)
  METHOD public static string GetLanguageFromCode(string Code, bool exactMatch=True)
  METHOD public static List<string> GetAllLanguages(bool SkipDisabled=True)
  METHOD public static List<string> GetAllLanguagesCode(bool allowRegions=True, bool SkipDisabled=True)
  METHOD public static bool IsLanguageEnabled(string Language)
  METHOD public static List<string> GetCategories()
  METHOD public static List<string> GetTermsList(string Category=)
  METHOD public static TermData GetTermData(string term)
  METHOD public static LanguageSource GetSourceContaining(string term, bool fallbackToFirst=True)
  METHOD public static object FindAsset(string value)
  METHOD public static string GetVersion()
  METHOD public static int GetRequiredWebServiceVersion()
  METHOD public static string GetWebServiceURL(LanguageSource source=)
  METHOD public static void RegisterTarget(ILocalizeTarget obj)
  METHOD public static bool IsRTL(string Code)
  METHOD public static bool IsPlaying()
```

### I2.Loc.LocalizationParamsManager [public class] base=MonoBehaviour

```text
  implements: ILocalizationParamsManager
  FIELD public List<ParamValue> _Params
  METHOD public void .ctor()
  METHOD public virtual string GetParameterValue(string ParamName)
  METHOD public void SetParameterValue(string ParamName, string ParamValue, bool localize=True)
  METHOD public void OnLocalize()
```

### I2.Loc.LocalizationReader [public class] base=object

```text
  METHOD public void .ctor()
  METHOD public static Dictionary<string,string> ReadTextAsset(TextAsset asset)
  METHOD public static bool TextAsset_ReadLine(string line, string& key, string& value, string& category, string& comment, string& termType)
  METHOD public static string ReadCSVfile(string Path, Encoding encoding)
  METHOD public static List<string[]> ReadCSV(string Text, char Separator=,)
  METHOD public static List<string[]> ReadI2CSV(string Text)
  METHOD public static void ValidateFullTerm(string& Term)
  METHOD public static string EncodeString(string str)
  METHOD public static string DecodeString(string str)
```

### I2.Loc.Localize [public class] base=MonoBehaviour

```text
  FIELD public string mTerm
  FIELD public string mTermSecondary
  FIELD public string FinalTerm
  FIELD public string FinalSecondaryTerm
  FIELD public TermModification PrimaryTermModifier
  FIELD public TermModification SecondaryTermModifier
  FIELD public string TermPrefix
  FIELD public string TermSuffix
  FIELD public bool LocalizeOnAwake
  FIELD public object mTarget
  FIELD public bool IgnoreRTL
  FIELD public int MaxCharactersInRTL
  FIELD public bool IgnoreNumbersInRTL
  FIELD public bool CorrectAlignmentForRTL
  FIELD public object[] TranslatedObjects
  FIELD public EventCallback LocalizeCallBack
  FIELD public static string MainTranslation
  FIELD public static string SecondaryTranslation
  FIELD public static string CallBackTerm
  FIELD public static string CallBackSecondaryTerm
  FIELD public static Localize CurrentLocalizeComponent
  FIELD public bool AlwaysForceLocalize
  FIELD public bool mGUI_ShowReferences
  FIELD public bool mGUI_ShowTems
  FIELD public bool mGUI_ShowCallback
  FIELD public ILocalizeTarget mLocalizeTarget
  PROP public string Term {get/set}
  PROP public string SecondaryTerm {get/set}
  METHOD public void .ctor()
  METHOD public void OnLocalize(bool Force=False)
  METHOD public bool FindTarget()
  METHOD public void GetFinalTerms(string& primaryTerm, string& secondaryTerm)
  METHOD public string GetMainTargetsText()
  METHOD public void SetFinalTerms(string Main, string Secondary, string& primaryTerm, string& secondaryTerm, bool RemoveNonASCII)
  METHOD public void SetTerm(string primary)
  METHOD public void SetTerm(string primary, string secondary)
  METHOD public T FindTranslatedObject(string value)
  METHOD public bool HasTranslatedObject(object Obj)
  METHOD public void AddTranslatedObject(object Obj)
  METHOD public void SetGlobalLanguage(string Language)
```

### I2.Loc.LocalizeDropdown [public class] base=MonoBehaviour

```text
  FIELD public List<string> _Terms
  METHOD public void .ctor()
  METHOD public void Start()
  METHOD public void OnDestroy()
  METHOD public void OnLocalize()
  METHOD public void UpdateLocalization()
```

### I2.Loc.LocalizedString [public struct] base=ValueType

```text
  FIELD public string mTerm
  FIELD public bool mRTL_IgnoreArabicFix
  FIELD public int mRTL_MaxLineLength
  FIELD public bool mRTL_ConvertNumbers
  METHOD public static string op_Implicit(LocalizedString s)
  METHOD public static LocalizedString op_Implicit(string term)
  METHOD public override string ToString()
```

### I2.Loc.LocalizeTarget_TextMeshPro_TMPLabel [public class] base=LocalizeTarget<TextMeshPro>

```text
  FIELD public TextAlignmentOptions mAlignment_RTL
  FIELD public TextAlignmentOptions mAlignment_LTR
  FIELD public bool mAlignmentWasRTL
  FIELD public bool mInitializeAlignment
  METHOD public void .ctor()
  METHOD public override string GetName()
  METHOD public override bool CanUseSecondaryTerm()
  METHOD public override bool AllowMainTermToBeRTL()
  METHOD public override bool AllowSecondTermToBeRTL()
  METHOD public override void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public override void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
```

### I2.Loc.LocalizeTarget_TextMeshPro_UGUI [public class] base=LocalizeTarget<TextMeshProUGUI>

```text
  FIELD public TextAlignmentOptions mAlignment_RTL
  FIELD public TextAlignmentOptions mAlignment_LTR
  FIELD public bool mAlignmentWasRTL
  FIELD public bool mInitializeAlignment
  METHOD public void .ctor()
  METHOD public override string GetName()
  METHOD public override bool CanUseSecondaryTerm()
  METHOD public override bool AllowMainTermToBeRTL()
  METHOD public override bool AllowSecondTermToBeRTL()
  METHOD public override void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public override void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
```

### I2.Loc.LocalizeTarget_UnityStd_AudioSource [public class] base=LocalizeTarget<AudioSource>

```text
  METHOD public void .ctor()
  METHOD public override string GetName()
  METHOD public override bool CanUseSecondaryTerm()
  METHOD public override bool AllowMainTermToBeRTL()
  METHOD public override bool AllowSecondTermToBeRTL()
  METHOD public override void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public override void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
```

### I2.Loc.LocalizeTarget_UnityStd_GUIText [public class] base=LocalizeTarget<GUIText>

```text
  FIELD public TextAlignment mAlignment_RTL
  FIELD public TextAlignment mAlignment_LTR
  FIELD public bool mAlignmentWasRTL
  FIELD public bool mInitializeAlignment
  METHOD public void .ctor()
  METHOD public override string GetName()
  METHOD public override bool CanUseSecondaryTerm()
  METHOD public override bool AllowMainTermToBeRTL()
  METHOD public override bool AllowSecondTermToBeRTL()
  METHOD public override void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public override void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
```

### I2.Loc.LocalizeTarget_UnityStd_Prefab [public class] base=LocalizeTarget<GameObject>

```text
  METHOD public void .ctor()
  METHOD public override string GetName()
  METHOD public override bool CanUseSecondaryTerm()
  METHOD public override bool AllowMainTermToBeRTL()
  METHOD public override bool AllowSecondTermToBeRTL()
  METHOD public override void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public override void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
  METHOD public override bool CanLocalize(Localize cmp)
```

### I2.Loc.LocalizeTarget_UnityStd_SpriteRenderer [public class] base=LocalizeTarget<SpriteRenderer>

```text
  METHOD public void .ctor()
  METHOD public override string GetName()
  METHOD public override bool CanUseSecondaryTerm()
  METHOD public override bool AllowMainTermToBeRTL()
  METHOD public override bool AllowSecondTermToBeRTL()
  METHOD public override void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public override void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
```

### I2.Loc.LocalizeTarget_UnityStd_TextMesh [public class] base=LocalizeTarget<TextMesh>

```text
  FIELD public TextAlignment mAlignment_RTL
  FIELD public TextAlignment mAlignment_LTR
  FIELD public bool mAlignmentWasRTL
  FIELD public bool mInitializeAlignment
  METHOD public void .ctor()
  METHOD public override string GetName()
  METHOD public override bool CanUseSecondaryTerm()
  METHOD public override bool AllowMainTermToBeRTL()
  METHOD public override bool AllowSecondTermToBeRTL()
  METHOD public override void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public override void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
```

### I2.Loc.LocalizeTarget_UnityStd_Texture [public class] base=LocalizeTarget<GUITexture>

```text
  METHOD public void .ctor()
  METHOD public override string GetName()
  METHOD public override bool CanUseSecondaryTerm()
  METHOD public override bool AllowMainTermToBeRTL()
  METHOD public override bool AllowSecondTermToBeRTL()
  METHOD public override void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public override void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
```

### I2.Loc.LocalizeTarget_UnityUI_Image [public class] base=LocalizeTarget<Image>

```text
  METHOD public void .ctor()
  METHOD public override string GetName()
  METHOD public override bool CanUseSecondaryTerm()
  METHOD public override bool AllowMainTermToBeRTL()
  METHOD public override bool AllowSecondTermToBeRTL()
  METHOD public override void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public override void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
```

### I2.Loc.LocalizeTarget_UnityUI_RawImage [public class] base=LocalizeTarget<RawImage>

```text
  METHOD public void .ctor()
  METHOD public override string GetName()
  METHOD public override bool CanUseSecondaryTerm()
  METHOD public override bool AllowMainTermToBeRTL()
  METHOD public override bool AllowSecondTermToBeRTL()
  METHOD public override void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public override void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
```

### I2.Loc.LocalizeTarget_UnityUI_Text [public class] base=LocalizeTarget<Text>

```text
  METHOD public void .ctor()
  METHOD public override string GetName()
  METHOD public override bool CanUseSecondaryTerm()
  METHOD public override bool AllowMainTermToBeRTL()
  METHOD public override bool AllowSecondTermToBeRTL()
  METHOD public override void GetFinalTerms(Localize cmp, string Main, string Secondary, string& primaryTerm, string& secondaryTerm)
  METHOD public override void DoLocalize(Localize cmp, string mainTranslation, string secondaryTranslation)
```

### I2.Loc.LocalizeTarget`1 [public abstract class] base=ILocalizeTarget

```text
  METHOD protected void .ctor()
  METHOD public override bool CanLocalize(Localize cmp)
  METHOD public override bool FindTarget(Localize cmp)
  METHOD public T GetTarget(Localize cmp)
  METHOD public override bool HasTarget(Localize cmp)
  METHOD public override ILocalizeTarget Clone(Localize cmp)
  METHOD public static H FindInParents(Transform tr)
```

### I2.Loc.RegisterGlobalParameters [public class] base=MonoBehaviour

```text
  implements: ILocalizationParamsManager
  METHOD public void .ctor()
  METHOD public virtual void OnEnable()
  METHOD public virtual void OnDisable()
  METHOD public virtual string GetParameterValue(string ParamName)
```

### I2.Loc.ResourceManager [public class] base=MonoBehaviour

```text
  FIELD public List<IResourceManager_Bundles> mBundleManagers
  FIELD public object[] Assets
  PROP public ResourceManager pInstance {get}
  METHOD public void .ctor()
  METHOD public static void MyOnLevelWasLoaded(Scene scene, LoadSceneMode mode)
  METHOD public T GetAsset(string Name)
  METHOD public bool HasAsset(object Obj)
  METHOD public T LoadFromResources(string Path)
  METHOD public T LoadFromBundle(string path)
  METHOD public void CleanResourceCache()
```

### I2.Loc.ScriptLocalization [public abstract class] base=object

```text
  PROP public string CONTINUE_GAME {get}
  PROP public string CLEAR_TIME {get}
  PROP public string START_NEW_GAME {get}
  PROP public string LOADING {get}
  PROP public string QUALITY_WORST {get}
  PROP public string QUALITY_MEDIOCRE {get}
  PROP public string QUALITY_GREAT {get}
  PROP public string QUALITY_GOOD {get}
  PROP public string QUALITY_EXTREME {get}
  PROP public string QUALITY_BAD {get}
  PROP public string DIALOG_01 {get}
  PROP public string DIALOG_02 {get}
  PROP public string DIALOG_03 {get}
  PROP public string DIALOG_04 {get}
  PROP public string DIALOG_05 {get}
  PROP public string DIALOG_06 {get}
  PROP public string DIALOG_07 {get}
  PROP public string DIALOG_08 {get}
  PROP public string DIALOG_09 {get}
  PROP public string DIALOG_11 {get}
  PROP public string DIALOG_12 {get}
  PROP public string DIALOG_13 {get}
  PROP public string DIALOG_14 {get}
  PROP public string DIALOG_15 {get}
  PROP public string DIALOG_16 {get}
  PROP public string DIALOG_17 {get}
  PROP public string DIALOG_18 {get}
  PROP public string DIALOG_19 {get}
  PROP public string DIALOG_20 {get}
  PROP public string DIALOG_21 {get}
  PROP public string DIALOG_22 {get}
  PROP public string DIALOG_23 {get}
  PROP public string DIALOG_MOUSE_CLICKED {get}
  PROP public string OBSERVATION_59 {get}
  PROP public string OBSERVATION_58 {get}
  PROP public string OBSERVATION_57 {get}
  PROP public string OBSERVATION_56 {get}
  PROP public string OBSERVATION_55 {get}
  PROP public string OBSERVATION_54 {get}
  PROP public string OBSERVATION_53 {get}
  PROP public string OBSERVATION_52 {get}
  PROP public string OBSERVATION_51 {get}
  PROP public string OBSERVATION_49 {get}
  PROP public string OBSERVATION_48 {get}
  PROP public string OBSERVATION_42 {get}
  PROP public string OBSERVATION_45 {get}
  PROP public string OBSERVATION_40 {get}
  PROP public string OBSERVATION_39 {get}
  PROP public string OBSERVATION_38 {get}
  PROP public string OBSERVATION_36 {get}
  PROP public string OBSERVATION_35 {get}
  PROP public string OBSERVATION_33 {get}
  PROP public string OBSERVATION_34 {get}
  PROP public string OBSERVATION_31 {get}
  PROP public string OBSERVATION_30 {get}
  PROP public string OBSERVATION_27 {get}
  PROP public string OBSERVATION_24 {get}
  PROP public string OBSERVATION_23 {get}
  PROP public string OBSERVATION_22 {get}
  PROP public string OBSERVATION_21 {get}
  PROP public string OBSERVATION_20 {get}
  PROP public string OBSERVATION_19 {get}
  PROP public string OBSERVATION_18 {get}
  PROP public string OBSERVATION_17 {get}
  PROP public string OBSERVATION_16 {get}
  PROP public string OBSERVATION_15 {get}
  PROP public string OBSERVATION_13 {get}
  PROP public string OBSERVATION_12 {get}
  PROP public string OBSERVATION_11 {get}
  PROP public string OBSERVATION_10 {get}
  PROP public string OBSERVATION_09 {get}
  PROP public string OBSERVATION_08 {get}
  PROP public string OBSERVATION_07 {get}
  PROP public string OBSERVATION_06 {get}
  PROP public string OBSERVATION_05 {get}
  PROP public string OBSERVATION_04 {get}
  PROP public string OBSERVATION_03 {get}
  PROP public string CONDOLENCE_46 {get}
  PROP public string CONDOLENCE_45 {get}
  PROP public string CONDOLENCE_44 {get}
  PROP public string CONDOLENCE_43 {get}
  PROP public string CONDOLENCE_42 {get}
  PROP public string CONDOLENCE_41 {get}
  PROP public string CONDOLENCE_40 {get}
  PROP public string CONDOLENCE_39 {get}
  PROP public string CONDOLENCE_38 {get}
  PROP public string CONDOLENCE_37 {get}
  PROP public string CONDOLENCE_36 {get}
  PROP public string CONDOLENCE_35 {get}
  PROP public string CONDOLENCE_34 {get}
  PROP public string CONDOLENCE_33 {get}
  PROP public string CONDOLENCE_32 {get}
  PROP public string CONDOLENCE_31 {get}
  PROP public string CONDOLENCE_30 {get}
  PROP public string CONDOLENCE_29 {get}
  PROP public string CONDOLENCE_28 {get}
  PROP public string CONDOLENCE_27 {get}
  PROP public string CONDOLENCE_26 {get}
  PROP public string CONDOLENCE_25 {get}
  PROP public string CONDOLENCE_24 {get}
  PROP public string CONDOLENCE_23 {get}
  PROP public string CONDOLENCE_22 {get}
  PROP public string CONDOLENCE_21 {get}
  PROP public string CONDOLENCE_20 {get}
  PROP public string CONDOLENCE_19 {get}
  PROP public string CONDOLENCE_18 {get}
  PROP public string CONDOLENCE_17 {get}
  PROP public string CONDOLENCE_16 {get}
  PROP public string CONDOLENCE_15 {get}
  PROP public string CONDOLENCE_14 {get}
  PROP public string CONDOLENCE_13 {get}
  PROP public string CONDOLENCE_12 {get}
  PROP public string CONDOLENCE_11 {get}
  PROP public string CONDOLENCE_10 {get}
  PROP public string CONDOLENCE_09 {get}
  PROP public string CONDOLENCE_08 {get}
  PROP public string CONDOLENCE_07 {get}
  PROP public string CONDOLENCE_06 {get}
  PROP public string CONDOLENCE_05 {get}
  PROP public string CONDOLENCE_04 {get}
  PROP public string CONDOLENCE_03 {get}
  PROP public string CONDOLENCE_00 {get}
  PROP public string CONDOLENCE_01 {get}
  PROP public string CONDOLENCE_02 {get}
  PROP public string DIALOG_STUCK_ANTENNA {get}
  PROP public string YES {get}
  PROP public string DIALOG_10 {get}
  METHOD public static string Get(string Term, bool FixForRTL=True, int maxLineLengthForRTL=0, bool ignoreRTLnumbers=True, bool applyParameters=False, GameObject localParametersRoot=, string overrideLanguage=)
```

### I2.Loc.SetLanguage [public class] base=MonoBehaviour

```text
  FIELD public string _Language
  METHOD public void .ctor()
  METHOD public void ApplyLanguage()
```

### I2.Loc.SetLanguageDropdown [public class] base=MonoBehaviour

```text
  METHOD public void .ctor()
```

### I2.Loc.StringObfucator [public class] base=object

```text
  FIELD public static char[] StringObfuscatorPassword
  METHOD public void .ctor()
  METHOD public static string Encode(string NormalString)
  METHOD public static string Decode(string ObfucatedString)
```

### I2.Loc.TermData [public class] base=object

```text
  FIELD public string Term
  FIELD public eTermType TermType
  FIELD public string Description
  FIELD public string[] Languages
  FIELD public string[] Languages_Touch
  FIELD public byte[] Flags
  METHOD public void .ctor()
  METHOD public string GetTranslation(int idx, eTransTag_Input input=0, eTransTag_Plural plural=0)
  METHOD public bool IsAutoTranslated(int idx, bool IsTouch)
  METHOD public bool HasTouchTranslations()
  METHOD public void Validate()
  METHOD public static bool IsTouchType()
  METHOD public bool IsTerm(string name, bool allowCategoryMistmatch)
```

### I2.Loc.TermsPopup [public class] base=PropertyAttribute

```text
  PROP public string Filter {get/set}
  METHOD public void .ctor(string filter=)
```

### I2.Loc.TranslationFlag [public enum] base=Enum

```text
  ENUM AutoTranslated_Normal = 1
  ENUM AutoTranslated_Touch = 2
  ENUM AutoTranslated_All = 255
```

### I2.Loc.TranslationRequest [public struct] base=ValueType

```text
  FIELD public string Term
  FIELD public string Text
  FIELD public string LanguageCode
  FIELD public string[] TargetLanguagesCode
  FIELD public string[] Results
```

### I2.Loc.SimpleJSON.JSON [public abstract class] base=object

```text
  METHOD public static JSONNode Parse(string aJSON)
```

### I2.Loc.SimpleJSON.JSONArray [public class] base=JSONNode

```text
  implements: IEnumerable
  PROP public JSONNode Item {get/set}
  PROP public JSONNode Item {get/set}
  PROP public int Count {get}
  PROP public IEnumerable<JSONNode> Childs {get}
  METHOD public void .ctor()
  METHOD public override void Add(string aKey, JSONNode aItem)
  METHOD public override JSONNode Remove(int aIndex)
  METHOD public override JSONNode Remove(JSONNode aNode)
  METHOD public virtual IEnumerator GetEnumerator()
  METHOD public override string ToString()
  METHOD public override string ToString(string aPrefix)
  METHOD public override void Serialize(BinaryWriter aWriter)
```

### I2.Loc.SimpleJSON.JSONBinaryTag [public enum] base=Enum

```text
  ENUM Array = 1
  ENUM Class = 2
  ENUM Value = 3
  ENUM IntValue = 4
  ENUM DoubleValue = 5
  ENUM BoolValue = 6
  ENUM FloatValue = 7
```

### I2.Loc.SimpleJSON.JSONClass [public class] base=JSONNode

```text
  implements: IEnumerable
  PROP public JSONNode Item {get/set}
  PROP public JSONNode Item {get/set}
  PROP public int Count {get}
  PROP public IEnumerable<JSONNode> Childs {get}
  METHOD public void .ctor()
  METHOD public override void Add(string aKey, JSONNode aItem)
  METHOD public override JSONNode Remove(string aKey)
  METHOD public override JSONNode Remove(int aIndex)
  METHOD public override JSONNode Remove(JSONNode aNode)
  METHOD public virtual IEnumerator GetEnumerator()
  METHOD public override string ToString()
  METHOD public override string ToString(string aPrefix)
  METHOD public override void Serialize(BinaryWriter aWriter)
```

### I2.Loc.SimpleJSON.JSONData [public class] base=JSONNode

```text
  PROP public string Value {get/set}
  METHOD public void .ctor(string aData)
  METHOD public void .ctor(float aData)
  METHOD public void .ctor(double aData)
  METHOD public void .ctor(bool aData)
  METHOD public void .ctor(int aData)
  METHOD public override string ToString()
  METHOD public override string ToString(string aPrefix)
  METHOD public override void Serialize(BinaryWriter aWriter)
```

### I2.Loc.SimpleJSON.JSONLazyCreator [internal class] base=JSONNode

```text
  PROP public JSONNode Item {get/set}
  PROP public JSONNode Item {get/set}
  PROP public int AsInt {get/set}
  PROP public float AsFloat {get/set}
  PROP public double AsDouble {get/set}
  PROP public bool AsBool {get/set}
  PROP public JSONArray AsArray {get}
  PROP public JSONClass AsObject {get}
  METHOD public void .ctor(JSONNode aNode)
  METHOD public void .ctor(JSONNode aNode, string aKey)
  METHOD public override void Add(JSONNode aItem)
  METHOD public override void Add(string aKey, JSONNode aItem)
  METHOD public static bool op_Equality(JSONLazyCreator a, object b)
  METHOD public static bool op_Inequality(JSONLazyCreator a, object b)
  METHOD public override bool Equals(object obj)
  METHOD public override int GetHashCode()
  METHOD public override string ToString()
  METHOD public override string ToString(string aPrefix)
```

### I2.Loc.SimpleJSON.JSONNode [public class] base=object

```text
  PROP public JSONNode Item {get/set}
  PROP public JSONNode Item {get/set}
  PROP public string Value {get/set}
  PROP public int Count {get}
  PROP public IEnumerable<JSONNode> Childs {get}
  PROP public IEnumerable<JSONNode> DeepChilds {get}
  PROP public int AsInt {get/set}
  PROP public float AsFloat {get/set}
  PROP public double AsDouble {get/set}
  PROP public bool AsBool {get/set}
  PROP public JSONArray AsArray {get}
  PROP public JSONClass AsObject {get}
  METHOD public void .ctor()
  METHOD public virtual void Add(string aKey, JSONNode aItem)
  METHOD public virtual void Add(JSONNode aItem)
  METHOD public virtual JSONNode Remove(string aKey)
  METHOD public virtual JSONNode Remove(int aIndex)
  METHOD public virtual JSONNode Remove(JSONNode aNode)
  METHOD public override string ToString()
  METHOD public virtual string ToString(string aPrefix)
  METHOD public static JSONNode op_Implicit(string s)
  METHOD public static string op_Implicit(JSONNode d)
  METHOD public static bool op_Equality(JSONNode a, object b)
  METHOD public static bool op_Inequality(JSONNode a, object b)
  METHOD public override bool Equals(object obj)
  METHOD public override int GetHashCode()
  METHOD public static JSONNode Parse(string aJSON)
  METHOD public virtual void Serialize(BinaryWriter aWriter)
  METHOD public void SaveToStream(Stream aData)
  METHOD public void SaveToCompressedStream(Stream aData)
  METHOD public void SaveToCompressedFile(string aFileName)
  METHOD public string SaveToCompressedBase64()
  METHOD public void SaveToFile(string aFileName)
  METHOD public string SaveToBase64()
  METHOD public static JSONNode Deserialize(BinaryReader aReader)
  METHOD public static JSONNode LoadFromCompressedFile(string aFileName)
  METHOD public static JSONNode LoadFromCompressedStream(Stream aData)
  METHOD public static JSONNode LoadFromCompressedBase64(string aBase64)
  METHOD public static JSONNode LoadFromStream(Stream aData)
  METHOD public static JSONNode LoadFromFile(string aFileName)
  METHOD public static JSONNode LoadFromBase64(string aBase64)
```

### MGC.UI.MGCScriptShell [public class] base=MonoBehaviour

```text
  FIELD public string _scriptType
  FIELD public string _scriptData
  FIELD public bool _bound
  METHOD public void .ctor()
```

### Noodle.AndroidNativePopup [public abstract class] base=object

```text
  METHOD public static void Show(string title, string message, string buttonText, Action onClose)
  METHOD public static void Show(string title, string message, string positiveButtonText, string negativeButtonText, Action<Nullable<bool>> onClose)
```

### Noodle.DialogInterfaceOnClickListener [internal class] base=AndroidJavaProxy

```text
  FIELD public Action Callback
  METHOD public void .ctor(Action callback)
  METHOD public void onClick(AndroidJavaObject dialog, int which)
```

### Noodle.DialogInterfaceOnDismissListener [internal class] base=AndroidJavaProxy

```text
  FIELD public Action Callback
  METHOD public void .ctor(Action callback)
  METHOD public void onDismiss(AndroidJavaObject dialog)
```

### Noodle.GooglePlayLicenseVerifier [public abstract class] base=object

```text
  FIELD public static string m_ResponseCode_Received
  FIELD public static string m_PackageName_Received
  FIELD public static string m_LicensingURL_Received
  PROP public LicenseStates LicenseState {get/set}
  PROP public bool didLogInitFail {get/set}
  METHOD public static IEnumerator CheckLicense(string publicKeyModulus, string publicKeyExponent)
  METHOD public static void FollowLastLicensingUrl()
```

### Noodle.NoodleAntiPiracy [public class] base=MonoBehaviour

```text
  FIELD public bool DebugMode
  FIELD public bool VerifyGooglePlayLicense
  FIELD public bool VerifyAndroidPackageId
  FIELD public bool ShowPopupIfFailed
  FIELD public string AndroidPackageId
  FIELD public string GoogleLicenseKeyModulus
  FIELD public string GoogleLicenseKeyExponent
  METHOD public void .ctor()
```

### Noodle.NoodleBackButtonHandler [public class] base=MonoBehaviour

```text
  PROP public SettingsManager SettingsManager {get}
  PROP public bool IsPaused {get}
  METHOD public void .ctor()
  METHOD public static SettingsManager FindSettingsManager()
  METHOD public static void Pause()
  METHOD public static void Unpause()
```

### Noodle.NoodleManager [public class] base=MonoBehaviour

```text
  FIELD public string androidIdentifier
  FIELD public bool flurryLogging
  PROP public NoodleManager Instance {get/set}
  METHOD public void .ctor()
  METHOD public static int GetAndroidApiVersion()
  METHOD public void SubmitNoodleEvent(string eventIdentifier)
  METHOD public void SubmitNoodleEvent(string eventIdentifier, Dictionary<string,string> parameters)
```

### Noodle.NoodleNewsManager [public class] base=NoodleSingleton<NoodleNewsManager>

```text
  FIELD public bool DebugMode
  FIELD public bool ShowCreatives
  METHOD public void .ctor()
  METHOD protected override void Awake()
  METHOD public void ShowMoreGames()
```

### Noodle.NoodleSingleton`1 [public class] base=MonoBehaviour

```text
  PROP public T Instance {get}
  PROP protected bool IsValidSingleton {get}
  METHOD public void .ctor()
  METHOD protected virtual void Awake()
```

### TapticPlugin.ImpactFeedback [public enum] base=Enum

```text
  ENUM Light = 0
  ENUM Midium = 1
  ENUM Heavy = 2
```

### TapticPlugin.NotificationFeedback [public enum] base=Enum

```text
  ENUM Success = 0
  ENUM Warning = 1
  ENUM Error = 2
```

### TapticPlugin.TapticManager [public abstract class] base=object

```text
  METHOD public static void Notification(NotificationFeedback feedback)
  METHOD public static void Impact(ImpactFeedback feedback)
  METHOD public static void Selection()
  METHOD public static bool IsSupport()
```

