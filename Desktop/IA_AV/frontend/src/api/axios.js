import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000/api",
  timeout: 10000,
});

// opcional: interceptores (debug)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error("API ERROR:", error.message);
    return Promise.reject(error);
  }
);

export default api;