import { Card, Typography, Tag, Space, Button, Collapse, Modal } from 'antd';
import {
  DeleteOutlined,
  PlayCircleOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  ClockCircleOutlined,
  DatabaseOutlined,
  ExclamationCircleOutlined,
} from '@ant-design/icons';
import { HistoryItem } from '../../types/history';

const { Text, Paragraph } = Typography;
const { Panel } = Collapse;
const { confirm } = Modal;

interface QueryHistoryItemProps {
  item: HistoryItem;
  onRerun?: (sql: string, connectionId: number) => void;
  onDelete: (id: number) => Promise<boolean>;
}

export const QueryHistoryItem: React.FC<QueryHistoryItemProps> = ({
  item,
  onRerun,
  onDelete,
}) => {
  const handleDelete = () => {
    confirm({
      title: 'Delete History Item',
      icon: <ExclamationCircleOutlined />,
      content: 'Are you sure you want to delete this query from history?',
      okText: 'Delete',
      okType: 'danger',
      cancelText: 'Cancel',
      onOk: async () => {
        await onDelete(item.id);
      },
    });
  };

  const handleRerun = () => {
    if (onRerun) {
      onRerun(item.query_text, item.connection_id);
    }
  };

  return (
    <Card
      size="small"
      style={{ marginBottom: 8 }}
      extra={
        <Space>
          {onRerun && (
            <Button
              type="text"
              size="small"
              icon={<PlayCircleOutlined />}
              onClick={handleRerun}
            >
              Re-run
            </Button>
          )}
          <Button
            type="text"
            size="small"
            danger
            icon={<DeleteOutlined />}
            onClick={handleDelete}
          >
            Delete
          </Button>
        </Space>
      }
    >
      <Space direction="vertical" style={{ width: '100%' }} size="small">
        <Space wrap>
          {item.success ? (
            <Tag icon={<CheckCircleOutlined />} color="success">
              Success
            </Tag>
          ) : (
            <Tag icon={<CloseCircleOutlined />} color="error">
              Failed
            </Tag>
          )}
          <Tag color="blue">{item.query_type}</Tag>
          <Tag icon={<ClockCircleOutlined />}>{item.execution_time_ms}ms</Tag>
          {item.success && (
            <Tag icon={<DatabaseOutlined />}>{item.row_count} rows</Tag>
          )}
        </Space>

        <Collapse ghost>
          <Panel header={<Text strong>SQL Query</Text>} key="sql">
            <Paragraph
              code
              copyable
              style={{
                background: '#f5f5f5',
                padding: '8px',
                borderRadius: '4px',
                whiteSpace: 'pre-wrap',
                wordBreak: 'break-word',
              }}
            >
              {item.query_text}
            </Paragraph>
          </Panel>
        </Collapse>

        {item.error_message && (
          <Paragraph type="danger" style={{ margin: 0 }}>
            Error: {item.error_message}
          </Paragraph>
        )}

        <Text type="secondary" style={{ fontSize: '12px' }}>
          Executed: {new Date(item.executed_at).toLocaleString()}
        </Text>
      </Space>
    </Card>
  );
};
