<template>
  <div class="app">
    <header class="header">
      <div class="header-inner">
        <div class="logo" @click="goHome">
          <span class="logo-icon">⚖</span>
          <span class="logo-text">法智搜</span>
          <span class="logo-sub">法律垂直搜索引擎</span>
        </div>
      </div>
    </header>

    <main class="main">
      <div v-if="!hasSearched" class="hero">
        <h1 class="hero-title">智能法律条文检索</h1>
        <p class="hero-desc">
          输入案情描述，通过知识图谱多跳推理、全文检索与语义向量匹配，精准定位相关法条、案例与司法解释
        </p>
        <SearchBox @search="handleSearch" :loading="loading" />
        <div class="hero-examples">
          <span class="examples-label">试试搜索：</span>
          <button
            v-for="ex in exampleQueries"
            :key="ex"
            class="example-btn"
            @click="handleSearch(ex)"
          >
            {{ ex }}
          </button>
        </div>
      </div>

      <div v-else class="search-results-page">
        <div class="search-bar-compact">
          <SearchBox @search="handleSearch" :loading="loading" :initial-query="currentQuery" />
        </div>

        <div class="results-header">
          <div class="results-meta">
            <span class="results-count">找到 <strong>{{ totalResults }}</strong> 条相关结果</span>
            <span class="results-query">搜索：{{ currentQuery }}</span>
          </div>
          <div class="results-keywords" v-if="keywords.length">
            <span class="kw-label">提取关键词：</span>
            <span v-for="kw in keywords" :key="kw" class="kw-tag">{{ kw }}</span>
          </div>
          <div class="filter-tabs">
            <button
              :class="['filter-btn', activeFilter === null ? 'active' : '']"
              @click="setFilter(null)"
            >全部</button>
            <button
              :class="['filter-btn', activeFilter === 'law' ? 'active' : '']"
              @click="setFilter('law')"
            >法条</button>
            <button
              :class="['filter-btn', activeFilter === 'case' ? 'active' : '']"
              @click="setFilter('case')"
            >案例</button>
            <button
              :class="['filter-btn', activeFilter === 'interpretation' ? 'active' : '']"
              @click="setFilter('interpretation')"
            >司法解释</button>
          </div>
        </div>

        <div class="results-body">
          <ResultList
            :results="filteredResults"
            @select-law="openDetail"
          />
          <aside class="sidebar" v-if="topLawResults.length">
            <h3 class="sidebar-title">🔗 知识图谱关联</h3>
            <div class="graph-preview">
              <div
                v-for="law in topLawResults"
                :key="law.id"
                class="graph-node"
                @click="openDetail(law.id)"
              >
                <div class="node-circle" :style="{ '--score': law.similarity_score }">
                  {{ (law.similarity_score * 100).toFixed(0) }}
                </div>
                <div class="node-label">{{ law.title || law.article_number }}</div>
              </div>
            </div>
          </aside>
        </div>
      </div>
    </main>

    <LawDetailModal
      v-if="detailModal.visible"
      :law-id="detailModal.lawId"
      @close="closeDetail"
    />

    <footer class="footer">
      <p>法智搜 &copy; 2024 — 基于知识图谱的法律智能检索系统</p>
    </footer>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { searchLegal } from './api.js'
import SearchBox from './components/SearchBox.vue'
import ResultList from './components/ResultList.vue'
import LawDetailModal from './components/LawDetailModal.vue'

export default {
  name: 'App',
  components: { SearchBox, ResultList, LawDetailModal },
  setup() {
    const hasSearched = ref(false)
    const loading = ref(false)
    const currentQuery = ref('')
    const keywords = ref([])
    const totalResults = ref(0)
    const results = ref([])
    const activeFilter = ref(null)
    const detailModal = ref({ visible: false, lawId: null })

    const exampleQueries = [
      '被人暴力殴打后受到严重身体伤害',
      '公司拖欠工资违法辞退',
      '被人骗了投资理财50万',
      '交通事故受伤要求赔偿',
    ]

    const filteredResults = computed(() => {
      if (!activeFilter.value) return results.value
      return results.value.filter(r => r.type === activeFilter.value)
    })

    const topLawResults = computed(() => {
      return results.value
        .filter(r => r.type === 'law')
        .sort((a, b) => b.similarity_score - a.similarity_score)
        .slice(0, 5)
    })

    async function handleSearch(query) {
      if (!query || !query.trim()) return
      loading.value = true
      currentQuery.value = query.trim()
      try {
        const data = await searchLegal(query.trim())
        keywords.value = data.keywords || []
        totalResults.value = data.total || 0
        results.value = data.results || []
        hasSearched.value = true
        activeFilter.value = null
      } catch (err) {
        console.error('Search failed:', err)
      } finally {
        loading.value = false
      }
    }

    function setFilter(f) {
      activeFilter.value = f
    }

    function goHome() {
      hasSearched.value = false
      results.value = []
      keywords.value = []
      totalResults.value = 0
      currentQuery.value = ''
    }

    function openDetail(lawId) {
      detailModal.value = { visible: true, lawId }
    }

    function closeDetail() {
      detailModal.value = { visible: false, lawId: null }
    }

    return {
      hasSearched, loading, currentQuery, keywords, totalResults,
      results, activeFilter, detailModal, exampleQueries,
      filteredResults, topLawResults,
      handleSearch, setFilter, goHome, openDetail, closeDetail,
    }
  },
}
</script>

<style>
:root {
  --primary: #1a365d;
  --primary-light: #2a4a7f;
  --accent: #3182ce;
  --accent-light: #63b3ed;
  --bg: #f7fafc;
  --bg-card: #ffffff;
  --text: #1a202c;
  --text-secondary: #4a5568;
  --text-muted: #718096;
  --border: #e2e8f0;
  --success: #38a169;
  --warning: #d69e2e;
  --danger: #e53e3e;
  --shadow: 0 1px 3px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.06);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.1), 0 4px 6px -2px rgba(0,0,0,0.05);
  --radius: 12px;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
    "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.6;
}

.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: var(--primary);
  padding: 0 24px;
  height: 56px;
  display: flex;
  align-items: center;
  box-shadow: var(--shadow);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-inner {
  max-width: 1200px;
  width: 100%;
  margin: 0 auto;
  display: flex;
  align-items: center;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  user-select: none;
}

.logo-icon { font-size: 24px; }
.logo-text { font-size: 20px; font-weight: 700; color: #fff; letter-spacing: 2px; }
.logo-sub { font-size: 12px; color: var(--accent-light); margin-left: 8px; }

.main {
  flex: 1;
  max-width: 1200px;
  width: 100%;
  margin: 0 auto;
  padding: 24px;
}

.hero {
  text-align: center;
  padding: 80px 0 40px;
}

.hero-title {
  font-size: 36px;
  font-weight: 800;
  color: var(--primary);
  margin-bottom: 12px;
}

.hero-desc {
  font-size: 16px;
  color: var(--text-secondary);
  max-width: 600px;
  margin: 0 auto 32px;
}

.hero-examples {
  margin-top: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 8px;
}

.examples-label {
  font-size: 14px;
  color: var(--text-muted);
}

.example-btn {
  padding: 6px 14px;
  border: 1px solid var(--border);
  border-radius: 20px;
  background: var(--bg-card);
  color: var(--accent);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.example-btn:hover {
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
}

.search-bar-compact {
  margin-bottom: 20px;
}

.results-header {
  margin-bottom: 20px;
}

.results-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 8px;
  font-size: 14px;
  color: var(--text-secondary);
}

.results-count strong { color: var(--accent); }

.results-keywords {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 12px;
}

.kw-label { font-size: 13px; color: var(--text-muted); }
.kw-tag {
  padding: 2px 10px;
  background: #ebf8ff;
  color: var(--accent);
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.filter-tabs {
  display: flex;
  gap: 8px;
  border-bottom: 1px solid var(--border);
  padding-bottom: 8px;
}

.filter-btn {
  padding: 6px 16px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--bg-card);
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.filter-btn:hover { border-color: var(--accent); color: var(--accent); }
.filter-btn.active {
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
}

.results-body {
  display: flex;
  gap: 24px;
}

.results-body > .results-list { flex: 1; }

.sidebar {
  width: 280px;
  flex-shrink: 0;
}

.sidebar-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--primary);
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 2px solid var(--accent);
}

.graph-preview {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.graph-node {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  background: var(--bg-card);
  border-radius: 8px;
  border: 1px solid var(--border);
  cursor: pointer;
  transition: all 0.2s;
}

.graph-node:hover {
  border-color: var(--accent);
  box-shadow: var(--shadow);
  transform: translateX(4px);
}

.node-circle {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: conic-gradient(
    var(--accent) calc(var(--score) * 360deg),
    #edf2f7 calc(var(--score) * 360deg)
  );
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 700;
  color: var(--primary);
  position: relative;
}

.node-circle::after {
  content: '';
  position: absolute;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: var(--bg-card);
}

.node-circle { z-index: 1; }
.node-circle { color: var(--accent); font-size: 10px; }

.node-label {
  font-size: 13px;
  color: var(--text);
  font-weight: 500;
}

.footer {
  text-align: center;
  padding: 20px;
  font-size: 13px;
  color: var(--text-muted);
  border-top: 1px solid var(--border);
  margin-top: 40px;
}

@media (max-width: 768px) {
  .sidebar { display: none; }
  .hero-title { font-size: 28px; }
  .hero { padding: 40px 0 20px; }
}
</style>
