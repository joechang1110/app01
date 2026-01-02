import { useState } from 'react';
import { Card, Button, Space, Typography, Tag, Modal, Spin } from 'antd';
import {
  DatabaseOutlined,
  DeleteOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons';
import { Connection, ConnectionTestResult } from '../../types/connection';

const { Text, Paragraph } = Typography;
const { confirm } = Modal;

interface ConnectionCardProps {
  connection: Connection;
  onDelete: (id: number) => Promise<boolean>;
  onTest: (id: number) => Promise<ConnectionTestResult | null>;
}

export const ConnectionCard: React.FC<ConnectionCardProps> = ({
  connection,
  onDelete,
  onTest,
}) => {
  const [testResult, setTestResult] = useState<ConnectionTestResult | null>(null);
  const [testing, setTesting] = useState(false);

  const handleTest = async () => {
    setTesting(true);
    const result = await onTest(connection.id);
    setTestResult(result);
    setTesting(false);
  };

  const handleDelete = () => {
    confirm({
      title: 'Delete Connection',
      icon: <ExclamationCircleOutlined />,
      content: `Are you sure you want to delete "${connection.name}"? This action cannot be undone.`,
      okText: 'Delete',
      okType: 'danger',
      cancelText: 'Cancel',
      onOk: async () => {
        await onDelete(connection.id);
      },
    });
  };

  return (
    <Card
      hoverable
      actions={[
        <Button
          key="test"
          type="text"
          icon={<ThunderboltOutlined />}
          onClick={handleTest}
          loading={testing}
        >
          Test
        </Button>,
        <Button
          key="delete"
          type="text"
          danger
          icon={<DeleteOutlined />}
          onClick={handleDelete}
        >
          Delete
        </Button>,
      ]}
    >
      <Space direction="vertical" style={{ width: '100%' }} size="small">
        <Space>
          <DatabaseOutlined style={{ fontSize: '24px', color: '#1890ff' }} />
          <Text strong style={{ fontSize: '16px' }}>
            {connection.name}
          </Text>
        </Space>

        <Tag color="blue">{connection.db_type.toUpperCase()}</Tag>

        {testResult && (
          <Space>
            {testResult.success ? (
              <CheckCircleOutlined style={{ color: '#52c41a' }} />
            ) : (
              <ExclamationCircleOutlined style={{ color: '#ff4d4f' }} />
            )}
            <Text type={testResult.success ? 'success' : 'danger'}>
              {testResult.success
                ? `Connected (${testResult.latency_ms}ms)`
                : 'Connection failed'}
            </Text>
          </Space>
        )}

        <Paragraph type="secondary" style={{ fontSize: '12px', margin: 0 }}>
          Created: {new Date(connection.created_at).toLocaleDateString()}
        </Paragraph>
      </Space>

      {testing && (
        <div style={{ textAlign: 'center', marginTop: 16 }}>
          <Spin size="small" />
          <Text type="secondary" style={{ marginLeft: 8 }}>
            Testing connection...
          </Text>
        </div>
      )}
    </Card>
  );
};
