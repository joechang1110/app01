import { useState, useEffect } from 'react';
import { Row, Col, Select, Typography, Space, Collapse, message } from 'antd';
import { useLocation } from 'react-router-dom';
import { useConnections } from '../hooks/useConnections';
import { useQuery } from '../hooks/useQuery';
import { SchemaExplorer } from '../components/schema/SchemaExplorer';
import { SQLEditor } from '../components/query/SQLEditor';
import { NLQueryInput } from '../components/query/NLQueryInput';
import { QueryControls } from '../components/query/QueryControls';
import { ResultsTable } from '../components/query/ResultsTable';

const { Title } = Typography;
const { Panel } = Collapse;

export const QueryEditor: React.FC = () => {
  const location = useLocation();
  const { connections } = useConnections();
  const {
    result,
    loading,
    error,
    executeQuery,
    validateQuery,
    generateSQL,
    clearResults,
  } = useQuery();

  const [connectionId, setConnectionId] = useState<number | null>(null);
  const [sql, setSql] = useState('');
  const [addLimit, setAddLimit] = useState(true);
  const [nlExplanation, setNlExplanation] = useState<string | undefined>();
  const [nlConfidence, setNlConfidence] = useState<string | undefined>();

  // Handle re-run from history
  useEffect(() => {
    if (location.state) {
      const state = location.state as any;
      if (state.sql) {
        setSql(state.sql);
      }
      if (state.connectionId) {
        setConnectionId(state.connectionId);
      }
    }
  }, [location.state]);

  const handleExecute = async () => {
    if (!connectionId) {
      message.warning('Please select a database connection');
      return;
    }

    if (!sql.trim()) {
      message.warning('Please enter a SQL query');
      return;
    }

    await executeQuery({
      connection_id: connectionId,
      sql: sql,
      add_limit: addLimit,
    });
  };

  const handleValidate = async () => {
    if (!sql.trim()) {
      message.warning('Please enter a SQL query to validate');
      return;
    }

    const validation = await validateQuery(sql);
    if (validation) {
      if (validation.is_valid) {
        message.success('SQL is valid!');
        if (validation.warnings && validation.warnings.length > 0) {
          message.warning('Warnings: ' + validation.warnings.join(', '));
        }
      } else {
        message.error('SQL is invalid: ' + validation.errors.join(', '));
      }
    }
  };

  const handleGenerate = async (naturalLanguage: string) => {
    if (!connectionId) {
      message.warning('Please select a database connection');
      return;
    }

    const response = await generateSQL({
      connection_id: connectionId,
      natural_language: naturalLanguage,
      use_schema: true,
    });

    if (response) {
      setSql(response.sql);
      setNlExplanation(response.explanation);
      setNlConfidence(response.confidence);
    }
  };

  const handleClear = () => {
    setSql('');
    clearResults();
    setNlExplanation(undefined);
    setNlConfidence(undefined);
  };

  return (
    <div>
      <Title level={2}>Query Editor</Title>

      <Row gutter={[16, 16]}>
        {/* Left sidebar - Schema Explorer */}
        <Col xs={24} lg={6}>
          <SchemaExplorer
            selectedConnectionId={connectionId}
            onConnectionChange={setConnectionId}
          />
        </Col>

        {/* Main content - Query Editor */}
        <Col xs={24} lg={18}>
          <Space direction="vertical" style={{ width: '100%' }} size="middle">
            {/* Connection Selector */}
            <Select
              style={{ width: '100%' }}
              placeholder="Select a database connection"
              value={connectionId}
              onChange={setConnectionId}
              size="large"
              options={connections.map((conn) => ({
                label: `${conn.name} (${conn.db_type})`,
                value: conn.id,
              }))}
            />

            {/* Natural Language Input (Collapsible) */}
            <Collapse defaultActiveKey={[]}>
              <Panel header="Natural Language Query (AI-Powered)" key="nl">
                <NLQueryInput
                  onGenerate={handleGenerate}
                  loading={loading}
                  generatedSQL={sql}
                  explanation={nlExplanation}
                  confidence={nlConfidence}
                />
              </Panel>
            </Collapse>

            {/* SQL Editor */}
            <SQLEditor
              value={sql}
              onChange={setSql}
              onExecute={handleExecute}
              height="350px"
            />

            {/* Query Controls */}
            <QueryControls
              onExecute={handleExecute}
              onClear={handleClear}
              onValidate={handleValidate}
              loading={loading}
              disabled={!connectionId}
              addLimit={addLimit}
              onAddLimitChange={setAddLimit}
            />

            {/* Results Table */}
            <ResultsTable result={result} error={error} loading={loading} />
          </Space>
        </Col>
      </Row>
    </div>
  );
};
