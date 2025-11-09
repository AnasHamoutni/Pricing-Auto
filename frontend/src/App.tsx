import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import DataIngestion from './pages/DataIngestion'
import DataMapping from './pages/DataMapping'
import DataJoining from './pages/DataJoining'
import Modeling from './pages/Modeling'
import Pricing from './pages/Pricing'
import Backtesting from './pages/Backtesting'
import Quotation from './pages/Quotation'

const queryClient = new QueryClient()

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <Layout>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/ingest" element={<DataIngestion />} />
            <Route path="/mapping" element={<DataMapping />} />
            <Route path="/join" element={<DataJoining />} />
            <Route path="/modeling" element={<Modeling />} />
            <Route path="/pricing" element={<Pricing />} />
            <Route path="/backtest" element={<Backtesting />} />
            <Route path="/quote" element={<Quotation />} />
          </Routes>
        </Layout>
      </Router>
    </QueryClientProvider>
  )
}

export default App
