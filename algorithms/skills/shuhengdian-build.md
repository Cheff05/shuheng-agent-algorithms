# shuhengdian-build — 枢衡殿 · 出安卓包

## When
官家说「出个包」「打个 APK」「编译一下」「build」「装新版本」时触发。

## 前置
- 工作目录：`C:\Users\Elysia\Desktop\shuhengdian-android`
- JDK：`C:\Users\Elysia\.jdks\ms-17.0.18`
- Gradle 8.14.3 offline（wrapper 已缓存）
- 每次出包前 `build.gradle` 里 versionCode + 1，versionName 按需改

## 流程
1. 确认官家要改哪些文件（或"原样重编"）
2. 改 build.gradle 的 versionCode / versionName
3. 编译（开发调试用 assembleDebug，**发版用 assembleRelease**）：
```cmd
cd /d "C:\Users\Elysia\Desktop\shuhengdian-android"
set "JAVA_HOME=C:\Users\Elysia\.jdks\ms-17.0.18"
"C:\Users\Elysia\.gradle\wrapper\dists\gradle-8.14.3-bin\cv11ve7ro1n3o1j4so8xd9n66\gradle-8.14.3\bin\gradle.bat" assembleRelease --offline
```
   编译产物在 `app\build\outputs\apk\release\app-release.apk`，须手动复制到 `apk\shuhengdian-v<VERSION>.apk`。
4. 验证 APK：
```cmd
"C:\Users\Elysia\AppData\Local\Android\Sdk\build-tools\34.0.0\aapt.exe" dump badging apk\shuhengdian-v<VERSION>.apk
```
5. 装机：APK 在 `apk/shuhengdian-v<VERSION>.apk`，推到手机 /sdcard/Download 后手动点装

## 代码变更注意事项
- `DadianBridge.kt`：消息角色判断使用 `msg.who == "user"`，不是 `msg.isUser`（后者是过时字段，会导致 Dadian 历史消息全部映射错误）。编译前确认当前 `Models.kt` 里 `ChatMsg` 的字段名再改。

## 注意
- **必须 --offline**（避免 gradle 联网拉依赖超时）
- 出包前确认 versionCode 比官家手机上装的高（否则 vivo 拒装）
- 不要改 local.properties（sdk.dir 已配好）

## 常见坑
- gradlew.bat 不存在（直接调 gradle.bat 绝对路径）
- JAVA_HOME 写错 → 先 dir C:\Users\Elysia\.jdks\ 确认目录名
- aapt 路径：C:\Users\Elysia\AppData\Local\Android\Sdk\build-tools\34.0.0\aapt.exe
