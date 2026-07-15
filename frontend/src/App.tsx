import { useState } from 'react'
import { AnimatePresence } from 'framer-motion'
import Layout from './components/Layout'
import OverviewPage from './pages/OverviewPage'
import TptPage from './pages/TptPage'
import UmpPage from './pages/UmpPage'
import PdrbPage from './pages/PdrbPage'
import PetaPage from './pages/PetaPage'

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard')

  return (
    <Layout activeTab={activeTab} onTabChange={setActiveTab}>
      <AnimatePresence mode="wait">
        {activeTab === 'dashboard' && <OverviewPage key="dashboard" />}
        {activeTab === 'tpt' && <TptPage key="tpt" />}
        {activeTab === 'ump' && <UmpPage key="ump" />}
        {activeTab === 'pdrb' && <PdrbPage key="pdrb" />}
        {activeTab === 'peta' && <PetaPage key="peta" />}
      </AnimatePresence>
    </Layout>
  )
}
