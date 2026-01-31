import axios from 'axios';

const API = axios.create({
    baseURL: 'http://localhost:8000/api/',
});

export const uploadFile = (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return API.post('upload/', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
};

export const getHistory = () => API.get('history/');
export const getSummary = (id) => API.get(id ? `summary/${id}/` : 'summary/');
export const getReportUrl = (id) => `http://localhost:8000/api/report/${id}`; // Direct link
export const deleteDataset = (id) => API.delete(`delete/${id}/`);

export default API;
