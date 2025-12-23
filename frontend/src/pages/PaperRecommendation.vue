<template>
  <div class="recommendation-container">
    <header class="page-header">
      <h1 class="page-title">논문 추천</h1>
      <p class="page-subtitle">
        관심 있는 주제의 유튜브 영상이나 PDF를 업로드하여 관련 논문을
        추천받으세요.
      </p>
    </header>

    <div class="input-section">
      <!-- YouTube Link Input -->
      <div class="input-card">
        <h3>YouTube 링크</h3>
        <div class="input-group">
          <input
            v-model="youtubeLink"
            type="text"
            placeholder="YouTube 영상 링크를 입력하세요"
            class="url-input"
          />
          <button
            @click="submitYoutube"
            class="action-button"
            :disabled="!youtubeLink || isLoading"
          >
            {{ isLoading ? "분석 중..." : "분석 및 추천" }}
          </button>
        </div>
      </div>

      <!-- Video Embed (if present) -->
      <div v-if="currentYoutubeId" class="input-card">
        <h3>영상</h3>
        <div class="video-embed">
          <iframe
            :src="`https://www.youtube.com/embed/${currentYoutubeId}`"
            width="100%"
            height="360"
            frameborder="0"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowfullscreen
          ></iframe>
        </div>
      </div>

      <!-- Recommendations Display -->
      <div v-if="videoSummaryHtml" class="input-card summary-card">
        <div class="card-header">
          <h3>📑 영상 핵심 요약</h3>
        </div>
        <div class="markdown-content" v-html="videoSummaryHtml"></div>
      </div>

      <div v-if="recommendations.length > 0" class="recommendations-section">
        <h3>추천 논문</h3>
        <div class="recommendations-grid">
          <div
            v-for="paper in recommendations"
            :key="paper.id"
            class="paper-card"
          >
            <h4>{{ paper.title }}</h4>
            <p class="authors">{{ paper.authors }}</p>
            <p class="summary">{{ paper.summary.substring(0, 150) }}...</p>
            <button class="paper-link" @click="goToPaper(paper.id)">
              논문 보기
            </button>
          </div>
        </div>
      </div>

      <div class="divider">또는</div>

      <!-- PDF Upload -->
      <div class="input-card">
        <h3>PDF 업로드</h3>
        <div
          class="upload-area"
          @dragover.prevent
          @drop.prevent="handleFileDrop"
        >
          <input
            type="file"
            ref="fileInput"
            accept=".pdf"
            class="file-input"
            @change="handleFileSelect"
            style="display: none"
          />
          <div class="upload-placeholder" @click="$refs.fileInput.click()">
            <span v-if="!selectedFile"
              >PDF 파일을 드래그하거나 클릭하여 업로드하세요</span
            >
            <span v-else class="file-name">{{ selectedFile.name }}</span>
          </div>
          <button
            v-if="selectedFile"
            @click="submitPdf"
            class="action-button mt-2"
          >
            분석 및 추천
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from "vue";
import { useRouter } from "vue-router";
import { marked } from "marked";
import DOMPurify from "dompurify";
import {
  createVideo,
  extractTranscript,
  getVideoSummary,
  getVideoRecommendations,
} from "@/services/videoService";
import {
  uploadDocument,
  extractText,
  getDocumentSummary,
  getDocumentRecommendations as getDocRecommendations,
} from "@/services/documentService";

const youtubeLink = ref("");
const selectedFile = ref(null);
const fileInput = ref(null);
const isLoading = ref(false);
const recommendations = ref([]);
const videoSummary = ref(null);
const router = useRouter();
const currentYoutubeId = ref(null);

const videoSummaryHtml = computed(() => {
  if (!videoSummary.value) return null;
  try {
    const rawHtml = marked.parse(videoSummary.value);
    return DOMPurify.sanitize(rawHtml);
  } catch (e) {
    console.error("Failed to render markdown", e);
    return null;
  }
});

import { getActivityHistory } from "@/services/authService";

const submitYoutube = async () => {
  if (!youtubeLink.value) return;

  isLoading.value = true;
  recommendations.value = [];

  try {
    // 1) 비디오 등록
    const videoData = await createVideo({
      url: youtubeLink.value,
      extract_transcript: true,
    });

    const videoObj = videoData?.id ? videoData : videoData?.video ? videoData.video : null;
    const videoId = videoObj?.id;
    if (!videoId) throw new Error("비디오 ID를 찾을 수 없습니다.");

    // 2) 자막 추출 재요청(동기 처리)
    await extractTranscript(videoId);

    // 3) 요약 생성/조회
    const summaryResp = await getVideoSummary(videoId, "basic");
    videoSummary.value = summaryResp?.content || null;

    // 4) 추천 요청 (이 과정에서 백엔드가 ActivityHistory를 생성함)
    const recs = await getVideoRecommendations(videoId, "basic");
    recommendations.value = recs;

    // 5) 최신 ActivityHistory(방금 생성된 세션)로 리다이렉트
    // 백엔드에서 recommend_papers 호출 시 세션이 생성되므로, 잠시 후 조회하면 가장 최신 항목입니다.
    setTimeout(async () => {
      try {
        const historyList = await getActivityHistory(1);
        if (historyList && historyList.length > 0) {
          const latest = historyList[0];
          // 타입 체크 없이 바로 이동하거나, 안전하게 체크
          if (latest.activity_type === 'recommendation_session') {
            window.dispatchEvent(new Event("activity_updated")); // 사이드바 갱신
            router.push(`/history/${latest.id}`);
          } else {
             // 혹시 다른 활동이 있었다면 경고
             console.warn("Latest activity is not recommendation_session:", latest);
             router.push(`/history/${latest.id}`); // 그래도 이동
          }
        }
      } catch (e) {
        console.error("Failed to fetch recent history", e);
      }
    }, 500);

  } catch (err) {
    console.error(err);
    const msg =
      err?.response?.data?.detail ||
      err.message ||
      "추천 생성 중 오류가 발생했습니다.";
    alert(msg);
  } finally {
    isLoading.value = false;
  }
};

const handleFileSelect = (event) => {
  const file = event.target.files[0];
  if (file && file.type === "application/pdf") {
    selectedFile.value = file;
  } else {
    alert("PDF 파일만 업로드 가능합니다.");
  }
};

const handleFileDrop = (event) => {
  const file = event.dataTransfer.files[0];
  if (file && file.type === "application/pdf") {
    selectedFile.value = file;
  } else {
    alert("PDF 파일만 업로드 가능합니다.");
  }
};

const submitPdf = () => {
  if (!selectedFile.value) return;

  (async () => {
    isLoading.value = true;
    recommendations.value = [];
    videoSummary.value = null;
    currentYoutubeId.value = null;

    try {
      // 1) Upload PDF
      const uploadResp = await uploadDocument(selectedFile.value);
      const docId = uploadResp?.id;
      if (!docId) throw new Error("문서 업로드 실패: ID 없음");

      // 2) text extraction
      try {
        await extractText(docId);
      } catch (e) {
        const detail = e?.response?.data?.detail || e?.message || "";
        if (!/already extracted|이미|추출/.test(detail.toLowerCase())) {
          throw e;
        }
      }

      // 3) get summary
      const summaryResp = await getDocumentSummary(docId, "basic");
      videoSummary.value = summaryResp?.content || null;

      // 4) get recommendations (Backend logs activity)
      const recs = await getDocRecommendations(docId, "basic");
      recommendations.value = recs;

      // 5) Redirect via recent history
      setTimeout(async () => {
        try {
          const historyList = await getActivityHistory(1);
          if (historyList && historyList.length > 0) {
            const latest = historyList[0];
            if (latest.activity_type === 'recommendation_session') {
              window.dispatchEvent(new Event("activity_updated"));
              router.push(`/history/${latest.id}`);
              return;
            }
          }
        } catch (e) {
          console.error("Failed to fetch recent history", e);
        }
      }, 500);

    } catch (err) {
      console.error(err);
      const msg =
        err?.response?.data?.detail ||
        err.message ||
        "문서 처리 중 오류가 발생했습니다.";
      alert(msg);
    } finally {
      isLoading.value = false;
    }
  })();
};

const goToPaper = (id) => {
  if (!id) return;
  router.push(`/paper/${id}`);
};
</script>

<style scoped>
.recommendation-container {
  padding: 2rem;
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 3rem;
  text-align: center;
}

.page-title {
  font-size: 2rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.page-subtitle {
  color: #6c757d;
}

.input-section {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.input-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.input-card h3 {
  margin-bottom: 1rem;
  color: #2c3e50;
  font-size: 1.1rem;
}

.input-group {
  display: flex;
  gap: 1rem;
}

.url-input {
  flex: 1;
  padding: 0.75rem;
  border: 1px solid #dee2e6;
  border-radius: 6px;
  font-size: 1rem;
}

.action-button {
  padding: 0.75rem 1.5rem;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.2s;
}

.action-button:disabled {
  background-color: #a8d5c2;
  cursor: not-allowed;
}

.action-button:hover:not(:disabled) {
  background-color: #3aa876;
}

.recommendations-section {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.recommendations-section h3 {
  margin-bottom: 1.5rem;
  color: #2c3e50;
  font-size: 1.2rem;
}

.recommendations-grid {
  display: grid;
  gap: 1rem;
}

.paper-card {
  padding: 1.5rem;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  background: #f8f9fa;
}

.paper-card h4 {
  margin-bottom: 0.5rem;
  color: #2c3e50;
  font-size: 1rem;
}

.authors {
  color: #6c757d;
  font-size: 0.9rem;
  margin-bottom: 0.5rem;
}

.summary {
  color: #495057;
  font-size: 0.9rem;
  line-height: 1.4;
  margin-bottom: 1rem;
}

.paper-link {
  color: #42b983;
  text-decoration: none;
  font-weight: 500;
}

.paper-link:hover {
  text-decoration: underline;
}

.divider {
  text-align: center;
  color: #adb5bd;
  font-weight: 500;
  position: relative;
}

.divider::before,
.divider::after {
  content: "";
  position: absolute;
  top: 50%;
  width: 45%;
  height: 1px;
  background-color: #e9ecef;
}

.divider::before {
  left: 0;
}
.divider::after {
  right: 0;
}

.upload-area {
  border: 2px dashed #dee2e6;
  border-radius: 8px;
  padding: 2rem;
  text-align: center;
  cursor: pointer;
  transition: border-color 0.2s;
}

.upload-area:hover {
  border-color: #42b983;
}

.upload-placeholder {
  color: #6c757d;
}

.file-name {
  color: #2c3e50;
  font-weight: 600;
}

.mt-2 {
  margin-top: 1rem;
}
</style>
