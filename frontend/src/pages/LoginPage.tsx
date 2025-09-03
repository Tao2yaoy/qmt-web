import React, { useState, useEffect } from 'react';
import { Form, Input, Button, Card, Alert, Typography } from 'antd';
import { UserOutlined, LockOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const { Title } = Typography;

interface LoginForm {
  username: string;
  password: string;
}

const LoginPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const navigate = useNavigate();
  const { login, isAuthenticated } = useAuth();

  // 监听认证状态变化 - 状态更新后由App.tsx的路由守卫处理导航
  useEffect(() => {
    if (isAuthenticated) {
      console.log('LoginPage: isAuthenticated changed to true, App.tsx will handle navigation');
    }
  }, [isAuthenticated]);

  const onFinish = async (values: LoginForm) => {
    setLoading(true);
    setError('');

    try {
      console.log('LoginPage: Starting login process');
      await login(values.username, values.password);
      console.log('LoginPage: Login completed successfully');
      setLoading(false);
    } catch (err: any) {
      console.error('LoginPage: Login failed', err);
      const errorMessage = err.response?.data?.detail || err.response?.data?.message || '登录失败，请检查用户名和密码';
      setError(errorMessage);
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <Card className="login-box">
        <Title level={2} className="login-title">
          QMT量化交易分析平台
        </Title>
        
        {error && (
          <Alert
            message={error}
            type="error"
            showIcon
            style={{ marginBottom: 24 }}
          />
        )}
        
        <Form
          name="login"
          onFinish={onFinish}
          autoComplete="off"
          className="login-form"
        >
          <Form.Item
            name="username"
            rules={[{ required: true, message: '请输入用户名!' }]}
          >
            <Input
              prefix={<UserOutlined />}
              placeholder="用户名"
              size="large"
            />
          </Form.Item>

          <Form.Item
            name="password"
            rules={[{ required: true, message: '请输入密码!' }]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="密码"
              size="large"
            />
          </Form.Item>

          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              className="login-button"
              loading={loading}
              size="large"
            >
              登录
            </Button>
          </Form.Item>
        </Form>
        
      </Card>
    </div>
  );
};

export default LoginPage;