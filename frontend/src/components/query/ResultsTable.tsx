import { Table, Card, Typography, Space, Tag, Alert } from 'antd';
import { ClockCircleOutlined, DatabaseOutlined } from '@ant-design/icons';
import { QueryResult } from '../../types/query';

const { Text } = Typography;

interface ResultsTableProps {
  result: QueryResult | null;
  error?: string | null;
  loading?: boolean;
}

export const ResultsTable: React.FC<ResultsTableProps> = ({
  result,
  error,
  loading = false,
}) => {
  if (error) {
    return (
      <Alert
        message="Query Error"
        description={error}
        type="error"
        showIcon
        style={{ marginTop: 16 }}
      />
    );
  }

  if (!result && !loading) {
    return (
      <Card style={{ marginTop: 16 }}>
        <Text type="secondary">Execute a query to see results</Text>
      </Card>
    );
  }

  if (!result) {
    return null;
  }

  // Convert result data to table format
  const columns = result.columns.map((col) => ({
    title: col,
    dataIndex: col,
    key: col,
    ellipsis: true,
    width: 150,
  }));

  const dataSource = result.rows.map((row, index) => {
    const rowData: any = { key: index };
    result.columns.forEach((col, colIndex) => {
      rowData[col] = row[colIndex];
    });
    return rowData;
  });

  return (
    <Card
      title={
        <Space>
          <DatabaseOutlined />
          <Text strong>Query Results</Text>
        </Space>
      }
      extra={
        <Space>
          <Tag icon={<DatabaseOutlined />} color="blue">
            {result.row_count} rows
          </Tag>
          <Tag icon={<ClockCircleOutlined />} color="green">
            {result.execution_time_ms}ms
          </Tag>
        </Space>
      }
      style={{ marginTop: 16 }}
    >
      <Table
        columns={columns}
        dataSource={dataSource}
        loading={loading}
        scroll={{ x: 'max-content', y: 400 }}
        pagination={{
          pageSize: 50,
          showSizeChanger: true,
          showTotal: (total) => `Total ${total} rows`,
        }}
        size="small"
      />
    </Card>
  );
};
