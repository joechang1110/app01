import { useState } from 'react';
import { Card, Select, Button, Space, Spin, Empty, Input, Typography } from 'antd';
import { ReloadOutlined, SearchOutlined } from '@ant-design/icons';
import { useConnections } from '../../hooks/useConnections';
import { useSchema } from '../../hooks/useSchema';
import { TableTree } from './TableTree';

const { Title } = Typography;

interface SchemaExplorerProps {
  selectedConnectionId?: number | null;
  onConnectionChange?: (connectionId: number) => void;
}

export const SchemaExplorer: React.FC<SchemaExplorerProps> = ({
  selectedConnectionId,
  onConnectionChange,
}) => {
  const { connections } = useConnections();
  const [connectionId, setConnectionId] = useState<number | null>(
    selectedConnectionId || null
  );
  const [searchText, setSearchText] = useState('');
  const { metadata, loading, refreshSchema } = useSchema(connectionId);

  const handleConnectionChange = (value: number) => {
    setConnectionId(value);
    if (onConnectionChange) {
      onConnectionChange(value);
    }
  };

  const filterTables = (tables: any[]) => {
    if (!searchText) return tables;
    return tables.filter(
      (table) =>
        table.name.toLowerCase().includes(searchText.toLowerCase()) ||
        table.columns.some((col: any) =>
          col.name.toLowerCase().includes(searchText.toLowerCase())
        )
    );
  };

  return (
    <div>
      <Space direction="vertical" style={{ width: '100%' }} size="middle">
        <Card size="small">
          <Space direction="vertical" style={{ width: '100%' }} size="small">
            <Title level={5} style={{ margin: 0 }}>
              Schema Explorer
            </Title>
            <Select
              style={{ width: '100%' }}
              placeholder="Select a connection"
              value={connectionId}
              onChange={handleConnectionChange}
              options={connections.map((conn) => ({
                label: conn.name,
                value: conn.id,
              }))}
            />
            <Input
              placeholder="Search tables or columns..."
              prefix={<SearchOutlined />}
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
              allowClear
            />
            <Button
              icon={<ReloadOutlined />}
              onClick={refreshSchema}
              disabled={!connectionId}
              block
            >
              Refresh Schema
            </Button>
          </Space>
        </Card>

        {loading ? (
          <div style={{ textAlign: 'center', padding: '50px 0' }}>
            <Spin size="large" />
            <p style={{ marginTop: 16 }}>Loading schema...</p>
          </div>
        ) : !metadata ? (
          <Empty description="Select a connection to view schema" />
        ) : (
          <Card size="small" bodyStyle={{ padding: 8 }}>
            <TableTree
              tables={filterTables(metadata.schema.tables || [])}
              views={filterTables(metadata.schema.views || [])}
            />
          </Card>
        )}
      </Space>
    </div>
  );
};
