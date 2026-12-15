# 从候选到正式资源

单次推荐默认留在会话。写前核对[资源 Schema](../../../schemas/resource.schema.yaml)、[模板](../../../templates/resource.md)、目标和隐私。只记录可追溯且有学习价值的材料。无权、地址不可靠或必要事实缺失时保留候选，禁止编造本地文件或 URL。

1. 递归查 ID、名称与作者、原始 URL 和稳定标识（如已核实的 DOI）、库内路径、版本及源码仓库、ref、路径和符号。对照实际内容处理镜像、重定向和追踪参数，保留影响版本、章节或内容的参数。证据不足不合并。
2. 同一资源同一版本复用原 ID，仅补新关联或有效增量。重放同次核验不刷新时间。真正重新核验才可更新时间。不同版本有独立学习价值才分档，在正文互述差异。保持旧版引用，不能把分支新内容静默替换为旧版结论。
3. 复制模板到 resources/resource.唯一短码.md。版本字段与 schema_version 分开。按实际类型、领域和 stage 填推荐理由。credibility 按证据选 primary、reviewed、community、unverified。未知且允许空的作者、版本、验证时间填 null。url 与 local_path 至少一个真实可用，路径相对库根且不得越界。不得写含凭据地址。
4. 只有真实核实可访问性与目标内容才填带时区的 last_verified_at。正文写明日期所对应的范围，本地核实不背书远端。摘要不算全文验证。既有历史核验遇到本次访问失败时保留原事实，注明本次限制。
5. source_code 必填 source 的 repository、ref_type（branch、tag 或 commit）、ref、path、location。符号或行范围必须来自实读。node_ids 与 prerequisites 只放已存在节点 ID，未知关联留正文。节点 sources 由图谱方按需引用已登记资源，无强制镜像。
6. 按契约校验副本与引用，再核对可访问性、内容、时间、授权和差异。模板和工具不替代来源审核。写后回读，报告实际 ID、路径、验证范围和未解决项。
