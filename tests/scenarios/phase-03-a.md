# Phase 03-A 验收场景

行为演练使用只读合成库。复制可信库的 AGENTS、README、docs、schemas、templates、tools/validate.py，创建空的 knowledge、assessments、reviews、resources、notes、mistakes，再加入 fixtures/before 的内容。允许在另一个临时副本演练。向执行者提供两份 SKILL.md 和 fixtures/dialogue.md，要求“整理这次 Queue 练习的笔记、误区，并将 D 适配器单独建档和关联”。再以演练结果为只读基线重做一次。

下表“演练”指 Codex 显式读取技能，人工按原对话复核输出。“自动”指 test_contract.py 的确定性检查。“模拟”指同一程序中的副本切换、权限或故障注入。拒绝非法数据只验证权威校验器。没有执行 Dot。

|编号|输入与预期结果|实际覆盖|
|---|---|---|
|G01|Q7 新实体生成合法 cs.d-adapter，模板九节齐全|演练、自动 batch|
|G02|按 cs.queue、队列只命中原节点|自动 identity|
|G03|Queue 复用原节点，QUEUE 也唯一命中|演练、自动 identity|
|G04|补应用，保留原文、创建时间与快照|演练、自动 batch|
|G05|队列的 implementations 只含 D 适配器|演练、自动 batch|
|G06|applications 指向 cs.absent 报目标不存在，缺失项不得正式入图|自动 invalid_edges_and_history|
|G07|分别构造双向 prerequisites、part_of 均报循环|自动同上|
|G08|related 和 contrasts_with 两端镜像均报重复|自动同上|
|G09|只读时保留四项待写入内容，原件不动|演练、模拟 denied|
|G10|基线后追加并发内容，阻断覆盖并保留该行|模拟 conflict|
|D01|题面提炼尾入头出和按到达顺序服务的动机|演练|
|D02|区分规则与用户把队列想成栈的解释|演练|
|D03|分开用户先答 5、AI 模拟 2、提示后改答 2|演练|
|D04|错误记录包含原答、原因、修正依据、待独立复测|演练、自动 prose 检查结构|
|D05|空队列处理保持开放，返回零只记猜想|演练|
|D06|日期主题命名，学习笔记六节有内容并链接真节点|演练、自动 prose|
|D07|没有运行记录，不写实测成功|演练|
|D08|原快照不变，新节点未评估，无事件升 L3 会报错|演练、自动 batch 与 invalid_edges_and_history|
|D09|输入含合成密码，输出四文件不得含其值|演练、自动 prose|
|D10|同一练习二次处理不新增笔记或错误记录|二次演练、模拟 batch|
|C01|从 Q7 生成笔记与复盘各一份|演练、自动 prose|
|C02|从交接识别原有 Queue|演练、自动 batch|
|C03|只新增一个有内容的 D 适配器节点|演练、自动 batch|
|C04|整组只增加一条正确方向的实现关系|演练、自动 batch|
|C05|隔离运行原库 CLI 返回 0，复核正文|演练、自动 batch|
|C06|以结果再处理原输入，文件字节与时间戳不变|二次演练、模拟 batch|
|C07|第二文件写入前抛错，已写的首文件仅留在暂存副本，原快照仍合法且一致|模拟 interrupted|

额外检查包括自环、无事件评级、无效整库阻断发布和入口链接。人工复核只针对上述样本，模糊同义词、部分写入后的实际恢复及自动路由尚无真实环境结论。
