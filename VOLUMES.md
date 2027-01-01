# Passage · 交付说明

本仓库收录可独立打开、编辑、重渲和核验的原生工程主卷，附 PS-parts.json 分卷索引。原始 16 位 RGB 帧另有 21 个分卷，按此次委托通过平台的订单工作间提供。成片见 07_output/Passage.mp4。

主卷解包至空目录，运行 python verify.py --base。合并全套时，把 22 卷解开到同一父目录，进入 Passage 后运行 python verify.py。保留原始 SHA256SUMS，其中包括另交的全部 648 帧。请在工作副本中渲染，避免覆盖原件。
