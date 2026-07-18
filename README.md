---
AIGC:
    Label: "1"
    ContentProducer: 001191440300708461136T1XGW3
    ProduceID: fb1e913b13901a89bebaa515695d14d6_2ae2ad4f822211f18a64525400826444
    ReservedCode1: mpFnuLINdk83m22/tbpVd0FAO1QcNIvA2yfDNR3cozWCns1lmxPBQ/qhjwTt6D6Srkl44k3rEHQ7bp7JpcguwG3ggnMebRtzIzX4EkKM1ue0SoxyevMLvLkMaXFGCwdv+aoZ07udIGjN3HOPrPizOEK8K3eQ/mNmG0QvAJu9EBv6UjKCoN/yuIYLbdo=
    ContentPropagator: 001191440300708461136T1XGW3
    PropagateID: fb1e913b13901a89bebaa515695d14d6_2ae2ad4f822211f18a64525400826444
    ReservedCode2: mpFnuLINdk83m22/tbpVd0FAO1QcNIvA2yfDNR3cozWCns1lmxPBQ/qhjwTt6D6Srkl44k3rEHQ7bp7JpcguwG3ggnMebRtzIzX4EkKM1ue0SoxyevMLvLkMaXFGCwdv+aoZ07udIGjN3HOPrPizOEK8K3eQ/mNmG0QvAJu9EBv6UjKCoN/yuIYLbdo=
---

# 樱色学园 - Android APK 一键构建

## 最快方式：GitHub Actions（2步，零本地环境）

### 第1步：推送项目到 GitHub

```bash
# 在 D:\galgame\sakura_build 目录下
cd D:\galgame\sakura_build
git init
git add .
git commit -m "樱色学园 Android 版"
git remote add origin https://github.com/你的用户名/sakura-academy.git
git push -u origin main
```

### 第2步：触发构建

1. 打开你的 GitHub 仓库页面
2. 点击 **Actions** 标签
3. 选择 **Build Android APK**
4. 点击 **Run workflow** → 绿色按钮
5. 等待约 15-20 分钟
6. 在构建完成的页面底部 **Artifacts** 区域下载 APK

**下载后直接传到手机安装即可。**

---

## 备选方式：Docker 本地构建

```bash
# 需安装 Docker Desktop
cd D:\galgame\sakura_build

docker run --rm -v ${PWD}:/app -v ~/.buildozer:/home/user/.buildozer \
  kivy/buildozer bash -c "cd /app && buildozer -v android debug"
```

APK 生成在 `bin/` 目录下。

---

## 项目文件说明

| 文件 | 说明 |
|------|------|
| `main.py` | 管理入口（设置移动模式 → 启动 mobile_main） |
| `mobile_main.py` | 移动端游戏（自适应横屏 + 触屏 + 虚拟按钮） |
| `game_core.py` | 游戏引擎（约 1800 行，像素画风渲染） |
| `game_app.py` | 增强 UI（主菜单/存档/CG画廊） |
| `save_system.py` | 存档系统 |
| `buildozer.spec` | APK 构建配置 |
| `.github/workflows/build.yml` | GitHub Actions 自动构建 |

## 游戏适配特性

- **强制横屏**：自动检测屏幕方向并锁定横屏
- **自适应分辨率**：1024x640 内部画布渲染，平滑缩放至任意屏幕
- **触屏操控**：点击屏幕推进对话，顶部虚拟按钮（菜单/快存/快读）
- **跨平台字体**：自动匹配 Android/Windows/macOS 字体
*（内容由AI生成，仅供参考）*
