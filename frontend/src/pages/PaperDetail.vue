<template>
  <div class="paper-detail-container" v-if="paper">
    <button @click="$router.back()" class="back-btn">← 돌아가기</button>

    <div class="paper-header">
      <div class="tags">
        <span class="category">{{ paper.category.name }}</span>
      </div>
      <h1 class="title">{{ paper.title }}</h1>
      <p class="authors">{{ paper.authors }}</p>
      <div class="meta">
        <span>{{ formatDate(paper.published_at) }}</span>
        <a :href="paper.url" target="_blank" class="arxiv-link"
          >arXiv 원문 보기</a
        >
      </div>
    </div>

    <!-- 1. 원본 Abstract 섹션 (항상 표시) -->
    <div class="section">
      <h2>Abstract</h2>
      <div class="abstract" v-html="renderLatex(paper.summary)"></div>
    </div>

    <!-- 2. 난이도별 요약 섹션 (데이터 없어도 표시) -->
    <div class="section">
      <div class="summary-header">
        <h2>AI Summary</h2>
        <div class="level-tabs">
          <button
            v-for="level in levels"
            :key="level.value"
            :class="['level-btn', { active: currentLevel === level.value }]"
            @click="currentLevel = level.value"
          >
            {{ level.label }}
          </button>
        </div>
      </div>

      <div class="summary-content">
        <div v-if="isGenerating" class="generating-box">
          <div class="spinner-small"></div>
          <p>AI가 논문을 요약하고 있습니다... (약 10~20초 소요)</p>
        </div>
        <div v-else-if="currentSummary" class="markdown-body" v-html="renderedSummary"></div>
        <div v-else class="no-summary">
          <p>아직 이 난이도의 AI 요약본이 없습니다.</p>
          <button @click="generateSummary" class="generate-btn">
            ✨ AI 요약 생성하기
          </button>
        </div>
      </div>
    </div>

    <!-- Recommendations Section -->
    <div class="section recommendations">
      <h2>추천 논문</h2>
      <div v-if="recommendations.length > 0" class="rec-grid">
        <div
          v-for="rec in recommendations"
          :key="rec.id"
          class="rec-card"
          @click="$router.push(`/paper/${rec.id}`)"
        >
          <h4>{{ rec.title }}</h4>
          <p>{{ rec.authors }}</p>
        </div>
      </div>
      <p v-else>추천 논문을 불러오는 중...</p>
    </div>
  </div>
  <div v-else class="loading">
    <div class="spinner"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from "vue";
import { useRoute } from "vue-router";
import * as paperService from "@/services/paperService";
import katex from 'katex';
import 'katex/dist/katex.min.css';
import { marked } from 'marked';
import DOMPurify from 'dompurify';

const route = useRoute();
const paper = ref(null);
const recommendations = ref([]);
const currentLevel = ref("basic");

const levels = [
  { value: "basic", label: "Basic" },
  { value: "intermediate", label: "Intermediate" },
  { value: "advanced", label: "Advanced" },
];

const currentSummary = computed(() => {
  if (!paper.value || !paper.value.summaries) return null;
  const summaryObj = paper.value.summaries.find(
    (s) => s.level === currentLevel.value
  );
  return summaryObj ? summaryObj.content : null;
});

// Markdown rendering computed property
const renderedSummary = computed(() => {
  if (!currentSummary.value) return '';
  const rawHtml = marked.parse(currentSummary.value);
  return DOMPurify.sanitize(rawHtml);
});


const isGenerating = ref(false);

const generateSummary = async () => {
  if (!paper.value) return;
  isGenerating.value = true;
  try {
    const summary = await paperService.getPaperSummary(paper.value.id, currentLevel.value);
    
    // Update local state
    if (!paper.value.summaries) paper.value.summaries = [];
    
    const idx = paper.value.summaries.findIndex(s => s.level === currentLevel.value);
    if (idx !== -1) {
      paper.value.summaries[idx] = summary;
    } else {
      paper.value.summaries.push(summary);
    }
  } catch (e) {
    console.error("Summary generation failed:", e);
    alert("요약 생성에 실패했습니다. 잠시 후 다시 시도해주세요.");
  } finally {
    isGenerating.value = false;
  }
};

const formatDate = (date) => new Date(date).toLocaleDateString();

const loadPaper = async (id) => {
  try {
    paper.value = null;
    recommendations.value = [];
    paper.value = await paperService.getPaperDetail(id);
    // Fetch recommendations
    // recommendations.value = await paperService.getRecommendations(id)
  } catch (e) {
    console.error(e);
  }
};

const renderLatex = (text) => {
  if (!text) return '';
  try {
    // LaTeX 수식을 찾아서 렌더링 (간단한 예시)
    return text.replace(/\$([^$]+)\$/g, (match, expr) => {
      try {
        return katex.renderToString(expr, { throwOnError: false });
      } catch {
        return match; // 실패 시 원본 유지
      }
    });
  } catch {
    return text; // 전체 실패 시 원본 텍스트 반환
  }
};

onMounted(() => {
  loadPaper(route.params.id);
});

watch(
  () => route.params.id,
  (newId) => {
    if (newId) loadPaper(newId);
  }
);
</script>

<style scoped>
.paper-detail-container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 2rem;
}

.back-btn {
  background: none;
  border: none;
  color: #6c757d;
  cursor: pointer;
  font-size: 1rem;
  margin-bottom: 2rem;
  padding: 0;
}

.paper-header {
  margin-bottom: 3rem;
}

.category {
  background: #e6f4ea;
  color: #1e7e34;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 600;
}

.title {
  font-size: 2rem;
  margin: 1rem 0;
  color: #2c3e50;
}

.authors {
  color: #6c757d;
  font-size: 1.1rem;
  margin-bottom: 1rem;
}

.meta {
  display: flex;
  gap: 1rem;
  align-items: center;
  color: #adb5bd;
}

.arxiv-link {
  color: #42b883;
  font-weight: 600;
}

.section {
  margin-bottom: 3rem;
}

.section h2 {
  font-size: 1.5rem;
  margin-bottom: 1rem;
  color: #2c3e50;
}

.abstract {
  line-height: 1.8;
}

.abstract .katex {
  font-size: 1.1em;
}

.summary-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.level-tabs {
  display: flex;
  gap: 0.5rem;
  background: #f1f3f5;
  padding: 0.25rem;
  border-radius: 8px;
}

.level-btn {
  border: none;
  background: none;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  font-size: 0.9rem;
  font-weight: 500;
  color: #495057;
  cursor: pointer;
  transition: all 0.2s;
}

.level-btn:hover {
  color: #212529;
}

.level-btn.active {
  background: white;
  color: #228be6;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.summary-content {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 12px;
  line-height: 1.6;
}

.no-summary {
  color: #868e96;
}

.sub-text {
  font-size: 0.85rem;
  margin-bottom: 1rem;
}

.fallback {
  color: #212529;
}

.rec-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 1rem;
}

.rec-card {
  padding: 1rem;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.rec-card:hover {
  border-color: #42b883;
  transform: translateY(-2px);
}

.rec-card h4 {
  margin: 0 0 0.5rem 0;
  font-size: 1rem;
}

.rec-card p {
  margin: 0;
  font-size: 0.8rem;
  color: #6c757d;
}

.loading {
  display: flex;
  justify-content: center;
  padding: 4rem;
}

.generate-btn {
  background: #42b883;
  color: white;
  border: none;
  padding: 0.8rem 1.5rem;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  margin-top: 1rem;
  transition: background 0.2s;
}

.generate-btn:hover {
  background: #3aa876;
}

.generating-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 2rem;
  color: #6c757d;
  gap: 1rem;
}

.spinner-small {
  width: 30px;
  height: 30px;
  border: 3px solid #e9ecef;
  border-top-color: #42b883;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Markdown Content Styles */
.markdown-body {
  color: #2c3e50;
  line-height: 1.8;
  font-size: 1.05rem;
}

.markdown-body :deep(h1),
.markdown-body :deep(h2),
.markdown-body :deep(h3) {
  margin-top: 2rem;
  margin-bottom: 1.2rem;
  color: #1e1e1e;
  font-weight: 700;
  line-height: 1.4;
}

.markdown-body :deep(h1) {
  font-size: 1.8rem;
  border-bottom: 2px solid #e9ecef;
  padding-bottom: 0.8rem;
  margin-top: 1rem;
}

.markdown-body :deep(h2) {
  font-size: 1.5rem;
  margin-top: 2.5rem;
  border-bottom: 1px solid #f1f3f5;
  padding-bottom: 0.5rem;
}

.markdown-body :deep(h3) {
  font-size: 1.25rem;
  margin-top: 2rem;
}

.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  padding-left: 1.5rem;
  margin-bottom: 1.5rem;
}

.markdown-body :deep(li) {
  margin-bottom: 0.75rem;
}

.markdown-body :deep(strong) {
  color: #000;
  font-weight: 600;
}

.markdown-body :deep(p) {
  margin-bottom: 1.5rem;
  text-align: justify;
}

.markdown-body :deep(hr) {
  margin: 3rem 0;
  border: 0;
  border-top: 1px solid #dee2e6;
}
</style>
