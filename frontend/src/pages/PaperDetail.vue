<template>
  <div class="paper-detail-container" v-if="paper" data-aos="fade-in">
    <button @click="$router.back()" class="back-btn">
      <svg viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" stroke-width="2.5" fill="none">
        <line x1="19" y1="12" x2="5" y2="12"></line>
        <polyline points="12 19 5 12 12 5"></polyline>
      </svg>
      돌아가기
    </button>

    <div class="paper-header">
      <div class="header-top">
        <div class="tags">
          <span class="category-tag">{{ paper.category.name }}</span>
        </div>
        <button 
          class="bookmark-btn" 
          :class="{ active: isBookmarked }" 
          @click="handleToggleBookmark"
          title="북마크"
        >
          <svg viewBox="0 0 24 24" width="20" height="20" :fill="isBookmarked ? 'currentColor' : 'none'" stroke="currentColor" stroke-width="2">
            <path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"></path>
          </svg>
        </button>
      </div>
      <h1 class="title">{{ paper.title }}</h1>
      <p class="authors">{{ paper.authors }}</p>
      <div class="meta">
        <span class="date">{{ formatDate(paper.published_at) }}</span>
        <a :href="paper.url" target="_blank" class="arxiv-link">arXiv 원문 보기</a>
      </div>
    </div>

    <!-- Original Abstract -->
    <div class="section">
      <h2 class="section-title">Abstract</h2>
      <div class="abstract-box">
        <div class="abstract-content" v-html="renderLatex(paper.summary)"></div>
      </div>
    </div>

    <!-- AI Summary Section -->
    <div class="section">
      <div class="summary-header">
        <h2 class="section-title">AI Summary</h2>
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
        <div v-if="isGenerating" class="status-box">
          <RunningManLoader />
          <p class="generating-text">AI가 논문을 심층 분석하며 달리고 있습니다...</p>
        </div>
        <div v-else-if="currentSummary" class="markdown-body" v-html="renderedSummary"></div>
        <div v-else class="empty-status">
          <p>아직 이 난이도의 AI 요약본이 생성되지 않았습니다.</p>
          <button @click="generateSummary" class="premium-btn">
            AI 요약 생성하기
          </button>
        </div>
      </div>
    </div>

    <!-- Related Papers Section -->
    <div class="section">
      <h2 class="section-title">Related Papers</h2>
      <div v-if="isLoadingRelated" class="status-box">
        <div class="spinner-small"></div>
      </div>
      <div v-else-if="recommendations.length > 0" class="rec-grid">
        <div
          v-for="rec in recommendations"
          :key="rec.id"
          class="rec-card"
          @click="$router.push(`/paper/${rec.id}`)"
        >
          <h4 class="rec-title">{{ rec.title }}</h4>
          <p class="rec-authors">{{ rec.authors }}</p>
        </div>
      </div>
      <p v-else class="empty-status">관련된 논문을 찾을 수 없습니다.</p>
    </div>

    <!-- Comments Section -->
    <div class="section">
      <h2 class="section-title">Comments</h2>
      
      <div class="comments-list" v-if="reviews.length > 0">
        <div v-for="review in reviews" :key="review.id" class="comment-card">
          <div v-if="editingReviewId === review.id" class="edit-form">
            <div class="edit-header">
              <span class="user-name">{{ review.user.name }} (수정 중)</span>
              <div class="rating-input-small">
                <span>rating </span>
                <select v-model="editRating">
                  <option v-for="r in 5" :key="r" :value="r">{{ r }}</option>
                </select>
              </div>
            </div>
            <textarea v-model="editContent" rows="3" class="edit-textarea"></textarea>
            <div class="edit-actions">
              <button @click="updateReview(review.id)" :disabled="isUpdatingReview" class="save-btn">저장</button>
              <button @click="cancelEditReview" class="cancel-btn">취소</button>
            </div>
          </div>

          <div v-else>
            <div class="comment-header">
              <div class="user-info">
                <span class="user-name">{{ review.user.name }}</span>
                <span class="comment-date">{{ formatDate(review.created_at) }}</span>
              </div>
              <div class="rating-badge">rating {{ review.rating }}</div>
            </div>
            <p class="comment-text">{{ review.content }}</p>
            <div v-if="currentUser && currentUser.id === review.user.id" class="comment-footer">
              <div class="owner-actions">
                <button @click="startEditReview(review)" class="action-icon" title="수정">
                  <svg viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2.5" fill="none">
                    <path d="M12 20h9"></path>
                    <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path>
                  </svg>
                </button>
                <button @click="deleteReview(review.id)" class="action-icon delete" title="삭제">
                  <svg viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2.5" fill="none">
                    <polyline points="3 6 5 6 21 6"></polyline>
                    <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
      <p v-else class="empty-status">아직 작성된 코멘트가 없습니다.</p>

      <!-- Comment Form -->
      <div class="comment-form-box">
        <div class="form-header">
          <h3 class="form-title">코멘트 작성</h3>
        </div>
        <textarea 
          v-model="newComment" 
          placeholder="논문에 대한 생각이나 질문을 공유해 주세요."
          rows="3"
          class="form-textarea"
        ></textarea>
        <div class="form-footer">
          <div class="rating-selection">
            <span class="rating-label">평점</span>
            <select v-model="newRating" class="rating-select-compact">
              <option v-for="r in 5" :key="r" :value="r">{{ r }}점</option>
            </select>
          </div>
          <button @click="submitReview" :disabled="isSubmittingReview" class="submit-btn-compact">
            {{ isSubmittingReview ? '작성 중' : '등록하기' }}
          </button>
        </div>
      </div>
    </div>
  </div>
  <div v-else class="loading-state">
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
import AOS from 'aos';
import 'aos/dist/aos.css';
import RunningManLoader from '@/components/RunningManLoader.vue';

const route = useRoute();
const paper = ref(null);
const recommendations = ref([]);
const isLoadingRelated = ref(false);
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
const isGenerating = ref(false);

const levels = [
  { value: "basic", label: "Basic" },
  { value: "intermediate", label: "Intermediate" },
  { value: "advanced", label: "Advanced" },
];

const currentSummary = computed(() => {
  if (!paper.value || !paper.value.summaries) return null;
  const summaryObj = paper.value.summaries.find(s => s.level === currentLevel.value);
  return summaryObj ? summaryObj.content : null;
});

const renderedSummary = computed(() => {
  if (!currentSummary.value) return '';
  return DOMPurify.sanitize(marked.parse(currentSummary.value));
});

const generateSummary = async () => {
  if (!paper.value) return;
  isGenerating.value = true;
  try {
    const summary = await paperService.getPaperSummary(paper.value.id, currentLevel.value);
    if (!paper.value.summaries) paper.value.summaries = [];
    const idx = paper.value.summaries.findIndex(s => s.level === currentLevel.value);
    if (idx !== -1) paper.value.summaries[idx] = summary;
    else paper.value.summaries.push(summary);
  } catch (e) {
    alert("요약 생성에 실패했습니다.");
  } finally {
    isGenerating.value = false;
  }
};

const formatDate = (date) => new Date(date).toLocaleDateString();

const checkBookmarkStatus = async (id) => {
  try {
    const res = await paperService.getBookmarkedPapers();
    const bookmarks = res?.results || res || [];
    isBookmarked.value = bookmarks.some(b => b.id === Number(id));
  } catch (e) { console.error(e); }
};

const handleToggleBookmark = async () => {
  if (!paper.value) return;
  try {
    const res = await paperService.toggleBookmark(paper.value.id);
    if (res && typeof res.bookmarked !== 'undefined') isBookmarked.value = res.bookmarked;
    else await checkBookmarkStatus(paper.value.id);
  } catch (e) { alert("로그인이 필요합니다."); }
};

const loadReviews = async (id) => {
  reviews.value = await paperService.getReviews(id).catch(() => []);
};

const submitReview = async () => {
  if (!newComment.value.trim()) return;
  isSubmittingReview.value = true;
  try {
    await paperService.createReview(paper.value.id, { content: newComment.value, rating: newRating.value });
    newComment.value = "";
    await loadReviews(paper.value.id);
  } catch (e) { alert("이미 작성했거나 실패했습니다."); }
  finally { isSubmittingReview.value = false; }
};

const startEditReview = (review) => {
  editingReviewId.value = review.id;
  editContent.value = review.content;
  editRating.value = review.rating;
};

const cancelEditReview = () => { editingReviewId.value = null; };

const updateReview = async (reviewId) => {
  if (!editContent.value.trim()) return;
  isUpdatingReview.value = true;
  try {
    await paperService.updateReview(paper.value.id, reviewId, { content: editContent.value, rating: editRating.value });
    await loadReviews(paper.value.id);
    cancelEditReview();
  } finally { isUpdatingReview.value = false; }
};

const deleteReview = async (reviewId) => {
  if (confirm("리뷰를 삭제하시겠습니까?")) {
    await paperService.deleteReview(paper.value.id, reviewId);
    await loadReviews(paper.value.id);
  }
};

const loadPaper = async (id) => {
  paper.value = await paperService.getPaperDetail(id).catch(() => null);
  if (!paper.value) return;
  checkBookmarkStatus(id);
  loadReviews(id);
  isLoadingRelated.value = true;
  recommendations.value = await paperService.getRelatedPapers(id).then(r => r?.results || []).finally(() => isLoadingRelated.value = false);
};

const renderLatex = (text) => {
  if (!text) return '';
  return text.replace(/\$([^$]+)\$/g, (m, e) => katex.renderToString(e, { throwOnError: false }));
};

onMounted(() => {
  loadPaper(route.params.id);
  authService.getMe().then(u => currentUser.value = u).catch(() => null);
  AOS.init({ duration: 800 });
});

watch(() => route.params.id, (id) => id && loadPaper(id));
</script>

<style scoped>
.paper-detail-container {
  max-width: 900px;
  margin: 0 auto;
  padding: 3rem 1.5rem;
}

.back-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: none;
  border: none;
  color: #64748b;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 2.5rem;
  padding: 0.5rem 0;
  transition: color 0.2s;
}

.back-btn:hover { color: #1e293b; }

.paper-header { margin-bottom: 4rem; }

.header-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.category-tag {
  background: #f0f7ff;
  color: #1d4ed8;
  padding: 0.4rem 1rem;
  border-radius: 10px;
  font-size: 0.85rem;
  font-weight: 700;
  text-transform: uppercase;
}

.bookmark-btn {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  color: #94a3b8;
  padding: 0.6rem;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.bookmark-btn.active {
  background: #fef9c3;
  border-color: #facc15;
  color: #eab308;
}

.title {
  font-size: 2.5rem;
  font-weight: 900;
  line-height: 1.25;
  color: #1e293b;
  margin-bottom: 1rem;
  letter-spacing: -1px;
}

.authors {
  color: #64748b;
  font-size: 1.1rem;
  font-weight: 500;
  margin-bottom: 1.5rem;
}

.meta {
  display: flex;
  gap: 1.5rem;
  align-items: center;
  font-size: 0.95rem;
}

.date { color: #94a3b8; font-weight: 500; }

.arxiv-link {
  color: #3a7bd5;
  font-weight: 700;
  text-decoration: none;
  border-bottom: 1px solid transparent;
}

.arxiv-link:hover { border-color: #3a7bd5; }

.section { margin-bottom: 4.5rem; }

.section-title {
  font-size: 1.5rem;
  font-weight: 800;
  color: #1e293b;
  margin-bottom: 1.5rem;
}

.abstract-box {
  background: #ffffff;
  padding: 2.5rem;
  border-radius: 24px;
  border: 1px solid #f1f5f9;
  line-height: 1.8;
  color: #334155;
}

.summary-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.level-tabs {
  display: flex;
  background: #f1f5f9;
  padding: 0.4rem;
  border-radius: 14px;
  gap: 0.4rem;
}

.level-btn {
  border: none;
  background: none;
  padding: 0.6rem 1.2rem;
  border-radius: 10px;
  font-size: 0.9rem;
  font-weight: 700;
  color: #64748b;
  cursor: pointer;
}

.level-btn.active {
  background: #ffffff;
  color: #3a7bd5;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
}

.summary-content {
  background: #f8fafc;
  padding: 2.5rem;
  border-radius: 24px;
}

.status-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 3rem;
  gap: 1.5rem;
  color: #64748b;
}

.empty-status {
  text-align: center;
  color: #94a3b8;
  padding: 2rem;
}

.premium-btn {
  margin-top: 1.5rem;
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  color: #ffffff;
  border: none;
  padding: 1rem 2rem;
  border-radius: 12px;
  font-weight: 700;
  cursor: pointer;
}

.rec-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.5rem;
}

.rec-card {
  padding: 1.75rem;
  background: #ffffff;
  border: 1px solid #f1f5f9;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.rec-card:hover {
  border-color: #3a7bd5;
  transform: translateY(-5px);
}

.rec-title {
  font-size: 1.05rem;
  font-weight: 800;
  margin-bottom: 0.75rem;
  color: #1e293b;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.rec-authors { font-size: 0.85rem; color: #64748b; }

.comment-card {
  background: #ffffff;
  border: 1px solid #f1f5f9;
  padding: 2rem;
  border-radius: 20px;
  margin-bottom: 1.5rem;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1.25rem;
}

.user-info { display: flex; flex-direction: column; gap: 0.25rem; }

.user-name { font-weight: 800; color: #1e293b; }

.comment-date { font-size: 0.8rem; color: #94a3b8; }

.rating-badge {
  background: #f0f7ff;
  color: #3b82f6;
  padding: 0.3rem 0.6rem;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 800;
}

.comment-text { color: #334155; line-height: 1.6; }

.comment-footer {
  display: flex;
  justify-content: flex-end;
  margin-top: 1rem;
}

.owner-actions { display: flex; gap: 0.5rem; }

.action-icon {
  background: #f1f5f9;
  border: none;
  color: #64748b;
  padding: 0.5rem;
  border-radius: 8px;
  cursor: pointer;
}

.action-icon.delete:hover { background: #fee2e2; color: #ef4444; }

.comment-form-box {
  margin-top: 2rem;
  background: #ffffff;
  padding: 1.5rem;
  border-radius: 20px;
  border: 1px solid #f1f5f9;
}

.form-header { margin-bottom: 1rem; }
.form-title { font-size: 1.1rem; font-weight: 800; color: #1e293b; }

.form-textarea {
  width: 100%;
  padding: 1rem;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  margin-bottom: 1rem;
  box-sizing: border-box;
  font-family: inherit;
  font-size: 0.95rem;
  background: #f8fafc;
  resize: vertical;
}

.form-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.rating-selection {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.rating-label {
  font-size: 0.85rem;
  font-weight: 700;
  color: #64748b;
}

.rating-select-compact {
  padding: 0.4rem 0.6rem;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
  background: #ffffff;
  font-weight: 600;
  font-size: 0.85rem;
  color: #1e293b;
}

.submit-btn-compact {
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  color: #ffffff;
  border: none;
  padding: 0.6rem 1.5rem;
  border-radius: 10px;
  font-weight: 800;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.2s;
}

.submit-btn-compact:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(58, 123, 213, 0.2);
}

.spinner {
  width: 50px;
  height: 50px;
  border: 5px solid #f1f5f9;
  border-top-color: #3a7bd5;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto;
}

.spinner-small {
  width: 30px;
  height: 30px;
  border: 3px solid #f1f5f9;
  border-top-color: #3a7bd5;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin { to { transform: rotate(360deg); } }

.markdown-body :deep(p) {
  margin-bottom: 1.5rem;
  line-height: 1.8;
}

.markdown-body :deep(h1), 
.markdown-body :deep(h2),
.markdown-body :deep(h3) {
  color: #1e293b;
  margin-top: 2.5rem;
  margin-bottom: 1.25rem;
  font-weight: 800;
  border-bottom: 1px solid #f1f5f9;
  padding-bottom: 0.5rem;
}

.markdown-body :deep(ul), 
.markdown-body :deep(ol) {
  margin-bottom: 1.5rem;
  padding-left: 1.5rem;
}

.markdown-body :deep(li) {
  margin-bottom: 0.75rem;
}

.markdown-body :deep(strong) {
  color: #1e293b;
  font-weight: 700;
}
</style>
