import { Row, Col, Empty } from 'antd';
import { DatabaseOutlined } from '@ant-design/icons';
import { Connection, ConnectionTestResult } from '../../types/connection';
import { ConnectionCard } from './ConnectionCard';

interface ConnectionListProps {
  connections: Connection[];
  onDelete: (id: number) => Promise<boolean>;
  onTest: (id: number) => Promise<ConnectionTestResult | null>;
}

export const ConnectionList: React.FC<ConnectionListProps> = ({
  connections,
  onDelete,
  onTest,
}) => {
  if (connections.length === 0) {
    return (
      <Empty
        image={<DatabaseOutlined style={{ fontSize: '64px', color: '#d9d9d9' }} />}
        description="No database connections yet"
      >
        <p>Click "Add Connection" to create your first database connection.</p>
      </Empty>
    );
  }

  return (
    <Row gutter={[16, 16]}>
      {connections.map((connection) => (
        <Col xs={24} sm={12} md={8} lg={6} key={connection.id}>
          <ConnectionCard
            connection={connection}
            onDelete={onDelete}
            onTest={onTest}
          />
        </Col>
      ))}
    </Row>
  );
};
