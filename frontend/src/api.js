
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(endpoint, options = {}) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, options);

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const message =
      typeof data.detail === "string"
        ? data.detail
        : `Request failed (${response.status})`;

    throw new Error(message);
  }

  return data;
}

export const api = {
  uploadRepository(file) {
    const formData = new FormData();
    formData.append("file", file);

    return request("/upload", {
      method: "POST",
      body: formData,
    });
  },

  analyzeRepository(id) {
    return request(`/analyze/${id}`, { method: "POST" });
  },

  getAnalysis(id) {
    return request(`/analysis/${id}`);
  },

  investigateBugs(id) {
    return request(`/investigate/${id}`, { method: "POST" });
  },

  getBugs(id) {
    return request(`/bugs/${id}`);
  },

  discoverTests(id) {
    return request(`/tests/discover/${id}`, { method: "POST" });
  },

  runTests(id) {
    return request(`/tests/run/${id}`, { method: "POST" });
  },

  getTestResults(id) {
    return request(`/tests/results/${id}`);
  },

  generatePatch(id, findingIndex) {
    return request(`/patch/generate/${id}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ finding_index: findingIndex }),
    });
  },

  applyPatch(id, patchId) {
    return request(`/patch/apply/${id}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ patch_id: patchId }),
    });
  },

  validatePatch(id, patchId) {
    return request(`/patch/validate/${id}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ patch_id: patchId }),
    });
  },

  generateReview(id, patchId) {
    const query = patchId
      ? `?patch_id=${encodeURIComponent(patchId)}`
      : "";

    return request(`/review/${id}${query}`, {
      method: "POST",
    });
  },
};
