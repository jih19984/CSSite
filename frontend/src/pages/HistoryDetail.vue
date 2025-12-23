<template>
  <div class="history-detail-container">
    <header>
      <h1>{{ item?.title || "기록 상세" }}</h1>
      <p class="meta">{{ item?.created_at }}</p>
    </header>

    <section v-if="item">
      <div v-if="item.youtube_id" class="input-card">
        <h3>영상</h3>
        <div class="video-embed">
          <iframe
            :src="`https://www.youtube.com/embed/${item.youtube_id}`"
            width="100%"
            height="360"
            frameborder="0"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowfullscreen
          ></iframe>
        </div>
      </div>
      <h2>요약</h2>
      <div class="summary" v-if="summaryHtml" v-html="summaryHtml"></div>

      <h2 v-if="item.recommendations && item.recommendations.length">
        추천 논문
      </h2>
      <div class="recommendations-grid" v-if="item.recommendations">
        <div
          v-for="paper in item.recommendations"
          :key="paper.id"
          class="paper-card"
        >
          <h4>{{ paper.title }}</h4>
          <p class="authors">{{ paper.authors }}</p>
          <p class="summary">
            {{ paper.summary ? paper.summary.substring(0, 150) + "..." : "" }}
          </p>
          <button class="paper-link" @click="goToPaper(paper.id)">
            논문 보기
          </button>
        </div>
      </div>
    </section>

    <section v-else>
      <p>요청하신 기록을 찾을 수 없습니다.</p>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { marked } from "marked";
import DOMPurify from "dompurify";

const route = useRoute();
const router = useRouter();
const item = ref(null);

onMounted(() => {
  const id = route.params.id;
  if (!id) return;
  const raw = localStorage.getItem("recent_history");
  if (!raw) return;
  try {
    const arr = JSON.parse(raw);
    const found = arr.find((x) => x.id === id);
    if (found) {
      item.value = found;
    }
  } catch (e) {
    console.error("Failed parse recent_history", e);
  }
});

const summaryHtml = computed(() => {
  const s = item.value?.summary;
  if (!s) return null;
  try {
    return DOMPurify.sanitize(marked.parse(s));
  } catch (e) {
    console.error("Failed to render markdown", e);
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
  max-width: 900px;
  margin: 0 auto;
}
.meta {
  color: #6c757d;
  margin-bottom: 1rem;
}
.summary {
  white-space: pre-wrap;
  background: #fff;
  padding: 1rem;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}
.recommendations-grid {
  display: grid;
  gap: 1rem;
  margin-top: 1rem;
}
.paper-card {
  padding: 1rem;
  border-radius: 8px;
  background: #f8f9fa;
  border: 1px solid #e9ecef;
}
.paper-link {
  color: #42b983;
}
</style>
