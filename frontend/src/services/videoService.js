import api from "./api";

export const getVideos = async (params) => {
  const { data } = await api.get("/videos/", { params });
  return data;
};

export const getVideoDetail = async (id) => {
  const { data } = await api.get(`/videos/${id}/`);
  return data;
};

export const createVideo = async (videoData) => {
  const { data } = await api.post("/videos/", videoData);
  return data;
};

export const getVideoRecommendations = async (videoId, level = "basic") => {
  const { data } = await api.get(`/videos/${videoId}/recommend_papers/`, {
    params: { level },
  });
  return data;
};

export const getVideoSummary = async (videoId, level = "basic") => {
  // summary 엔드포인트는 GET /videos/{id}/summary/?level=...
  const { data } = await api.get(`/videos/${videoId}/summary/`, {
    params: { level },
  });
  return data;
};

export const extractTranscript = async (videoId, language = "en") => {
  const { data } = await api.post(`/videos/${videoId}/extract_transcript/`, {
    language,
  });
  return data;
};
