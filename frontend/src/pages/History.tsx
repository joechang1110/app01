import { Typography, Card, Select, Space, DatePicker, Button } from 'antd';
import { FilterOutlined, ReloadOutlined } from '@ant-design/icons';
import { useHistory } from '../hooks/useHistory';
import { useConnections } from '../hooks/useConnections';
import { QueryHistoryList } from '../components/history/QueryHistoryList';
import { useNavigate } from 'react-router-dom';

const { Title } = Typography;
const { RangePicker } = DatePicker;

export const History: React.FC = () => {
  const navigate = useNavigate();
  const { connections } = useConnections();
  const {
    history,
    total,
    totalPages,
    loading,
    filters,
    updateFilters,
    fetchHistory,
    deleteHistoryItem,
  } = useHistory();

  const handlePageChange = (page: number, pageSize: number) => {
    updateFilters({ page, page_size: pageSize });
  };

  const handleRerun = (sql: string, connectionId: number) => {
    // Navigate to query editor with pre-filled SQL
    navigate('/query', {
      state: { sql, connectionId },
    });
  };

  return (
    <div>
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: 24,
        }}
      >
        <Title level={2} style={{ margin: 0 }}>
          Query History
        </Title>
        <Button icon={<ReloadOutlined />} onClick={fetchHistory}>
          Refresh
        </Button>
      </div>

      <Card size="small" style={{ marginBottom: 16 }}>
        <Space wrap style={{ width: '100%' }}>
          <FilterOutlined />
          <Select
            style={{ width: 200 }}
            placeholder="Filter by connection"
            allowClear
            value={filters.connection_id}
            onChange={(value) => updateFilters({ connection_id: value, page: 1 })}
            options={[
              { label: 'All Connections', value: undefined },
              ...connections.map((conn) => ({
                label: conn.name,
                value: conn.id,
              })),
            ]}
          />
          <Select
            style={{ width: 150 }}
            placeholder="Filter by status"
            allowClear
            value={filters.success}
            onChange={(value) => updateFilters({ success: value, page: 1 })}
            options={[
              { label: 'All Status', value: undefined },
              { label: 'Success', value: true },
              { label: 'Failed', value: false },
            ]}
          />
          <Select
            style={{ width: 150 }}
            placeholder="Filter by type"
            allowClear
            value={filters.query_type}
            onChange={(value) => updateFilters({ query_type: value, page: 1 })}
            options={[
              { label: 'All Types', value: undefined },
              { label: 'Manual', value: 'manual' },
              { label: 'Generated', value: 'generated' },
            ]}
          />
        </Space>
      </Card>

      <QueryHistoryList
        items={history}
        total={total}
        page={filters.page || 1}
        pageSize={filters.page_size || 20}
        loading={loading}
        onPageChange={handlePageChange}
        onRerun={handleRerun}
        onDelete={deleteHistoryItem}
      />
    </div>
  );
};
