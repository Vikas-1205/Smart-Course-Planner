import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:5000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const getCourses = async () => {
  const response = await apiClient.get('/courses/');
  return response.data;
};

export const getCourse = async (id) => {
  const response = await apiClient.get(`/courses/${id}`);
  return response.data;
};

export const getPlans = async () => {
  const response = await apiClient.get('/plans/');
  return response.data;
};

export const addCourseToPlan = async (semester, course_id) => {
  const response = await apiClient.post('/plans/', { semester, course_id });
  return response.data;
};

export const removeCourseFromPlan = async (plan_id) => {
  const response = await apiClient.delete(`/plans/${plan_id}`);
  return response.data;
};

export const askAiAdvisor = async (query, currentPlan) => {
  const response = await apiClient.post('/ai-advisor', { query, plan: currentPlan });
  return response.data;
};
