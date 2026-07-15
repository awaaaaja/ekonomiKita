import { motion } from 'framer-motion';
import { ChevronDown, Search, Check } from 'lucide-react';
import { useState, useRef, useEffect, useCallback } from 'react';
import { createPortal } from 'react-dom';

interface Item {
  id: number;
  label: string;
}

export default function SearchableSelect({
  items,
  selected,
  onChange,
  placeholder,
  multiple = false,
}: {
  items: Item[];
  selected: number | number[] | undefined;
  onChange: (v: number | number[] | undefined) => void;
  placeholder: string;
  multiple?: boolean;
}) {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState('');
  const [pos, setPos] = useState({ top: 0, left: 0, width: 200 });
  const btnRef = useRef<HTMLButtonElement>(null);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const handler = (e: MouseEvent) => {
      if (
        dropdownRef.current && !dropdownRef.current.contains(e.target as Node) &&
        btnRef.current && !btnRef.current.contains(e.target as Node)
      ) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, [open]);

  const updatePos = useCallback(() => {
    if (btnRef.current && open) {
      const rect = btnRef.current.getBoundingClientRect();
      setPos({ top: rect.bottom + 4, left: rect.left, width: rect.width });
    }
  }, [open]);

  useEffect(() => {
    updatePos();
    window.addEventListener('scroll', updatePos, true);
    window.addEventListener('resize', updatePos);
    return () => {
      window.removeEventListener('scroll', updatePos, true);
      window.removeEventListener('resize', updatePos);
    };
  }, [updatePos]);

  useEffect(() => {
    if (!open) setSearch('');
  }, [open]);

  const filtered = items.filter((i) =>
    i.label.toLowerCase().includes(search.toLowerCase()),
  );

  const selectedItems = multiple
    ? items.filter((i) => (selected as number[])?.includes(i.id))
    : items.find((i) => i.id === selected);

  const displayText = multiple
    ? (selectedItems as Item[]).length > 0
      ? (selectedItems as Item[]).map((s) => s.label).join(', ')
      : placeholder
    : selectedItems
      ? (selectedItems as Item).label
      : placeholder;

  const isSelected = (id: number) =>
    multiple ? (selected as number[])?.includes(id) : selected === id;

  const handleClick = (id: number) => {
    if (multiple) {
      const current = (selected as number[]) || [];
      const next = current.includes(id)
        ? current.filter((x) => x !== id)
        : [...current, id];
      onChange(next.length > 0 ? next : undefined);
    } else {
      onChange(id);
      setOpen(false);
    }
  };

  return (
    <div className="relative" style={{ zIndex: 1 }}>
      <button
        ref={btnRef}
        onClick={() => { setOpen((v) => !v); }}
        className="w-full flex items-center justify-between gap-2 px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 hover:border-white/20 text-sm transition-all"
      >
        <span className={`truncate ${selected ? 'text-white' : 'text-slate-500'}`}>
          {displayText}
        </span>
        <ChevronDown className={`w-3.5 h-3.5 text-slate-400 shrink-0 transition-transform ${open ? 'rotate-180' : ''}`} />
      </button>
      {open && createPortal(
        <motion.div
          ref={dropdownRef}
          initial={{ opacity: 0, y: -4 }}
          animate={{ opacity: 1, y: 0 }}
          style={{ position: 'fixed', top: pos.top, left: pos.left, width: pos.width }}
          className="z-[9999] rounded-xl bg-navy-900 border border-white/10 shadow-xl overflow-hidden"
        >
          <div className="flex items-center gap-2 px-3 py-2 border-b border-white/5">
            <Search className="w-3.5 h-3.5 text-slate-400 shrink-0" />
            <input
              autoFocus
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Cari..."
              className="bg-transparent text-sm text-white outline-none w-full placeholder:text-slate-500"
            />
          </div>
          <div className="max-h-40 overflow-y-auto">
            {filtered.length === 0 ? (
              <p className="px-4 py-3 text-xs text-slate-500">Tidak ditemukan</p>
            ) : (
              filtered.map((item) => (
                <button
                  key={item.id}
                  onClick={() => handleClick(item.id)}
                  className="w-full flex items-center justify-between px-4 py-2 text-sm text-left hover:bg-white/5 transition-colors"
                >
                  <span className={isSelected(item.id) ? 'text-emerald-400' : 'text-white'}>
                    {item.label}
                  </span>
                  {isSelected(item.id) && <Check className="w-3.5 h-3.5 text-emerald-400 shrink-0" />}
                </button>
              ))
            )}
          </div>
        </motion.div>,
        document.body,
      )}
    </div>
  );
}
