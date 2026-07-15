import { motion } from 'framer-motion';
import { BarChart3, MapPin, TrendingUp, Users, Globe, Menu, X } from 'lucide-react';
import { useState } from 'react';

const navItems = [
  { label: 'Dashboard', icon: BarChart3, id: 'dashboard' },
  { label: 'TPT', icon: TrendingUp, id: 'tpt' },
  { label: 'UMP', icon: Users, id: 'ump' },
  { label: 'PDRB', icon: MapPin, id: 'pdrb' },
  { label: 'Peta', icon: Globe, id: 'peta' },
];

export default function Layout({ children, activeTab, onTabChange }: {
  children: React.ReactNode;
  activeTab: string;
  onTabChange: (tab: string) => void;
}) {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="min-h-screen bg-navy-950 text-white">
      <div className="fixed inset-y-0 left-0 z-50 w-64 hidden lg:block">
        <div className="flex h-full flex-col glass-dark">
          <div className="flex items-center gap-3 px-6 py-6">
            <div className="w-10 h-10 rounded-xl gradient-green flex items-center justify-center shadow-lg shadow-emerald-500/20">
              <BarChart3 className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold tracking-tight">EkonomiKita</h1>
              <p className="text-xs text-slate-400">Data Ekonomi Indonesia</p>
            </div>
          </div>
          <nav className="flex-1 px-4 py-4 space-y-1">
            {navItems.map((item) => (
              <button
                key={item.id}
                onClick={() => onTabChange(item.id)}
                className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 ${
                  activeTab === item.id
                    ? 'bg-emerald-500/15 text-emerald-400 shadow-sm shadow-emerald-500/10'
                    : 'text-slate-400 hover:bg-white/5 hover:text-white'
                }`}
              >
                <item.icon className="w-4 h-4" />
                {item.label}
              </button>
            ))}
          </nav>
          <div className="px-6 py-4 border-t border-white/5">
            <p className="text-xs text-slate-500">v1.0.0</p>
          </div>
        </div>
      </div>

      <div className="lg:pl-64">
        <header className="sticky top-0 z-40 glass-dark border-b border-white/5">
          <div className="flex items-center justify-between px-4 py-3 lg:px-8">
            <button
              onClick={() => setMobileOpen(!mobileOpen)}
              className="lg:hidden p-2 rounded-lg hover:bg-white/5"
            >
              {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
            <div className="flex items-center gap-3">
              <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span className="text-xs text-slate-400">Server Connected</span>
            </div>
          </div>
        </header>

        {mobileOpen && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="lg:hidden glass-dark border-b border-white/5 px-4 py-3"
          >
            <nav className="flex gap-2 overflow-x-auto">
              {navItems.map((item) => (
                <button
                  key={item.id}
                  onClick={() => { onTabChange(item.id); setMobileOpen(false); }}
                  className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-all ${
                    activeTab === item.id
                      ? 'bg-emerald-500/15 text-emerald-400'
                      : 'text-slate-400 hover:bg-white/5'
                  }`}
                >
                  <item.icon className="w-4 h-4" />
                  {item.label}
                </button>
              ))}
            </nav>
          </motion.div>
        )}

        <main className="p-4 lg:p-8">
          <motion.div
            key={activeTab}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -12 }}
            transition={{ duration: 0.3, ease: 'easeOut' }}
          >
            {children}
          </motion.div>
        </main>
      </div>
    </div>
  );
}
