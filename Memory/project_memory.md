# LunaAltar · AI 共享记忆（Project Memory）

> **用途**：跨机器、多环境开发时让 AI 快速恢复项目全貌。每次完成里程碑或架构拍板后同步更新。  
> **最后更新**：2026-12-07（Q1–Q4、Q7、Q8 全部拍板，`blake-pot v1` 与 TLB 缓存实测通过）

---

## 1. 项目概览
- **LunaAltar**（Nekofox's Music Server）：音乐播放系统的**云端音频文件管理器与播放总控服务器**。
- **主工作目录**：`python_build/`（先用 Python 写并审阅服务端原型；`Cargo.toml` / `src/` 留给后续 Rust 迁移；`Web/` 存放控制台 HTML/CSS/JS 文件）。
- **完整文档**：`TaskBook/`（从 `00-README.md` 读起；规范以 `02`、决策以 `06`、审阅以 `07` 为准）。

## 2. 硬性规范（已拍板）
1. **初始化**：CLI 引导选 1 个乐库（配置按数组预留多库）→ 全量扫描 → 建 SQLite → 后台服务。
2. **数据库名（ADR-006）**：用 BLAKE3 压缩为定长 24B 再转 URL-Safe Base64（固定 32 字符，无 `=` 填充，彻底消除路径过长问题）：
   `urlsafe_b64encode(blake3(str(Path(root).resolve(strict=True)).encode("utf-8")).digest(length=24)) + ".sqlite3"`，存于 `python_build/data/db/`（不提交 Git）；`library_meta` 与 `config.json` 反存原始路径。
3. **blake-pot v1（ADR-007 / ADR-009，基准：`python_build/b3_folder_test.py`）**：
   - 文件：`raw = B3(内容)`，空文件为 `0x00`；`entry = (name-u64size)[raw]&`；`blake_pot = B3(entry) ‖ u64(size)`。
   - 目录：`entry = <name-u64count>{子项按码点排序拼接}`；**每个目录扫描完子项后都做第 91 行式总计算**：`blake_pot = B3(entry) ‖ u64(子树文件总大小)`。
   - 根目录名为 `.`；子目录用自身名；所有指纹 40 字节；根及子目录指纹须与 `b3_folder_test.py` 逐字节一致（已实测 PASS）。
   - 扫描口径：`child_count` 仅计数实际序列化子项；不跟随符号链接/Junction；v1 不内置忽略列表、不对怪文件名做特殊分支，但**必须接入标准 `logging`**（跳过链接或条目异常时记录日志）。
4. **类 TLB 缓存模型（ADR-010）**：
   - SQLite `entries` 表充当哈希缓存：文件 `size_bytes` 与 `mtime_ns` 未变时直接复用库中 `raw_file_hash` 与元数据，免去读盘重算；仅 `mtime` / 大小变化或新增时重算。
   - 文件增删改后自底向上重算祖先至根目录 `blake_pot`，变更定位与同步只需匹配哈希即可。
5. **路径（ADR-008）**：`rel_path` 一律 `/`，根 `.`，其余 `./a/b.flac`；服务器跑在 Windows / Linux，仅访问磁盘时用 `pathlib` 转换；禁止 `replace("\\", "/")`；入站路径“格式 → 白名单 → resolve”三道关。
6. **双模式（ADR-003）**：模式 1 纯文件单向同步（服务器 → 客户端）；模式 2 云端播放总控。四种组合：关关不参与；开1关2 同步后本地独立播放；关1开2 先整首缓存再同步播放状态；开1开2 直接播本地已同步文件。
7. **Web 控制台 4 大板块（ADR-005）**：播放控制台、文件夹管理器、系统设置（软件设置）、关于。

## 3. 当前进度与环境
- **阶段**：M0 收尾，准备进入 M1（`filemanager` 核心编码）——**M0/M1 已无阻塞决策**。
- **环境现状**：`python_build/.venv` 为 Python 3.15.2，已安装 `blake3 1.0.12`（可运行测试）；此虚拟环境仅用于当前规划与算法阶段，**以后会更换**，FastAPI 暂不安装。
- **Git 注意**：E 盘上 Git 报 dubious ownership，需各机器自行 `git config --global --add safe.directory <路径>`。
- **剩余非阻塞待决**：Q5（模式 2 播放状态与时间同步 RFC，阻塞 M3）、Q6（后台运行形态与鉴权，阻塞 M2/M5）。
- **下一步**：T-002（搭建 `python_build/` 骨架与日志）→ T-018（`pathutil.py`）→ T-004（`blake_pot.py`）→ T-005/T-007（SQLite 定长建库与 TLB 缓存扫描）。
