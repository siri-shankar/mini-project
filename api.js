
// =====================================
// MEDIKIOSK - COMMON API CONNECTION
// =====================================

// Flask backend URL
const API_BASE_URL = "http://127.0.0.1:5000";

// Common function for API requests
async function apiRequest(endpoint, options = {}) {
    const isFormData = options.body instanceof FormData;

    const config = {
        ...options,
        credentials: "include",
        headers: {
            ...(isFormData ? {} : {
                "Content-Type": "application/json"
            }),
            ...options.headers
        }
    };

    let response;

    try {
        response = await fetch(
            `${API_BASE_URL}${endpoint}`,
            config
        );
    } catch (error) {
        throw new Error(
            "Cannot connect to the server. Please check whether the backend is running."
        );
    }

    const contentType = response.headers.get("content-type");

    const data = contentType?.includes("application/json")
        ? await response.json()
        : await response.text();

    if (!response.ok) {
        const message = typeof data === "object"
            ? data.message || data.error
            : data;

        throw new Error(message || "Something went wrong.");
    }

    return data;
}

// GET request
function apiGet(endpoint) {
    return apiRequest(endpoint, {
        method: "GET"
    });
}

// POST JSON request
function apiPost(endpoint, body) {
    return apiRequest(endpoint, {
        method: "POST",
        body: JSON.stringify(body)
    });
}

// Upload files using FormData
function apiUpload(endpoint, formData) {
    return apiRequest(endpoint, {
        method: "POST",
        body: formData
    });
}
