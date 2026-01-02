import { Tree, Typography, Tag, message } from 'antd';
import type { TreeDataNode } from 'antd';
import { TableOutlined, ColumnHeightOutlined, EyeOutlined } from '@ant-design/icons';
import { Table, Column } from '../../types/schema';

const { Text } = Typography;

interface TableTreeProps {
  tables: Table[];
  views: Table[];
  onColumnClick?: (tableName: string, columnName: string) => void;
}

export const TableTree: React.FC<TableTreeProps> = ({
  tables,
  views,
  onColumnClick,
}) => {
  const createColumnNode = (table: Table, column: Column): TreeDataNode => {
    return {
      title: (
        <span
          onClick={() => {
            if (onColumnClick) {
              onColumnClick(table.name, column.name);
            }
            navigator.clipboard.writeText(column.name);
            message.success(`Copied "${column.name}" to clipboard`);
          }}
          style={{ cursor: 'pointer' }}
        >
          <ColumnHeightOutlined style={{ marginRight: 8, color: '#1890ff' }} />
          <Text>{column.name}</Text>
          <Tag color="default" style={{ marginLeft: 8, fontSize: '11px' }}>
            {column.data_type}
          </Tag>
          {!column.is_nullable && (
            <Tag color="red" style={{ fontSize: '10px' }}>
              NOT NULL
            </Tag>
          )}
        </span>
      ),
      key: `${table.name}-${column.name}`,
      isLeaf: true,
    };
  };

  const createTableNode = (table: Table, isView = false): TreeDataNode => {
    return {
      title: (
        <span>
          {isView ? (
            <EyeOutlined style={{ marginRight: 8, color: '#52c41a' }} />
          ) : (
            <TableOutlined style={{ marginRight: 8, color: '#1890ff' }} />
          )}
          <Text strong>{table.name}</Text>
          {table.row_count !== undefined && (
            <Tag color="blue" style={{ marginLeft: 8, fontSize: '11px' }}>
              {table.row_count} rows
            </Tag>
          )}
        </span>
      ),
      key: table.name,
      children: table.columns.map((col) => createColumnNode(table, col)),
    };
  };

  const treeData: TreeDataNode[] = [
    {
      title: <Text strong>Tables ({tables.length})</Text>,
      key: 'tables-group',
      children: tables.map((table) => createTableNode(table, false)),
    },
    ...(views.length > 0
      ? [
          {
            title: <Text strong>Views ({views.length})</Text>,
            key: 'views-group',
            children: views.map((view) => createTableNode(view, true)),
          },
        ]
      : []),
  ];

  return (
    <Tree
      showLine
      defaultExpandedKeys={['tables-group']}
      treeData={treeData}
      height={600}
      style={{ background: '#fafafa', padding: '8px' }}
    />
  );
};
