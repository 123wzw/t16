"""
Neo4j 查询性能优化说明
=======================

原问题分析:
-----------
原查询使用单条 MATCH path = (direct_law)-[:RELATED_TO*1..2]-(related_law)
会导致路径爆炸(Path Explosion):
  - 1 个法条有 10 个相关法条
  - 2 跳可能产生 10 * 10 = 100 条路径
  - 10 个起始法条可能产生 1000+ 路径组合
  - 加上案例和司法解释关联，路径数指数增长

优化方案:
-----------

1. 分阶段 UNION 查询 (CALL { ... UNION ALL ... })
   - 阶段 1: 0 跳 - 直接关联法条 (LIMIT 30)
   - 阶段 2: 1 跳 - 1 度相关法条 (LIMIT 40)
   - 阶段 3: 2 跳 - 2 度相关法条 (LIMIT 25)
   - 每个阶段独立 LIMIT，避免中间结果膨胀

2. 早期裁剪 (Early Pruning)
   - 每个阶段使用 ORDER BY + LIMIT
   - 在计算早期减少结果集
   - 只保留高分候选

3. 关联查询分离 (CALL { ... } 子查询)
   - 案例和司法解释使用独立子查询
   - 避免与主路径产生笛卡尔积
   - 使用 collect(DISTINCT) 聚合

4. 查询超时保护
   - 主查询: 5000ms 超时
   - 降级查询: 2000ms 超时
   - 失败时自动降级到简单关键词匹配

5. 连接池优化
   - connection_acquisition_timeout: 5s
   - max_connection_lifetime: 30min
   - fetch_size: 50 (流式结果)

6. 跳数权重衰减
   - 0 跳: 1.0 * keyword_hits
   - 1 跳: 0.6 * weight * direct_hits
   - 2 跳: 0.35 / path_length * direct_hits

预计性能提升:
---------------
- 查询时间: 30s+ → 500ms 以内
- 内存占用: 降低 80% 以上
- 稳定性: 超时保护 + 降级机制保证可用性
"""
