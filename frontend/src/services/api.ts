import axios, { AxiosInstance, AxiosResponse } from 'axios';

export interface ApiResponse<T = any> {
  success: boolean;
  data: T;
  message?: string;
  code?: number;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: {
    id: number;
    username: string;
    email?: string;
  };
}

class ApiService {
  private api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
      timeout: 10000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    this.setupInterceptors();
  }

  private setupInterceptors() {
    // 请求拦截器 - 添加认证token
    this.api.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // 响应拦截器 - 处理统一错误
    this.api.interceptors.response.use(
      (response: AxiosResponse) => response,
      (error) => {
        if (error.response?.status === 401) {
          // Token过期，清除本地存储并重定向到登录页
          localStorage.removeItem('access_token');
          localStorage.removeItem('user_info');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  // 认证相关API
  async login(credentials: LoginRequest): Promise<LoginResponse> {
    const formData = new URLSearchParams();
    formData.append('username', credentials.username);
    formData.append('password', credentials.password);

    const response = await this.api.post<LoginResponse>('/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    return response.data;
  }

  async logout(): Promise<void> {
    await this.api.post('/auth/logout');
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_info');
  }

  // 健康检查
  async healthCheck(): Promise<{ status: string }> {
    const response = await this.api.get('/api/health');
    return response.data;
  }

  // 获取用户信息
  async getUserInfo(): Promise<any> {
    const response = await this.api.get('/auth/me');
    return response.data;
  }

  // 仪表板数据
  async getDashboardData(): Promise<any> {
    const response = await this.api.get('/api/trading/dashboard');
    return response.data;
  }

  // 获取交易数据
  async getTradeData(params?: any): Promise<any> {
    const response = await this.api.get('/api/trading/trades', { params });
    return response.data;
  }

  // 获取持仓数据
  async getPositionData(): Promise<any> {
    const response = await this.api.get('/api/trading/positions');
    return response.data;
  }
}

export const apiService = new ApiService();
export default apiService;