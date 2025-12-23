<template>
  <div class="history-detail-container">
    <header class="page-header">
      <h1 class="page-title">{{ item?.title || "기록 상세" }}</h1>
      <p class="page-meta">{{ item?.created_at }}</p>
    </header>

    <div v-if="item" class="content-grid">
      <!-- Left Column: Video & Summary -->
      <div class="main-content">
        <!-- Media Section -->
        <section v-if="item.youtube_id" class="detail-card media-card">
          <h3 class="card-title">영상</h3>
          <div class="video-embed">
            <iframe
              :src="`https://www.youtube.com/embed/${item.youtube_id}`"
              width="100%"
              height="450"
              frameborder="0"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowfullscreen
            ></iframe>
          </div>
        </section>

        <!-- Summary Section -->
        <section class="detail-card summary-card" v-if="summaryHtml">
          <div class="card-header">
            <h3 class="card-title">📑 핵심 요약</h3>
          </div>
          <div class="markdown-content" v-html="summaryHtml"></div>
        </section>
      </div>

      <!-- Right Column: Recommendations -->
      <div class="sidebar-content">
        <section class="recommendations-section" v-if="item.recommendations && item.recommendations.length">
          <h3 class="section-title">추천 논문</h3>
          <div class="recommendations-list">
            <div
              v-for="paper in item.recommendations"
              :key="paper.id"
              class="paper-card compact"
            >
              <h4 class="paper-title">{{ paper.title }}</h4>
              <p class="paper-authors">{{ paper.authors }}</p>
              <!-- Compact summary: fewer lines -->
              <p class="paper-summary">
                {{ paper.summary ? paper.summary.substring(0, 100) + "..." : "" }}
              </p>
              <button class="paper-link" @click="goToPaper(paper.id)">
                논문 보기
              </button>
            </div>
          </div>
        </section>
      </div>
    </div>

    <div v-else-if="isLoading" class="loading-state">
      <div class="spinner"></div>
      <p>기록을 불러오는 중입니다...</p>
    </div>

    <div v-else class="error-state">
      <p>요청하신 기록을 찾을 수 없습니다.</p>
      <button @click="router.push('/recommendation')" class="back-button">돌아가기</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { marked } from "marked";
import DOMPurify from "dompurify";
import { getActivityDetail } from "@/services/authService";

const route = useRoute();
const router = useRouter();
const item = ref(null);
const isLoading = ref(true);

const loadData = async (id) => {
  if (!id) return;
  isLoading.value = true;
  item.value = null; 

  try {
    const activity = await getActivityDetail(id);
    const metadata = activity.metadata;
    
    item.value = {
      title: metadata.video_title || metadata.document_title || "추천 세션",
      created_at: new Date(activity.created_at).toLocaleString(),
      youtube_id: metadata.youtube_id,
      summary: activity.summary_content || null,
      recommendations: activity.recommendations || []
    };

  } catch (e) {
    console.error("Failed to fetch history detail", e);
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => {
  loadData(route.params.id);
});

watch(
  () => route.params.id,
  (newId) => {
    if (newId) {
      loadData(newId);
    }
  }
);

const summaryHtml = computed(() => {
  const s = item.value?.summary;
  if (!s) return null;
  try {
    return DOMPurify.sanitize(marked.parse(s));
  } catch (e) {
    return null;
  }
});

const goToPaper = (id) => {
  if (!id) return;
  router.push(`/paper/${id}`);
};
</script>

<style scoped>
.history-detail-container {
  padding: 2rem;
  max-width: 1600px; /* Much wider container */
  width: 95%; /* Responsive width */
  margin: 0 auto;
  font-family: 'Inter', sans-serif;
}

.page-header {
  margin-bottom: 2.5rem;
  text-align: center;
}

.page-title {
  font-size: 2rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.page-meta {
  color: #6c757d;
  font-size: 0.95rem;
}

/* Grid Layout */
.content-grid {
  display: grid;
  grid-template-columns: 3.5fr 1fr; /* Wider main content ratio */
  gap: 3rem; /* Increased gap */
  align-items: start;
}

.main-content {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.sidebar-content {
  position: sticky;
  top: 2rem;
  min-width: 0; /* Prevent overflow */
}

/* Responsive: Stack on mobile or tablet */
@media (max-width: 1200px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
  .sidebar-content {
    position: static;
  }
  .recommendations-list {
     /* On mobile stack, show 2 columns of cards? */
     display: grid;
     grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  }
}

/* Card Styles */
.detail-card {
  background: white;
  padding: 2.5rem; /* More padding for main content */
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  border: 1px solid #f1f3f5;
}

.card-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 1.5rem;
  padding-bottom: 0.75rem;
  border-bottom: 2px solid #f8f9fa;
}

/* Media Card */
.video-embed {
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

/* Summary Card */
.markdown-content {
  line-height: 1.8; /* Relaxed reading */
  color: #495057;
  font-size: 1.1rem;
}

.markdown-content :deep(h1),
.markdown-content :deep(h2),
.markdown-content :deep(h3) {
  color: #343a40;
  margin-top: 2rem;
  margin-bottom: 1rem;
}

.markdown-content :deep(p) {
  margin-bottom: 1.25rem;
}

/* Recommendations Section (Right Column) */
.recommendations-section {
  margin-top: 0;
}

.section-title {
  font-size: 1.1rem; /* Smaller sidebar title */
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 1rem;
  padding-left: 0.5rem;
  border-left: 3px solid #42b983;
}

.recommendations-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem; /* Tighter gap */
}

.paper-card {
  padding: 1rem; /* Compact padding */
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.04);
  border: 1px solid #e9ecef;
  transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s;
}

.paper-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.08);
  border-color: #42b983;
}

/* Compact Styles applied by default in sidebar */
.paper-card.compact .paper-title {
  font-size: 0.95rem; 
  font-weight: 600;
  line-height: 1.3;
  margin-bottom: 0.25rem;
  color: #343a40;
}

.paper-card.compact .paper-authors {
  font-size: 0.8rem;
  color: #868e96;
  margin-bottom: 0.5rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.paper-card.compact .paper-summary {
  font-size: 0.85rem;
  color: #495057;
  line-height: 1.4;
  margin-bottom: 0.75rem;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-clamp: 2;
  overflow: hidden;
}

.paper-link {
  width: 100%;
  background-color: #f8f9fa;
  color: #495057;
  padding: 0.4rem;
  border: none;
  border-radius: 4px;
  font-weight: 600;
  font-size: 0.8rem;
  cursor: pointer;
  transition: all 0.2s;
  text-align: center;
}

.paper-link:hover {
  background-color: #e6f4ea;
  color: #1e7e34;
}

/* Loading & Error States */
.loading-state, .error-state {
  text-align: center;
  padding: 4rem 2rem;
  color: #adb5bd;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #e9ecef;
  border-top-color: #42b983;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.back-button {
  margin-top: 1rem;
  padding: 0.5rem 1rem;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}
</style>
