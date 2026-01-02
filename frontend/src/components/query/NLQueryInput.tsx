import { useState } from 'react';
import { Card, Input, Button, Space, Typography, Alert } from 'antd';
import { SendOutlined, BulbOutlined } from '@ant-design/icons';

const { TextArea } = Input;
const { Text, Paragraph } = Typography;

interface NLQueryInputProps {
  onGenerate: (naturalLanguage: string) => void;
  loading?: boolean;
  generatedSQL?: string;
  explanation?: string;
  confidence?: string;
}

export const NLQueryInput: React.FC<NLQueryInputProps> = ({
  onGenerate,
  loading = false,
  generatedSQL,
  explanation,
  confidence,
}) => {
  const [nlQuery, setNlQuery] = useState('');

  const handleGenerate = () => {
    if (nlQuery.trim()) {
      onGenerate(nlQuery);
    }
  };

  return (
    <Card
      size="small"
      title={
        <Space>
          <BulbOutlined style={{ color: '#faad14' }} />
          <Text strong>Natural Language Query</Text>
        </Space>
      }
    >
      <Space direction="vertical" style={{ width: '100%' }} size="middle">
        <TextArea
          placeholder="Describe your query in plain English... e.g., 'Show all users who registered in the last 30 days'"
          value={nlQuery}
          onChange={(e) => setNlQuery(e.target.value)}
          rows={3}
          onPressEnter={(e) => {
            if (e.ctrlKey || e.metaKey) {
              handleGenerate();
            }
          }}
        />
        <Button
          type="primary"
          icon={<SendOutlined />}
          onClick={handleGenerate}
          loading={loading}
          disabled={!nlQuery.trim()}
        >
          Generate SQL
        </Button>

        {explanation && (
          <Alert
            message="Generated SQL Explanation"
            description={
              <div>
                <Paragraph style={{ marginBottom: 8 }}>{explanation}</Paragraph>
                {confidence && (
                  <Text type="secondary">
                    Confidence: <strong>{confidence}</strong>
                  </Text>
                )}
              </div>
            }
            type="success"
            showIcon
          />
        )}
      </Space>
    </Card>
  );
};
