import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api",
});

export const getStats = () => api.get("/dashboard/stats/");
export const getBatches = () => api.get("/batches/");
export const getBatch = (id) => api.get(`/batches/${id}/`);
export const getRecords = (filters = {}) => api.get("/records/", { params: filters });
export const approveRecord = (id) => api.patch(`/records/${id}/approve/`);
export const flagRecord = (id, reason) => api.patch(`/records/${id}/flag/`, { reason });

export const uploadFile = (source, file) => {
  const data = new FormData();
  data.append("file", file);
  return api.post(`/ingest/${source}/`, data, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};

export default api;
