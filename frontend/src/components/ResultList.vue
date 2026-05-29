<template>
  <div class="results-list">
    <div v-if="!results.length" class="empty-state">
      <p class="empty-icon">📭</p>
      <p class="empty-text">暂无匹配结果，请尝试其他搜索词</p>
    </div>

    <div
      v-for="item in results"
      :key="item.id + item.type"
      class="result-card"
    >
      <div class="card-header">
        <span :class="['type-badge', `type-${item.type}`]">
          {{ typeLabel(item.type) }}
        </span>
        <span v-if="item.similarity_score != null" class="score-badge">
          相关度 {{ (item.similarity_score * 100).toFixed(1) }}%
        </span>
        <span class="source-badge" :class="sourceClass(item.source)">
          {{ item.source }}
        </span>
      </div>

      <div
        class="card-body"
        @click="item.type === 'law' && $emit('select-law', item.id)"
        :class="{ clickable: item.type === 'law' }"
      >
        <h3 class="card-title">
          {{ item.title || item.name }}
        </h3>
        <p v-if="item.article_number" class="card-meta">
          {{ item.name }} {{ item.article_number }}
        </p>
        <p class="card-content">
          <template v-if="item.highlights && (item.highlights.content || item.highlights.summary)">
            <span v-html="getHighlight(item)"></span>
          </template>
          <template v-else>
            {{ truncate(item.content || item.summary || '', 200) }}
          </template>
        </p>
        <div v-if="item.keywords && item.keywords.length" class="card-keywords">
          <span v-for="kw in item.keywords" :key="kw" class="card-kw">{{ kw }}</span>
        </div>
      </div>

      <div v-if="item.score_breakdown" class="card-score-detail">
        <div class="score-bars">
          <div class="score-bar-item">
            <span class="bar-label">图谱</span>
            <div class="bar-track">
              <div class="bar-fill bar-graph" :style="{ width: (item.score_breakdown.graph * 100 / 0.35) + '%' }"></div>
            </div>
            <span class="bar-value">{{ (item.score_breakdown.graph * 100).toFixed(1) }}</span>
          </div>
          <div class="score-bar-item">
            <span class="bar-label">全文</span>
            <div class="bar-track">
              <div class="bar-fill bar-es" :style="{ width: (item.score_breakdown.es * 100 / 0.25) + '%' }"></div>
            </div>
            <span class="bar-value">{{ (item.score_breakdown.es * 100).toFixed(1) }}</span>
          </div>
          <div class="score-bar-item">
            <span class="bar-label">语义</span>
            <div class="bar-track">
              <div class="bar-fill bar-vector" :style="{ width: (item.score_breakdown.vector * 100 / 0.40) + '%' }"></div>
            </div>
            <span class="bar-value">{{ (item.score_breakdown.vector * 100).toFixed(1) }}</span>
          </div>
        </div>
      </div>

      <div v-if="item.type === 'law' && (item.cases?.length || item.interpretations?.length)" class="card-relations">
        <div v-if="item.interpretations?.length" class="relation-group">
          <span class="relation-label">📜 司法解释：</span>
          <span v-for="interp in item.interpretations.slice(0, 2)" :key="interp.id" class="relation-item">
            {{ interp.name }}
          </span>
        </div>
        <div v-if="item.cases?.length" class="relation-group">
          <span class="relation-label">📋 关联案例：</span>
          <span v-for="c in item.cases.slice(0, 2)" :key="c.id" class="relation-item">
            {{ c.name }}
          </span>
        </div>
      </div>

      <div v-if="item.type === 'case'" class="card-case-info">
        <span v-if="item.court">🏛 {{ item.court }}</span>
        <span v-if="item.date">📅 {{ item.date }}</span>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ResultList',
  props: {
    results: { type: Array, default: () => [] },
  },
  emits: ['select-law'],
  methods: {
    typeLabel(type) {
      const map = { law: '法条', case: '案例', interpretation: '司法解释' }
      return map[type] || type
    },
    truncate(text, len) {
      if (!text) return ''
      return text.length > len ? text.slice(0, len) + '...' : text
    },
    getHighlight(item) {
      const h = item.highlights
      const parts = []
      if (h.content) parts.push(h.content.join(' ... '))
      if (h.summary) parts.push(h.summary.join(' ... '))
      return parts.join('<br/>') || this.truncate(item.content || item.summary || '', 200)
    },
    sourceClass(source) {
      if (!source) return 'es-only'
      if (source.includes('+')) {
        const count = source.split('+').length
        if (count >= 3) return 'source-triple'
        return 'source-dual'
      }
      if (source === '图谱') return 'graph-only'
      if (source === '全文') return 'es-only'
      if (source === '语义') return 'vector-only'
      return 'es-only'
    },
  },
}
</script>

<style scoped>
.results-list { display: flex; flex-direction: column; gap: 16px; }

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.empty-icon { font-size: 48px; margin-bottom: 12px; }
.empty-text { color: var(--text-muted); font-size: 15px; }

.result-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  transition: all 0.2s;
}

.result-card:hover {
  box-shadow: var(--shadow-lg);
  border-color: #bee3f8;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: #f7fafc;
  border-bottom: 1px solid var(--border);
}

.type-badge {
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
}

.type-law { background: #ebf8ff; color: #2b6cb0; }
.type-case { background: #f0fff4; color: #276749; }
.type-interpretation { background: #fefcbf; color: #975a16; }

.score-badge {
  margin-left: auto;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  background: #fed7d7;
  color: #c53030;
}

.source-badge {
  font-size: 11px;
  padding: 1px 8px;
  border-radius: 10px;
  font-weight: 500;
}

.source-triple { background: #c6f6d5; color: #276749; }
.source-dual { background: #bee3f8; color: #2b6cb0; }
.graph-only { background: #e9d8fd; color: #553c9a; }
.es-only { background: #fefcbf; color: #975a16; }
.vector-only { background: #fed7e2; color: #97266d; }

.card-body {
  padding: 16px;
}

.card-body.clickable { cursor: pointer; }
.card-body.clickable:hover .card-title { color: var(--accent); }

.card-title {
  font-size: 17px;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 4px;
  transition: color 0.2s;
}

.card-meta {
  font-size: 13px;
  color: var(--text-muted);
  margin-bottom: 8px;
}

.card-content {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.7;
  margin-bottom: 10px;
}

.card-content :deep(em) {
  font-style: normal;
  color: var(--danger);
  font-weight: 600;
  background: #fff5f5;
  padding: 0 2px;
  border-radius: 2px;
}

.card-keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.card-kw {
  padding: 1px 8px;
  background: #edf2f7;
  color: var(--text-muted);
  border-radius: 4px;
  font-size: 12px;
}

.card-score-detail {
  padding: 10px 16px;
  border-top: 1px solid var(--border);
  background: #fafbfc;
}

.score-bars {
  display: flex;
  gap: 16px;
  align-items: center;
}

.score-bar-item {
  display: flex;
  align-items: center;
  gap: 6px;
  flex: 1;
}

.bar-label {
  font-size: 11px;
  color: var(--text-muted);
  white-space: nowrap;
  min-width: 24px;
}

.bar-track {
  flex: 1;
  height: 6px;
  background: #e2e8f0;
  border-radius: 3px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.5s ease;
}

.bar-graph { background: #805ad5; }
.bar-es { background: #d69e2e; }
.bar-vector { background: #e53e3e; }

.bar-value {
  font-size: 11px;
  color: var(--text-secondary);
  font-weight: 600;
  min-width: 30px;
  text-align: right;
}

.card-relations {
  padding: 12px 16px;
  border-top: 1px solid var(--border);
  background: #fafafa;
}

.relation-group {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 4px;
  font-size: 13px;
}

.relation-group:last-child { margin-bottom: 0; }
.relation-label { color: var(--text-muted); flex-shrink: 0; }

.relation-item {
  padding: 1px 8px;
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 4px;
  font-size: 12px;
  color: var(--text-secondary);
}

.card-case-info {
  padding: 10px 16px;
  border-top: 1px solid var(--border);
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: var(--text-muted);
}
</style>
