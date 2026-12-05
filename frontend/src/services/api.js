const rawBaseUrl = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
export const API_BASE_URL = rawBaseUrl.replace(/\/+$/, "");

/**
 * Extract a human-readable error message from a failed HTTP response.
 */
async function parseErrorResponse(response) {
  try {
    const data = await response.json();
    if (typeof data?.detail === "string") {
      return data.detail;
    }
    if (Array.isArray(data?.detail)) {
      return data.detail.map((item) => item.msg || JSON.stringify(item)).join("; ");
    }
    if (typeof data?.message === "string") {
      return data.message;
    }
  } catch {
    // Ignore JSON parse errors on non-JSON responses
  }
  return `Request failed with status ${response.status} (${response.statusText || "Error"}).`;
}

/**
 * Normalize network / CORS errors into actionable messages.
 */
function normalizeNetworkError(error) {
  if (error instanceof TypeError && error.message === "Failed to fetch") {
    return new Error(
      `Unable to reach the backend at ${API_BASE_URL}. Verify that FastAPI is running and CORS is enabled for this origin.`
    );
  }
  return error instanceof Error ? error : new Error("An unexpected network error occurred.");
}

/**
 * GET /health
 * Returns { status, application, version }
 */
export async function checkHealth() {
  try {
    const response = await fetch(`${API_BASE_URL}/health`, {
      method: "GET",
      headers: { Accept: "application/json" },
    });

    if (!response.ok) {
      throw new Error(await parseErrorResponse(response));
    }

    return await response.json();
  } catch (error) {
    throw normalizeNetworkError(error);
  }
}

/**
 * POST /upload
 * Uploads a single file using multipart/form-data with field name "file".
 * Supports upload progress callback (0-100).
 * Returns { filename, original_filename, file_size, content_type, message }
 */
export function uploadDocument(file, onProgress) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${API_BASE_URL}/upload`);

    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable && typeof onProgress === "function") {
        const percent = Math.round((event.loaded / event.total) * 100);
        onProgress(percent);
      }
    };

    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        try {
          resolve(JSON.parse(xhr.responseText));
        } catch {
          reject(new Error("Received an invalid JSON response from /upload."));
        }
      } else {
        let message = `Upload failed with status ${xhr.status}.`;
        try {
          const data = JSON.parse(xhr.responseText);
          if (typeof data?.detail === "string") {
            message = data.detail;
          } else if (typeof data?.message === "string") {
            message = data.message;
          }
        } catch {
          // Keep default status message
        }
        reject(new Error(message));
      }
    };

    xhr.onerror = () => {
      reject(
        new Error(
          `Network or CORS error while uploading to ${API_BASE_URL}/upload. Ensure the backend is running and CORS allows this origin.`
        )
      );
    };

    const formData = new FormData();
    formData.append("file", file);
    xhr.send(formData);
  });
}

/**
 * POST /rag/query
 * Sends { question, top_k }
 * Returns { question, answer, retrieved_chunks: [{ chunk_id, source_document, text, score }] }
 */
export async function queryRag(question, topK = 3) {
  try {
    const response = await fetch(`${API_BASE_URL}/rag/query`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify({
        question,
        top_k: topK,
      }),
    });

    if (!response.ok) {
      throw new Error(await parseErrorResponse(response));
    }

    return await response.json();
  } catch (error) {
    throw normalizeNetworkError(error);
  }
}
