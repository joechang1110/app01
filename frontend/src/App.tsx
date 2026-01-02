import { Refine } from '@refinedev/core';
import routerBindings, {
  UnsavedChangesNotifier,
} from '@refinedev/react-router-v6';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { ConfigProvider, App as AntApp } from 'antd';

// Pages
import { Dashboard } from './pages/Dashboard';
import { Connections } from './pages/Connections';
import { QueryEditor } from './pages/QueryEditor';
import { History } from './pages/History';

// Layout
import { Layout } from './components/layout/Layout';

function App() {
  return (
    <BrowserRouter>
      <ConfigProvider
        theme={{
          token: {
            colorPrimary: '#1890ff',
          },
        }}
      >
        <AntApp>
          <Refine
            routerProvider={routerBindings}
            resources={[
              {
                name: 'dashboard',
                list: '/',
              },
              {
                name: 'connections',
                list: '/connections',
              },
              {
                name: 'query',
                list: '/query',
              },
              {
                name: 'history',
                list: '/history',
              },
            ]}
            options={{
              syncWithLocation: true,
              warnWhenUnsavedChanges: true,
            }}
          >
            <Routes>
              <Route element={<Layout />}>
                <Route index element={<Dashboard />} />
                <Route path="/connections" element={<Connections />} />
                <Route path="/query" element={<QueryEditor />} />
                <Route path="/history" element={<History />} />
              </Route>
            </Routes>
            <UnsavedChangesNotifier />
          </Refine>
        </AntApp>
      </ConfigProvider>
    </BrowserRouter>
  );
}

export default App;
