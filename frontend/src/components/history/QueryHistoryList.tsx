import { List, Empty, Pagination, Space } from 'antd';
import { HistoryOutlined } from '@ant-design/icons';
import { HistoryItem } from '../../types/history';
import { QueryHistoryItem } from './QueryHistoryItem';

interface QueryHistoryListProps {
  items: HistoryItem[];
  total: number;
  page: number;
  pageSize: number;
  loading?: boolean;
  onPageChange: (page: number, pageSize: number) => void;
  onRerun?: (sql: string, connectionId: number) => void;
  onDelete: (id: number) => Promise<boolean>;
}

export const QueryHistoryList: React.FC<QueryHistoryListProps> = ({
  items,
  total,
  page,
  pageSize,
  loading = false,
  onPageChange,
  onRerun,
  onDelete,
}) => {
  if (items.length === 0 && !loading) {
    return (
      <Empty
        image={<HistoryOutlined style={{ fontSize: '64px', color: '#d9d9d9' }} />}
        description="No query history yet"
      >
        <p>Execute some queries to see them appear here.</p>
      </Empty>
    );
  }

  return (
    <Space direction="vertical" style={{ width: '100%' }} size="middle">
      <List
        loading={loading}
        dataSource={items}
        renderItem={(item) => (
          <QueryHistoryItem
            item={item}
            onRerun={onRerun}
            onDelete={onDelete}
          />
        )}
      />
      {total > 0 && (
        <Pagination
          current={page}
          pageSize={pageSize}
          total={total}
          onChange={onPageChange}
          showSizeChanger
          showTotal={(total) => `Total ${total} queries`}
          style={{ textAlign: 'right' }}
        />
      )}
    </Space>
  );
};
