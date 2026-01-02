import { Typography, Card, Row, Col, Statistic } from 'antd';
import { DatabaseOutlined, CodeOutlined, HistoryOutlined } from '@ant-design/icons';

const { Title, Paragraph } = Typography;

export const Dashboard: React.FC = () => {
  return (
    <div>
      <Title level={2}>Dashboard</Title>
      <Paragraph>
        Welcome to the Database Query Tool. Connect to your PostgreSQL databases,
        explore schemas, and execute queries using SQL or natural language.
      </Paragraph>

      <Row gutter={[16, 16]} style={{ marginTop: 24 }}>
        <Col xs={24} sm={12} lg={8}>
          <Card>
            <Statistic
              title="Connections"
              value={0}
              prefix={<DatabaseOutlined />}
              valueStyle={{ color: '#3f8600' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={8}>
          <Card>
            <Statistic
              title="Queries Executed"
              value={0}
              prefix={<CodeOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={8}>
          <Card>
            <Statistic
              title="Query History"
              value={0}
              prefix={<HistoryOutlined />}
              valueStyle={{ color: '#cf1322' }}
            />
          </Card>
        </Col>
      </Row>

      <Card style={{ marginTop: 24 }}>
        <Title level={4}>Getting Started</Title>
        <Paragraph>
          <ol>
            <li>Go to <strong>Connections</strong> to add your first database connection</li>
            <li>Navigate to <strong>Query Editor</strong> to start querying your data</li>
            <li>Use natural language or write SQL directly</li>
            <li>View your query <strong>History</strong> to re-run previous queries</li>
          </ol>
        </Paragraph>
      </Card>
    </div>
  );
};
