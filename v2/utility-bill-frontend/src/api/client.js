import axios from "axios";

// Use Vite env var if set; fallback to localhost:8080
const baseURL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8080";

const client = axios.create({
  baseURL,
  withCredentials: false,
});

export default client;
