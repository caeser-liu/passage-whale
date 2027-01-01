# 鲸宴　PASSAGE

**27 秒 / 10 镜 / Blender 4.5.18 LTS / BB-0837/2730**  
宴会就要开场，餐厅的门却只够半张托盘。听过两下碰壁声后，红制服背过身，白制服把自己那端抬高。两人退到厨房转身，沿窄边倒着进门。注意落桌后的鲸背。

## 开包和验片

1. 先看 07_output/Passage.mp4。08_preview 内有 PS-turn.jpg 过门要点、PS-contact.jpg 十镜首中尾，以及 SH01 至 SH10 逐镜小样、联系表与同帧三列对照。对照图从左到右为生产帧、迁移后重渲、成片。每列取自同一帧。
2. 只解开 PS-01-project.zip 即可看成片、改工程和重渲。需要原序列时，将另 21 个 PNG 卷解到同一父目录。每卷自带 Passage 顶层，合并目录即可，各文件互不重名。卷外 PS-parts.json 给出 SHA-256、帧段和大小。
3. 在 Passage 目录运行 `python verify.py --base` 核对主卷，或在全部 22 卷解开后运行 `python verify.py` 核对所有文件及 648 张 16 位 RGB PNG。使用普通 Python 3.10 及以上，保留断言。先验原件，再另存修改。
4. 打开 01_project/Passage.blend 即可从任意帧开始，所有镜头共用同一舞台。Blender 文本 START HERE 提供英文速查。无需运行任何脚本、安装插件或连接网络。

## 如何检查这次搬运

- 24 fps，F001–648，公制 1.0，1 单位为 1 m。shotlist.csv 的帧号两端都包含，时间从 0 秒起，秒数出点不含。每镜首帧标记绑定对应相机。
- F081 横着撞上黄铜门挡，F113–128 卡住。托盘含端帽约 2.094 m，净开口 1.120 m。F193–283 同步转身 90°，F307、356、406 依次是 Pier、鲸盘、Plum 的中心通过门中面。门框固定。F588 底脚落到高 0.715 m 的桌面，F589 后松手，鲸背弹出机械喷花。
- 08_preview/motion.csv 每行对应一帧。dish 为托盘根位置，turn_cw_deg 为顺时针角，plum_y_m 和 pier_y_m 为两人的纵向位置，stud_bottom_m 为托盘底支点。door_stop_gap_m 只记正面试门，空项表示未作该项比较。末四列为握点的距离，放手后增加。单位均为米。
- audit.json 记录相机、脚底、关节及四个握点，contact-audit.json 记录移动体对场景和角色对道具等选定集合的逐帧几何检测。它们检查整数帧的运动和边界，不覆盖任意手动改动或所有子帧，也不代替目视检查。movie-qa.json 记录成片解码、声画和小样，reopen.json 记录重渲误差。

## 编辑与重建

在姿态模式编辑 RIG | Plum（白）与 RIG | Pier（珊瑚红），各 27 骨。PRP_01 | Whale service 为托盘根。修改搬运路径时要同步调整两套角色臂部、握点与手套关键帧，避免手和托盘脱开。两人用脚步和重心配合，最后的喷花保留单独时序。其他入口见 02_assets/INDEX.md。

生产渲染采用 Cycles 28 采样、AgX Medium High Contrast、曝光 −0.69，保存为 1920×1080 PNG RGB16。默认输出 //../04_render/SH01/PS_。请先另设路径，避免覆盖原图。工程默认 CPU，制作使用 OptiX，不同设备和版本可能有轻微噪点差异。逐镜重渲可用 `python 05_edit/render_shots.py --shot 3`，去掉 --shot 3 可重渲全部，输出为新建的 re-render/SHxx。Blender 不在 PATH 时追加 --blender 及程序路径。

在完整解包目录下运行 `python 05_edit/assemble.py`，读取 04_render 和 06_audio 重建 27 秒主片及十个小样到 conform。需带 libx264 和 AAC 的 FFmpeg，程序路径可用环境变量 FF 指定。按镜顺切，独立 WAV 随合版加入，未用其他后期软件或外部 LUT。可用 `python 06_audio/foley.py fresh-foley` 在新目录重建声音及提示表，重算需 NumPy、SciPy。

## 可选复验

用 Blender 4.5.18 LTS 在本目录运行。两项检查均关闭自动执行，默认只读。逐帧空间复核耗时较长。

```
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P 08_preview/reopen.py -- 01_project/Passage.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P 08_preview/contact_audit.py -- 01_project/Passage.blend
```

清单见 manifest.json、shotlist.csv 与 SHA256SUMS。创作、授权范围、费用和交付版本见 09_terms。
