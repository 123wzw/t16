<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content">
      <div class="modal-header">
        <h2>法条详情</h2>
        <button class="close-btn" @click="$emit('close')">✕</button>
      </div>

      <div v-if="loading" class="modal-loading">
        <span class="spinner-lg"></span>
        <p>加载中...</p>
      </div>

      <div v-else-if="detail" class="modal-body">
        <div class="detail-header">
          <span class="detail-type">法条</span>
          <span v-if="detail.category" class="detail-category">{{ detail.category }}</span>
        </div>

        <h3 class="detail-title">{{ detail.title }}</h3>
        <p class="detail-meta">{{ detail.name }} {{ detail.article_number }}</p>
        <div class="detail-content">
          <p>{{ detail.content }}</p>
        </div>

        <div v-if="detail.keywords && detail.keywords.length" class="detail-section">
          <h4 class="section-title">🏷 关键词</h4>
          <div class="detail-keywords">
            <span v-for="kw in detail.keywords" :key="kw" class="detail-kw">{{ kw }}</span>
          </div>
        </div>

        <div v-if="detail.interpretations && detail.interpretations.length" class="detail-section">
          <h4 class="section-title">📜 相关司法解释</h4>
          <div v-for="interp in detail.interpretations" :key="interp.id" class="detail-sub-item">
            <p class="sub-name">{{ interp.name }}</p>
            <p class="sub-content">{{ interp.content }}</p>
          </div>
        </div>

        <div v-if="detail.cases && detail.cases.length" class="detail-section">
          <h4 class="section-title">📋 关联案例</h4>
          <div v-for="c in detail.cases" :key="c.id" class="detail-sub-item">
            <p class="sub-name">{{ c.name }}</p>
            <p class="sub-meta">{{ c.court }} | {{ c.date }}</p>
            <p class="sub-content">{{ c.summary }}</p>
          </div>
        </div>

        <div v-if="detail.related_laws && detail.related_laws.length" class="detail-section">
          <h4 class="section-title">🔗 关联法条</h4>
          <div class="related-laws">
            <div
              v-for="rl in detail.related_laws"
              :key="rl.id"
              class="related-law-item"
              @click="loadLaw(rl.id)"
            >
              <span class="rl-article">{{ rl.article_number }}</span>
              <span class="rl-title">{{ rl.title }}</span>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="modal-empty">
        <p>未找到该法条信息</p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, watch } from 'vue'
import { getLawDetail } from '../api.js'

export default {
  name: 'LawDetailModal',
  props: {
    lawId: { type: String, required: true },
  },
  emits: ['close'],
  setup(props, { emit }) {
    const detail = ref(null)
    const loading = ref(false)

    async function loadLaw(id) {
      loading.value = true
      detail.value = null
      try {
        detail.value = await getLawDetail(id)
      } catch (err) {
        console.error('Failed to load law detail:', err)
      } finally {
        loading.value = false
      }
    }

    watch(() => props.lawId, (newId) => {
      if (newId) loadLaw(newId)
    }, { immediate: true })

    return { detail, loading, loadLaw }
  },
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.modal-content {
  background: var(--bg-card);
  border-radius: var(--radius);
  max-width: 700px;
  width: 100%;
  max-height: 85vh;
  overflow-y: auto;
  box-shadow: 0 25px 50px -12px rgba(0,0,0,0.25);
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  background: var(--bg-card);
  z-index: 1;
}

.modal-header h2 { font-size: 18px; color: var(--primary); }

.close-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: #edf2f7;
  border-radius: 6px;
  font-size: 16px;
  cursor: pointer;
  color: var(--text-muted);
  transition: all 0.2s;
}

.close-btn:hover { background: #e2e8f0; color: var(--text); }

.modal-loading {
  text-align: center;
  padding: 60px;
}

.spinner-lg {
  display: inline-block;
  width: 32px;
  height: 32px;
  border: 3px solid var(--border);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin { to { transform: rotate(360deg); } }

.modal-body { padding: 20px; }

.detail-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.detail-type {
  padding: 2px 10px;
  background: #ebf8ff;
  color: #2b6cb0;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
}

.detail-category {
  padding: 2px 10px;
  background: #edf2f7;
  color: var(--text-muted);
  border-radius: 4px;
  font-size: 12px;
}

.detail-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--primary);
  margin-bottom: 4px;
}

.detail-meta {
  font-size: 14px;
  color: var(--text-muted);
  margin-bottom: 16px;
}

.detail-content {
  padding: 16px;
  background: #f7fafc;
  border-radius: 8px;
  border-left: 4px solid var(--accent);
  margin-bottom: 20px;
  line-height: 1.8;
  color: var(--text);
}

.detail-section {
  margin-bottom: 20px;
}

.section-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--primary);
  margin-bottom: 10px;
  padding-bottom: 6px;
  border-bottom: 1px solid var(--border);
}

.detail-keywords { display: flex; flex-wrap: wrap; gap: 6px; }

.detail-kw {
  padding: 3px 12px;
  background: #ebf8ff;
  color: var(--accent);
  border-radius: 6px;
  font-size: 13px;
}

.detail-sub-item {
  padding: 12px;
  background: #f7fafc;
  border-radius: 8px;
  margin-bottom: 8px;
  border: 1px solid var(--border);
}

.sub-name { font-weight: 600; font-size: 14px; color: var(--text); margin-bottom: 4px; }
.sub-meta { font-size: 12px; color: var(--text-muted); margin-bottom: 6px; }
.sub-content { font-size: 13px; color: var(--text-secondary); line-height: 1.6; }

.related-laws { display: flex; flex-direction: column; gap: 8px; }

.related-law-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  background: #f7fafc;
  border: 1px solid var(--border);
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.related-law-item:hover {
  border-color: var(--accent);
  background: #ebf8ff;
}

.rl-article {
  font-size: 13px;
  color: var(--accent);
  font-weight: 600;
  white-space: nowrap;
}

.rl-title { font-size: 14px; color: var(--text); }

.modal-empty {
  text-align: center;
  padding: 40px;
  color: var(--text-muted);
}
</style>
