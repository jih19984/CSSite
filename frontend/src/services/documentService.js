import api from "./api";

export const uploadDocument = async (file) => {
  const fd = new FormData();
  fd.append("file", file);
  const { data } = await api.post("/documents/", fd, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
};

export const extractText = async (docId) => {
  const { data } = await api.post(`/documents/${docId}/extract_text/`);
  return data;
};

export const getExtractionStatus = async (docId) => {
  const { data } = await api.get(`/documents/${docId}/extraction_status/`);
  return data;
};

export const getDocumentSummary = async (docId, level = "basic") => {
  const { data } = await api.get(`/documents/${docId}/summary/`, {
    params: { level },
  });
  return data;
};

export const getDocumentRecommendations = async (docId, level = "basic") => {
  const { data } = await api.get(`/documents/${docId}/recommend_papers/`, {
    params: { level },
  });
  return data;
};
