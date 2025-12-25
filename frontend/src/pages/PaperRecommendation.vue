<template>
  <div class="recommendation-container" data-aos="fade-up">
    <header class="page-header">
      <h1 class="page-title gradient-text">논문 추천</h1>
      <p class="page-subtitle">
        유튜브 영상이나 PDF 논문을 분석하여 가장 적합한 ArXiv 논문을 추천해 드립니다.
      </p>
    </header>

    <div class="main-input-card">
      <!-- Tab Switcher -->
      <div class="tab-switcher">
        <button 
          type="button"
          :class="['tab-btn', { active: activeTab === 'youtube' }]" 
          @click="setTab('youtube')"
        >
          YouTube
        </button>
        <button 
          type="button"
          :class="['tab-btn', { active: activeTab === 'pdf' }]" 
          @click="setTab('pdf')"
        >
          PDF
        </button>
      </div>

      <div class="tab-content">
        <!-- YouTube Tab -->
        <div v-show="activeTab === 'youtube'" class="tab-pane" data-aos="fade-in">
          <div class="input-wrapper">
            <input
              v-model="youtubeLink"
              type="text"
              placeholder="YouTube 영상 주소를 입력하세요"
              class="premium-input"
            />
          </div>
          <p class="tab-guide">영상의 자막과 내용을 분석하여 유사한 최신 논문을 찾아드립니다.</p>
        </div>

        <!-- PDF Tab -->
        <div v-show="activeTab === 'pdf'" class="tab-pane" data-aos="fade-in">
          <div
            class="upload-area"
            :class="{ 'has-file': selectedFile }"
            @dragover.prevent
            @drop.prevent="handleFileDrop"
            @click="$refs.fileInput.click()"
          >
            <input
              type="file"
              ref="fileInput"
              accept=".pdf"
              class="file-input"
              @change="handleFileSelect"
              style="display: none"
            />
            <div class="upload-placeholder">
              <span v-if="!selectedFile">PDF 파일을 드래그하거나 클릭하여 업로드</span>
              <span v-else class="file-chosen-name">{{ selectedFile.name }}</span>
            </div>
          </div>
          <p class="tab-guide">업로드된 논문의 핵심 개념을 파악하여 관련 연구를 추천합니다.</p>
        </div>
      </div>

      <!-- Unified Action Button -->
      <div class="action-wrapper">
        <button 
          @click="handleStartRecommendation" 
          class="premium-action-btn"
          :disabled="isLoading || (activeTab === 'youtube' ? !youtubeLink : !selectedFile)"
        >
          <span v-if="isLoading" class="spinner-inline"></span>
          {{ isLoading ? '분석 중...' : '분석 및 추천 시작하기' }}
        </button>
      </div>
    </div>

    <!-- Processing Status -->
    <div v-if="isLoading" class="processing-status" data-aos="fade-in">
        <RunningManLoader />
        <p class="processing-text">AI가 콘텐츠를 심층 분석하며 연구의 세계를 달리고 있습니다...</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import AOS from 'aos'
import 'aos/dist/aos.css'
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
import { getActivityHistory } from "@/services/authService";
import RunningManLoader from "@/components/RunningManLoader.vue";

const router = useRouter();
const activeTab = ref('youtube');
const youtubeLink = ref("");
const selectedFile = ref(null);
const fileInput = ref(null);
const isLoading = ref(false);

onMounted(() => {
    AOS.init({ duration: 800 });
})

const setTab = (tab) => {
  activeTab.value = tab;
};

const handleStartRecommendation = async () => {
    if (activeTab.value === 'youtube') {
        await submitYoutube();
    } else {
        await submitPdf();
    }
};

const submitYoutube = async () => {
  if (!youtubeLink.value) return;
  isLoading.value = true;
  try {
    const videoData = await createVideo({
      url: youtubeLink.value,
      extract_transcript: true,
    });
    const videoObj = videoData?.id ? videoData : videoData?.video ? videoData.video : null;
    const videoId = videoObj?.id;
    if (!videoId) throw new Error("비디오 ID 찾기 실패");

    await extractTranscript(videoId);
    await getVideoSummary(videoId, "basic");
    await getVideoRecommendations(videoId, "basic");

    setTimeout(async () => {
      try {
        const historyList = await getActivityHistory(1);
        if (historyList?.length > 0) {
          window.dispatchEvent(new Event("activity_updated"));
          router.push(`/history/${historyList[0].id}`);
        }
      } catch (e) {
        console.error(e);
      }
    }, 800);
  } catch (err) {
    alert(err?.response?.data?.detail || err.message || "오류 발생");
  } finally {
    isLoading.value = false;
  }
};

const handleFileSelect = (event) => {
  const file = event.target.files[0];
  if (file?.type === "application/pdf") {
    selectedFile.value = file;
  } else {
    alert("PDF 파일만 업로드 가능합니다.");
  }
};

const handleFileDrop = (event) => {
  const file = event.dataTransfer.files[0];
  if (file?.type === "application/pdf") {
    selectedFile.value = file;
  } else {
    alert("PDF 파일만 업로드 가능합니다.");
  }
};

const submitPdf = async () => {
  if (!selectedFile.value) return;
  isLoading.value = true;
  try {
    const uploadResp = await uploadDocument(selectedFile.value);
    const docId = uploadResp?.id;
    if (!docId) throw new Error("업로드 실패");

    try {
      await extractText(docId);
    } catch (e) {
      if (!/already/.test(e?.response?.data?.detail)) throw e;
    }

    await getDocumentSummary(docId, "basic");
    await getDocRecommendations(docId, "basic");

    setTimeout(async () => {
      try {
        const historyList = await getActivityHistory(1);
        if (historyList?.length > 0) {
          window.dispatchEvent(new Event("activity_updated"));
          router.push(`/history/${historyList[0].id}`);
        }
      } catch (e) {
        console.error(e);
      }
    }, 800);
  } catch (err) {
    alert(err?.response?.data?.detail || err.message || "오류 발생");
  } finally {
    isLoading.value = false;
  }
};
</script>

<style scoped>
.recommendation-container {
  padding: 5rem 1rem;
  max-width: 850px;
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
  font-size: 3rem;
  letter-spacing: -2px;
}

.page-subtitle {
  color: #64748b;
  font-size: 1.15rem;
  margin-top: 1rem;
}

.main-input-card {
  background: #ffffff;
  padding: 3.5rem;
  border-radius: 24px;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.05);
  border: 1px solid #f1f5f9;
}

.tab-switcher {
  display: flex;
  background: #f1f5f9;
  padding: 0.5rem;
  border-radius: 16px;
  margin-bottom: 3.5rem;
  gap: 0.5rem;
}

.tab-btn {
  flex: 1;
  padding: 1.1rem;
  border: none;
  background: none;
  border-radius: 12px;
  font-size: 1.05rem;
  font-weight: 700;
  color: #64748b;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  align-items: center;
  justify-content: center;
}

.tab-btn.active {
  background: #ffffff;
  color: #1e293b;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.tab-content {
  margin-bottom: 3.5rem;
  min-height: 140px;
}

.premium-input {
  width: 100%;
  padding: 1.3rem 1.6rem;
  border: 1px solid #e2e8f0;
  border-radius: 14px;
  font-size: 1.1rem;
  transition: all 0.3s ease;
  background: #f8fafc;
  box-sizing: border-box;
  color: #1e293b;
}

.premium-input:focus {
  outline: none;
  border-color: #3b82f6;
  background: #ffffff;
  box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.1);
}

.tab-guide {
  margin-top: 1.25rem;
  font-size: 0.95rem;
  color: #94a3b8;
  text-align: center;
}

.upload-area {
  border: 2px dashed #cbd5e1;
  border-radius: 16px;
  padding: 4rem 2rem;
  text-align: center;
  cursor: pointer;
  background: #f8fafc;
  transition: all 0.3s ease;
}

.upload-area:hover, .upload-area.has-file {
  border-color: #3b82f6;
  background: #f0f9ff;
}

.file-chosen-name {
  color: #1e293b;
  font-weight: 700;
  font-size: 1.15rem;
}

.premium-action-btn {
  width: 100%;
  padding: 1.4rem;
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  color: #ffffff;
  border: none;
  border-radius: 14px;
  font-weight: 800;
  cursor: pointer;
  font-size: 1.25rem;
  transition: all 0.3s ease;
  box-shadow: 0 10px 20px -5px rgba(58, 123, 213, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1rem;
}

.premium-action-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 15px 30px -5px rgba(58, 123, 213, 0.4);
  filter: brightness(1.05);
}

.premium-action-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.processing-status {
  margin-top: 3.5rem;
  text-align: center;
  color: #3b82f6;
  font-weight: 700;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1.5rem;
}

.processing-text {
  font-size: 1.15rem;
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.spinner-inline {
  width: 20px;
  height: 20px;
  border: 3px solid rgba(255, 255, 255, 0.2);
  border-top-color: #ffffff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@media (max-width: 640px) {
  .main-input-card {
    padding: 2.5rem 1.5rem;
  }
}
</style>
