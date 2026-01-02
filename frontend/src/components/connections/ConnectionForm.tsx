import { Form, Input, InputNumber, Button, Space } from 'antd';
import { ConnectionFormData } from '../../types/connection';

interface ConnectionFormProps {
  onSubmit: (values: ConnectionFormData) => Promise<boolean>;
  onCancel: () => void;
  loading?: boolean;
}

export const ConnectionForm: React.FC<ConnectionFormProps> = ({
  onSubmit,
  onCancel,
  loading = false,
}) => {
  const [form] = Form.useForm();

  const handleSubmit = async (values: any) => {
    const formData: ConnectionFormData = {
      ...values,
      db_type: 'postgresql', // Only PostgreSQL supported in MVP
    };
    const success = await onSubmit(formData);
    if (success) {
      form.resetFields();
    }
  };

  return (
    <Form
      form={form}
      layout="vertical"
      onFinish={handleSubmit}
      initialValues={{
        port: 5432,
      }}
    >
      <Form.Item
        label="Connection Name"
        name="name"
        rules={[
          { required: true, message: 'Please enter a connection name' },
          { min: 3, message: 'Name must be at least 3 characters' },
        ]}
      >
        <Input placeholder="My PostgreSQL Database" />
      </Form.Item>

      <Form.Item
        label="Host"
        name="host"
        rules={[{ required: true, message: 'Please enter the database host' }]}
      >
        <Input placeholder="localhost or IP address" />
      </Form.Item>

      <Form.Item
        label="Port"
        name="port"
        rules={[{ required: true, message: 'Please enter the port' }]}
      >
        <InputNumber min={1} max={65535} style={{ width: '100%' }} />
      </Form.Item>

      <Form.Item
        label="Database Name"
        name="database"
        rules={[{ required: true, message: 'Please enter the database name' }]}
      >
        <Input placeholder="mydatabase" />
      </Form.Item>

      <Form.Item
        label="Username"
        name="username"
        rules={[{ required: true, message: 'Please enter the username' }]}
      >
        <Input placeholder="postgres" />
      </Form.Item>

      <Form.Item
        label="Password"
        name="password"
        rules={[{ required: true, message: 'Please enter the password' }]}
      >
        <Input.Password placeholder="Enter password" />
      </Form.Item>

      <Form.Item>
        <Space>
          <Button type="primary" htmlType="submit" loading={loading}>
            Add Connection
          </Button>
          <Button onClick={onCancel}>Cancel</Button>
        </Space>
      </Form.Item>
    </Form>
  );
};
