import axios from "axios";

const client = axios.create({
  baseURL:  "http://localhost:8080",
  withCredentials: false,
});

export default client;
