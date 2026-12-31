const API_BASE =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api/v1";

export function getStoredTokens() {
  return {
    accessToken: localStorage.getItem("mm_access_token"),
    refreshToken: localStorage.getItem("mm_refresh_token"),
  };
}

export function setStoredTokens(accessToken, refreshToken) {
  localStorage.setItem("mm_access_token", accessToken);
  localStorage.setItem("mm_refresh_token", refreshToken);
}

export function clearStoredTokens() {
  localStorage.removeItem("mm_access_token");
  localStorage.removeItem("mm_refresh_token");
}

async function tryRefreshToken() {
  const { refreshToken } = getStoredTokens();
  if (!refreshToken) return null;

  const res = await fetch(`${API_BASE}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });

  if (!res.ok) {
    clearStoredTokens();
    return null;
  }

  const data = await res.json();
  setStoredTokens(data.access_token, data.refresh_token);
  return data.access_token;
}

export async function apiRequest(path, options = {}, allowRetry = true) {
  const { accessToken } = getStoredTokens();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  if (accessToken) {
    headers.Authorization = `Bearer ${accessToken}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 401 && allowRetry && !path.startsWith("/auth/")) {
    const newToken = await tryRefreshToken();
    if (newToken) {
      return apiRequest(path, options, false);
    }
  }

  const isJson = response.headers
    .get("content-type")
    ?.includes("application/json");
  const data = isJson ? await response.json() : null;

  if (!response.ok) {
    const detail = Array.isArray(data?.detail)
      ? data.detail.map((e) => e.msg).join(", ")
      : data?.detail || "Request failed";
    throw new Error(detail);
  }

  return data;
}