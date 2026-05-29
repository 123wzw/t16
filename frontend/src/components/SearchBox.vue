<template>
  <div class="search-box">
    <div class="input-wrapper">
      <span class="search-icon">🔍</span>
      <input
        ref="inputRef"
        v-model="query"
        type="text"
        :placeholder="placeholder"
        class="search-input"
        @keydown.enter="onSearch"
      />
      <button class="search-btn" @click="onSearch" :disabled="loading">
        <span v-if="loading" class="spinner"></span>
        <span v-else>搜索</span>
      </button>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'

export default {
  name: 'SearchBox',
  props: {
    loading: { type: Boolean, default: false },
    placeholder: { type: String, default: '请输入案情描述，如：邻居打架造成轻伤怎么处理...' },
    initialQuery: { type: String, default: '' },
  },
  emits: ['search'],
  setup(props, { emit }) {
    const query = ref(props.initialQuery || '')
    const inputRef = ref(null)

    onMounted(() => {
      if (inputRef.value && !props.initialQuery) {
        inputRef.value.focus()
      }
    })

    function onSearch() {
      if (query.value.trim() && !props.loading) {
        emit('search', query.value.trim())
      }
    }

    return { query, inputRef, onSearch }
  },
}
</script>

<style scoped>
.search-box {
  max-width: 700px;
  margin: 0 auto;
}

.input-wrapper {
  display: flex;
  align-items: center;
  background: var(--bg-card);
  border: 2px solid var(--border);
  border-radius: var(--radius);
  padding: 4px 4px 4px 16px;
  transition: all 0.3s;
  box-shadow: var(--shadow);
}

.input-wrapper:focus-within {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(49, 130, 206, 0.15);
}

.search-icon {
  font-size: 18px;
  margin-right: 10px;
  flex-shrink: 0;
}

.search-input {
  flex: 1;
  border: none;
  outline: none;
  font-size: 16px;
  padding: 12px 0;
  background: transparent;
  color: var(--text);
}

.search-input::placeholder { color: var(--text-muted); }

.search-btn {
  padding: 10px 28px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  flex-shrink: 0;
  min-width: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.search-btn:hover:not(:disabled) { background: var(--primary-light); }
.search-btn:disabled { opacity: 0.7; cursor: not-allowed; }

.spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin { to { transform: rotate(360deg); } }
</style>
