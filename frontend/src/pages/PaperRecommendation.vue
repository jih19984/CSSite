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

const submitYoutube = async () => {
  if (!youtubeLink.value) return;

  isLoading.value = true;
  recommendations.value = [];

  try {
    // 1) 비디오 등록 (서버가 이미 존재하면 다른 형태로 반환할 수 있음)
    const videoData = await createVideo({
      url: youtubeLink.value,
      extract_transcript: true,
    });

    // 안전하게 video id 추출: direct id 또는 nested video 객체
    const videoObj = videoData?.id
      ? videoData
      : videoData?.video
      ? videoData.video
      : null;
    const videoId = videoObj?.id;
    if (!videoId) throw new Error("비디오 ID를 찾을 수 없습니다.");

    // 현재 유튜브 아이디 보관(임시 뷰용)
    currentYoutubeId.value = videoObj?.youtube_id || null;

    // 2) 자막 추출 재요청(동기 처리)
    await extractTranscript(videoId);

    // 3) 요약 생성/조회
    const summaryResp = await getVideoSummary(videoId, "basic");
    // summaryResp is TranscriptSummarySerializer -> { content, level, ... }
    videoSummary.value = summaryResp?.content || null;

    // 4) 추천 요청
    const recs = await getVideoRecommendations(videoId, "basic");
    recommendations.value = recs;

    // 5) 저장: 최근 기록(localStorage)에 추가하고 사이드바에 반영
    try {
      const entryId = `video-${videoId}-${Date.now()}`;
      const entry = {
        id: entryId,
        video_id: videoId,
        youtube_id: videoObj?.youtube_id || null,
        title:
          videoObj?.title ||
          `YouTube Video: ${videoObj?.youtube_id || videoId}`,
        summary: videoSummary.value,
        recommendations: recs,
        created_at: new Date().toISOString(),
      };

      const raw = localStorage.getItem("recent_history");
      let arr = [];
      if (raw) {
        try {
          arr = JSON.parse(raw);
        } catch (e) {
          arr = [];
        }
      }
      // prepend, limit to 20
      arr.unshift(entry);
      if (arr.length > 20) arr = arr.slice(0, 20);
      localStorage.setItem("recent_history", JSON.stringify(arr));
      // notify same-tab listeners
      window.dispatchEvent(new Event("recent_history_updated"));

      // 자동으로 기록 상세 페이지로 이동
      router.push(`/history/${entryId}`);
    } catch (e) {
      console.error("Failed to save recent history", e);
    }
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

      // 2) request text extraction (server may process synchronously)
      try {
        await extractText(docId);
      } catch (e) {
        // If server says text already extracted, continue; otherwise rethrow
        const detail = e?.response?.data?.detail || e?.message || "";
        if (/already extracted|이미|추출/.test(detail.toLowerCase())) {
          console.info("Text already extracted, continuing");
        } else {
          throw e;
        }
      }

      // 3) get summary
      const summaryResp = await getDocumentSummary(docId, "basic");
      videoSummary.value = summaryResp?.content || null;

      // 4) get recommendations
      const recs = await getDocRecommendations(docId, "basic");
      recommendations.value = recs;

      // 5) save history and navigate
      try {
        const entryId = `doc-${docId}-${Date.now()}`;
        const entry = {
          id: entryId,
          document_id: docId,
          title: selectedFile.value.name,
          summary: videoSummary.value,
          recommendations: recs,
          created_at: new Date().toISOString(),
        };

        const raw = localStorage.getItem("recent_history");
        let arr = [];
        if (raw) {
          try {
            arr = JSON.parse(raw);
          } catch (e) {
            arr = [];
          }
        }
        arr.unshift(entry);
        if (arr.length > 20) arr = arr.slice(0, 20);
        localStorage.setItem("recent_history", JSON.stringify(arr));
        window.dispatchEvent(new Event("recent_history_updated"));
        router.push(`/history/${entryId}`);
      } catch (e) {
        console.error("Failed to save recent history", e);
      }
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
