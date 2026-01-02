import { Card, Descriptions, Button, Space, Typography } from 'antd';
import { CopyOutlined } from '@ant-design/icons';
import { Column } from '../../types/schema';
import { message } from 'antd';

const { Title } = Typography;

interface ColumnDetailsProps {
  tableName: string;
  column: Column;
}

export const ColumnDetails: React.FC<ColumnDetailsProps> = ({
  tableName,
  column,
}) => {
  const copySqlSnippet = () => {
    const snippet = `SELECT ${column.name} FROM ${tableName};`;
    navigator.clipboard.writeText(snippet);
    message.success('SQL snippet copied to clipboard');
  };

  return (
    <Card
      title={
        <Space>
          <Title level={5} style={{ margin: 0 }}>
            Column Details
          </Title>
        </Space>
      }
      extra={
        <Button
          size="small"
          icon={<CopyOutlined />}
          onClick={copySqlSnippet}
        >
          Copy SQL
        </Button>
      }
    >
      <Descriptions column={1} size="small">
        <Descriptions.Item label="Table">{tableName}</Descriptions.Item>
        <Descriptions.Item label="Column">{column.name}</Descriptions.Item>
        <Descriptions.Item label="Data Type">{column.data_type}</Descriptions.Item>
        <Descriptions.Item label="Nullable">
          {column.is_nullable ? 'Yes' : 'No'}
        </Descriptions.Item>
        {column.default_value && (
          <Descriptions.Item label="Default">
            {column.default_value}
          </Descriptions.Item>
        )}
      </Descriptions>
    </Card>
  );
};
