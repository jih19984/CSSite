<template>
  <div class="paper-detail-container" v-if="paper">
    <button @click="$router.back()" class="back-btn">← 돌아가기</button>

    <div class="paper-header">
      <div class="header-top">
        <div class="tags">
          <span class="category">{{ paper.category.name }}</span>
        </div>
        <button 
          class="bookmark-btn" 
          :class="{ active: isBookmarked }" 
          @click="handleToggleBookmark"
          title="북마크"
        >
          <span class="star-icon">★</span>
        </button>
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
      <h2>관련 논문 (Related Papers)</h2>
      <div v-if="isLoadingRelated" class="loading-text">
        <p>관련 논문을 불러오는 중...</p>
      </div>
      <div v-else-if="recommendations.length > 0" class="rec-grid">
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
      <p v-else class="no-data">관련된 논문이 없습니다.</p>
    </div>

    <!-- Comments Section -->
    <div class="section comments-section">
      <h2>Comments</h2>
      
      <!-- Comment List -->
      <div class="comments-list" v-if="reviews.length > 0">
        <div v-for="review in reviews" :key="review.id" class="comment-card">
          <!-- Edit Mode -->
          <div v-if="editingReviewId === review.id" class="edit-form">
            <div class="edit-header">
              <span class="user-name">{{ review.user.name }} (수정 중)</span>
              <div class="rating-input-small">
                <span>평점: </span>
                <select v-model="editRating">
                  <option v-for="r in 5" :key="r" :value="r">{{ r }}점</option>
                </select>
              </div>
            </div>
            <textarea v-model="editContent" rows="3" class="edit-textarea"></textarea>
            <div class="edit-actions">
              <button @click="updateReview(review.id)" :disabled="isUpdatingReview" class="save-btn">저장</button>
              <button @click="cancelEditReview" class="cancel-btn">취소</button>
            </div>
          </div>

          <!-- Display Mode -->
          <div v-else>
            <div class="comment-header">
              <span class="user-name">{{ review.user.name }}</span>
              <span class="comment-date">{{ formatDate(review.created_at) }}</span>
              <div class="rating-badge">★ {{ review.rating }}</div>
              
              <!-- Owner Actions -->
              <div v-if="currentUser && currentUser.id === review.user.id" class="owner-actions">
                <button @click="startEditReview(review)" class="action-btn edit" title="수정">✎</button>
                <button @click="deleteReview(review.id)" class="action-btn delete" title="삭제">🗑️</button>
              </div>
            </div>
            <p class="comment-text">{{ review.content }}</p>
          </div>
        </div>
      </div>
      <p v-else class="no-comments">아직 작성된 코멘트가 없습니다.</p>

      <!-- Comment Form -->
      <div class="comment-form-box">
        <h3>코멘트 작성하기</h3>
        <div class="rating-input">
          <span>평점: </span>
          <select v-model="newRating">
            <option v-for="r in 5" :key="r" :value="r">{{ r }}점</option>
          </select>
        </div>
        <textarea 
          v-model="newComment" 
          placeholder="논문에 대한 생각이나 질문을 남겨주세요."
          rows="3"
        ></textarea>
        <button @click="submitReview" :disabled="isSubmittingReview" class="submit-btn">
          {{ isSubmittingReview ? '작성 중...' : '등록' }}
        </button>
      </div>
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
import * as authService from "@/services/authService";
import katex from 'katex';
import 'katex/dist/katex.min.css';
import { marked } from 'marked';
import DOMPurify from 'dompurify';

const route = useRoute();
const recommendations = ref([]);
const isLoadingRelated = ref(false);

const paper = ref(null);
const isBookmarked = ref(false);
const reviews = ref([]);
const newComment = ref("");
const newRating = ref(5);
const isSubmittingReview = ref(false);
const currentLevel = ref("basic");
const currentUser = ref(null);
const editingReviewId = ref(null);
const editContent = ref("");
const editRating = ref(5);
const isUpdatingReview = ref(false);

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

// Bookmarks & Reviews Logic
const checkBookmarkStatus = async (id) => {
  try {
    // 현재는 API가 '북마크 리스트'만 줌. 개별 체크 API가 없으면 리스트를 가져와서 확인해야 함.
    const res = await paperService.getBookmarkedPapers();
    
    // Handle pagination (if API returns { count, results })
    const bookmarks = res && res.results ? res.results : res;
    
    isBookmarked.value = bookmarks.some(b => b.id === Number(id));
  } catch (e) {
    console.error("Failed to check bookmark status", e);
  }
};

const handleToggleBookmark = async () => {
  if (!paper.value) return;
  try {
    const res = await paperService.toggleBookmark(paper.value.id);
    if (res && typeof res.bookmarked !== 'undefined') {
      isBookmarked.value = res.bookmarked;
    } else {
      // Fallback if API response is not consistent
      await checkBookmarkStatus(paper.value.id);
    }
  } catch (e) {
    console.error("Toggle bookmark failed", e);
    alert("로그인이 필요합니다.");
  }
};

const loadReviews = async (id) => {
  try {
    reviews.value = await paperService.getReviews(id);
  } catch (e) {
    console.error("Failed to load reviews", e);
  }
};

const submitReview = async () => {
  if (!newComment.value.trim()) return;
  isSubmittingReview.value = true;
  try {
    const reviewData = {
      content: newComment.value,
      rating: newRating.value
    };
    await paperService.createReview(paper.value.id, reviewData);
    newComment.value = "";
    await loadReviews(paper.value.id); // Reload reviews
  } catch (e) {
    console.error("Review submission failed", e);
    alert("리뷰 작성에 실패했거나 이미 작성하셨습니다.");
  } finally {
    isSubmittingReview.value = false;
  }
};

const startEditReview = (review) => {
  editingReviewId.value = review.id;
  editContent.value = review.content;
  editRating.value = review.rating;
};

const cancelEditReview = () => {
  editingReviewId.value = null;
  editContent.value = "";
  editRating.value = 5;
};

const updateReview = async (reviewId) => {
  if (!editContent.value.trim()) return;
  isUpdatingReview.value = true;
  try {
    const reviewData = {
      content: editContent.value,
      rating: editRating.value
    };
    await paperService.updateReview(paper.value.id, reviewId, reviewData);
    await loadReviews(paper.value.id);
    cancelEditReview();
  } catch (e) {
    console.error("Failed to update review", e);
    alert("리뷰 수정에 실패했습니다.");
  } finally {
    isUpdatingReview.value = false;
  }
};

const deleteReview = async (reviewId) => {
  if (!confirm("정말로 이 리뷰를 삭제하시겠습니까?")) return;
  try {
    await paperService.deleteReview(paper.value.id, reviewId);
    await loadReviews(paper.value.id);
  } catch (e) {
    console.error("Failed to delete review", e);
    alert("리뷰 삭제에 실패했습니다.");
  }
};

const fetchCurrentUser = async () => {
  if (authService.isAuthenticated()) {
    try {
      currentUser.value = await authService.getMe();
    } catch (e) {
      console.error("Failed to fetch user info", e);
    }
  }
};

const loadPaper = async (id) => {
  try {
    paper.value = null;
    recommendations.value = [];
    paper.value = await paperService.getPaperDetail(id);
    
    // Load additional data
    await checkBookmarkStatus(id);
    await loadReviews(id);
    
    // Fetch related papers
    isLoadingRelated.value = true;
    try {
      const recData = await paperService.getRelatedPapers(id);
      if (recData && recData.results) {
        recommendations.value = recData.results;
      } else {
        recommendations.value = [];
      }
    } catch (e) {
      console.error("Failed to load related papers", e);
    } finally {
      isLoadingRelated.value = false;
    }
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
  fetchCurrentUser();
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
/* Bookmark Styles */
.header-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.bookmark-btn {
  background: none;
  border: 1px solid #e9ecef;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.bookmark-btn .star-icon {
  font-size: 1.5rem;
  color: #dee2e6;
  line-height: 1;
}

.bookmark-btn.active {
  border-color: #ffd43b;
  background-color: #fff9db;
}

.bookmark-btn.active .star-icon {
  color: #fcc419;
}

.bookmark-btn:hover {
  transform: scale(1.1);
}

/* Review Styles */
.comments-section {
  margin-top: 4rem;
  padding-top: 2rem;
  border-top: 1px solid #e9ecef;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-bottom: 2rem;
}

.comment-card {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 12px;
}

.comment-header {
  display: flex;
  gap: 1rem;
  align-items: center;
  margin-bottom: 0.5rem;
}

.user-name {
  font-weight: 600;
  color: #2c3e50;
}

.comment-date {
  font-size: 0.85rem;
  color: #adb5bd;
}

.rating-badge {
  background: #fff9db;
  color: #f08c00;
  padding: 0.2rem 0.6rem;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 600;
}

.comment-text {
  color: #495057;
  line-height: 1.5;
  margin: 0;
}

.no-comments {
  color: #868e96;
  font-style: italic;
  text-align: center;
  padding: 2rem;
  background: #f8f9fa;
  border-radius: 8px;
}

.comment-form-box {
  background: white;
  border: 1px solid #e9ecef;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.comment-form-box h3 {
  margin-top: 0;
  margin-bottom: 1rem;
  font-size: 1.1rem;
}

.rating-input {
  margin-bottom: 1rem;
}

.rating-input select {
  padding: 0.3rem;
  border-radius: 4px;
  border: 1px solid #ced4da;
}

.comment-form-box textarea {
  width: 100%;
  padding: 1rem;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  resize: vertical;
  margin-bottom: 1rem;
  font-family: inherit;
}

.comment-form-box textarea:focus {
  outline: none;
  border-color: #42b883;
}

.submit-btn {
  background: #228be6;
  color: white;
  border: none;
  padding: 0.7rem 1.5rem;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  float: right;
}

.submit-btn:disabled {
  background: #a5d8ff;
  cursor: not-allowed;
}

/* Edit Mode Styles */
.owner-actions {
  margin-left: auto;
  display: flex;
  gap: 0.5rem;
}

.action-btn {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 1.1rem;
  padding: 0.2rem;
  opacity: 0.6;
  transition: opacity 0.2s;
}

.action-btn:hover {
  opacity: 1;
}

.action-btn.edit:hover {
  color: #228be6;
}

.action-btn.delete:hover {
  color: #fa5252;
}

.edit-form {
  background: white;
  padding: 1rem;
  border-radius: 8px;
  border: 1px solid #42b883;
}

.edit-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.rating-input-small select {
  padding: 0.2rem;
  border-radius: 4px;
  border: 1px solid #ced4da;
}

.edit-textarea {
  width: 100%;
  padding: 0.8rem;
  border: 1px solid #e9ecef;
  border-radius: 6px;
  margin-bottom: 1rem;
  font-family: inherit;
  resize: vertical;
}

.edit-textarea:focus {
  outline: none;
  border-color: #42b883;
}

.edit-actions {
  display: flex;
  gap: 0.5rem;
  justify-content: flex-end;
}

.save-btn {
  background: #42b883;
  color: white;
  border: none;
  padding: 0.4rem 1rem;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
}

.cancel-btn {
  background: #e9ecef;
  color: #495057;
  border: none;
  padding: 0.4rem 1rem;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
}

</style>
