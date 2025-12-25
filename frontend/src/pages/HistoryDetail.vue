<template>
  <div class="history-detail-container" data-aos="fade-in">
    <header class="page-header">
      <h1 class="page-title gradient-text">{{ item?.title || "기록 상세" }}</h1>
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
              height="550"
              frameborder="0"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowfullscreen
            ></iframe>
          </div>
        </section>

        <!-- Summary Section -->
        <section class="detail-card summary-card" v-if="summaryHtml">
          <h3 class="card-title">핵심 요약</h3>
          <div class="markdown-content" v-html="summaryHtml"></div>
        </section>
      </div>

      <!-- Right Column: Recommendations -->
      <div class="sidebar-content">
        <section class="recommendations-section" v-if="item.recommendations?.length">
          <h3 class="section-title">추천 논문</h3>
          <div class="recommendations-list">
            <div
              v-for="paper in item.recommendations"
              :key="paper.id"
              class="paper-card compact"
              @click="goToPaper(paper.id)"
            >
              <h4 class="paper-title">{{ paper.title }}</h4>
              <p class="paper-authors">{{ paper.authors }}</p>
              <p class="paper-summary">
                {{ paper.summary ? paper.summary.substring(0, 100) + "..." : "" }}
              </p>
              <button class="paper-link">논문 보기</button>
            </div>
          </div>
        </section>
      </div>
    </div>

    <div v-else-if="isLoading" class="state-container">
      <div class="spinner"></div>
      <p>기록을 불러오는 중입니다.</p>
    </div>

    <div v-else class="state-container">
      <p>요청하신 기록을 찾을 수 없습니다.</p>
      <button @click="router.push('/recommendation')" class="back-link">돌아가기</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { marked } from "marked";
import DOMPurify from "dompurify";
import { getActivityDetail } from "@/services/authService";
import AOS from 'aos';
import 'aos/dist/aos.css';

const route = useRoute();
const router = useRouter();
const item = ref(null);
const isLoading = ref(true);

const loadData = async (id) => {
  if (!id) return;
  isLoading.value = true;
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
    console.error(e);
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => {
  loadData(route.params.id);
  AOS.init({ duration: 800 });
});

watch(() => route.params.id, (id) => id && loadData(id));

const summaryHtml = computed(() => {
  const s = item.value?.summary;
  return s ? DOMPurify.sanitize(marked.parse(s)) : null;
});

const goToPaper = (id) => {
  if (id) router.push(`/paper/${id}`);
};
</script>

<style scoped>
.history-detail-container {
  padding: 3rem 2.5rem;
  max-width: 1600px;
  margin: 0 auto;
  width: 100%;
}

.page-header {
  margin-bottom: 4rem;
  text-align: center;
}

.gradient-text {
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  font-weight: 800;
  font-size: 2.5rem;
  margin-bottom: 0.5rem;
}

.page-meta {
  color: #94a3b8;
  font-size: 1rem;
  font-weight: 500;
}

.content-grid {
  display: grid;
  grid-template-columns: 3.2fr 1fr;
  gap: 4rem;
  align-items: start;
}

.main-content {
  display: flex;
  flex-direction: column;
  gap: 2.5rem;
}

.sidebar-content {
  position: sticky;
  top: 3rem;
}

.detail-card {
  background: #ffffff;
  padding: 2.5rem;
  border-radius: 24px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.03);
  border: 1px solid #f1f5f9;
}

.card-title {
  font-size: 1.5rem;
  font-weight: 800;
  color: #1e293b;
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #f1f5f9;
}

.video-embed {
  border-radius: 16px;
  overflow: hidden;
}

.markdown-content {
  line-height: 1.8;
  color: #334155;
  font-size: 1.1rem;
}

.markdown-content :deep(p) {
  margin-bottom: 1.5rem;
  letter-spacing: -0.01em;
}

.markdown-content :deep(h1), .markdown-content :deep(h2), .markdown-content :deep(h3) {
  color: #1e293b;
  margin-top: 2.5rem;
  margin-bottom: 1.25rem;
  font-weight: 800;
  letter-spacing: -0.02em;
}

.markdown-content :deep(ul), .markdown-content :deep(ol) {
  margin-bottom: 1.5rem;
  padding-left: 1.5rem;
}

.markdown-content :deep(li) {
  margin-bottom: 0.75rem;
}

.markdown-content :deep(strong) {
  color: #1e293b;
  font-weight: 700;
}

.markdown-content :deep(hr) {
  border: 0;
  border-top: 1px solid #f1f5f9;
  margin: 2.5rem 0;
}

.section-title {
  font-size: 1.15rem;
  font-weight: 800;
  color: #1e293b;
  margin-bottom: 1.5rem;
  padding-left: 0.5rem;
  border-left: 4px solid #3a7bd5;
}

.recommendations-list {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.paper-card.compact {
  padding: 1.5rem;
  background: #ffffff;
  border-radius: 16px;
  border: 1px solid #f1f5f9;
  cursor: pointer;
  transition: all 0.3s;
}

.paper-card.compact:hover {
  transform: translateY(-5px);
  border-color: #3182ce;
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.05);
}

.paper-card .paper-title {
  font-size: 1.05rem;
  font-weight: 800;
  color: #1e293b;
  margin-bottom: 0.5rem;
  line-height: 1.4;
}

.paper-card .paper-authors {
  font-size: 0.85rem;
  color: #94a3b8;
  margin-bottom: 0.75rem;
}

.paper-card .paper-summary {
  font-size: 0.9rem;
  color: #475569;
  line-height: 1.5;
  margin-bottom: 1rem;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.paper-link {
  width: 100%;
  padding: 0.6rem;
  border-radius: 8px;
  background: #f1f5f9;
  border: none;
  color: #475569;
  font-weight: 700;
  font-size: 0.85rem;
  cursor: pointer;
  transition: all 0.2s;
}

.paper-card:hover .paper-link {
  background: #3a7bd5;
  color: #ffffff;
}

.state-container {
  text-align: center;
  padding: 10rem 0;
  color: #94a3b8;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f1f5f9;
  border-top-color: #3182ce;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1.5rem;
}

@keyframes spin { to { transform: rotate(360deg); } }

@media (max-width: 1200px) {
  .content-grid { grid-template-columns: 1fr; }
  .sidebar-content { position: static; }
}
</style>
