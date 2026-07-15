import { useState, useMemo, useRef, useEffect } from 'react';
import { motion } from 'framer-motion';
import { scaleQuantize } from 'd3-scale';
import { geoMercator, geoPath } from 'd3-geo';
import { Map as MapIcon } from 'lucide-react';
import type { ComparisonItem } from '../types';

const PROV_MAP: Record<string, string> = {
  'DI. ACEH': 'Aceh',
  'SUMATERA UTARA': 'Sumatera Utara',
  'SUMATERA BARAT': 'Sumatera Barat',
  RIAU: 'Riau',
  JAMBI: 'Jambi',
  'SUMATERA SELATAN': 'Sumatera Selatan',
  BENGKULU: 'Bengkulu',
  LAMPUNG: 'Lampung',
  'BANGKA BELITUNG': 'Kep. Bangka Belitung',
  'DKI JAKARTA': 'DKI Jakarta',
  'JAWA BARAT': 'Jawa Barat',
  'JAWA TENGAH': 'Jawa Tengah',
  'DAERAH ISTIMEWA YOGYAKARTA': 'DI Yogyakarta',
  'JAWA TIMUR': 'Jawa Timur',
  PROBANTEN: 'Banten',
  BALI: 'Bali',
  'NUSATENGGARA BARAT': 'Nusa Tenggara Barat',
  'NUSA TENGGARA TIMUR': 'Nusa Tenggara Timur',
  'KALIMANTAN BARAT': 'Kalimantan Barat',
  'KALIMANTAN TENGAH': 'Kalimantan Tengah',
  'KALIMANTAN SELATAN': 'Kalimantan Selatan',
  'KALIMANTAN TIMUR': 'Kalimantan Timur',
  'SULAWESI UTARA': 'Sulawesi Utara',
  'SULAWESI TENGAH': 'Sulawesi Tengah',
  'SULAWESI SELATAN': 'Sulawesi Selatan',
  'SULAWESI TENGGARA': 'Sulawesi Tenggara',
  GORONTALO: 'Gorontalo',
  MALUKU: 'Maluku',
  'MALUKU UTARA': 'Maluku Utara',
  'IRIAN JAYA BARAT': 'Papua Barat',
  'IRIAN JAYA TIMUR': 'Papua',
  'IRIAN JAYA TENGAH': 'Papua Tengah',
};

interface TooltipState {
  name: string;
  value: string;
  x: number;
  y: number;
}

interface Props {
  data?: ComparisonItem[];
  isLoading: boolean;
  indikator: string;
  tahun: number;
  satuan: string;
  onProvinsiClick?: (id: number) => void;
}

export default function ChoroplethMap({ data, isLoading, indikator, tahun, satuan, onProvinsiClick }: Props) {
  const [geoJson, setGeoJson] = useState<GeoJSON.FeatureCollection | null>(null);
  const [tooltip, setTooltip] = useState<TooltipState | null>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const [dims, setDims] = useState({ w: 800, h: 600 });

  useEffect(function() {
    fetch('/indonesia.json').then(function(r) { return r.json(); }).then(function(g) {
      setGeoJson(g);
    });
  }, []);

  useEffect(function() {
    function update() {
      if (svgRef.current) {
        var rect = svgRef.current.getBoundingClientRect();
        setDims({ w: rect.width || 800, h: Math.max(rect.height || 500, 400) });
      }
    }
    update();
    window.addEventListener('resize', update);
    return function() { window.removeEventListener('resize', update); };
  }, []);

  const valueMap = useMemo(function() {
    if (!data) return {};
    var m: Record<string, number> = {};
    for (var i = 0; i < data.length; i++) {
      m[data[i].nama_provinsi] = data[i].nilai;
    }
    return m;
  }, [data]);

  const values = useMemo(function() { return Object.values(valueMap); }, [valueMap]);
  const minVal = values.length > 0 ? Math.min.apply(null, values) : 0;
  const maxVal = values.length > 0 ? Math.max.apply(null, values) : 1;

  const colorScale = useMemo(function() {
    return scaleQuantize<string>()
      .domain([minVal, maxVal])
      .range(['#064e3b','#065f46','#047857','#059669','#10b981','#34d399','#6ee7b7','#a7f3d0','#d1fae5','#ecfdf5']);
  }, [minVal, maxVal]);

  const projection = useMemo(function() {
    return geoMercator()
      .center([118, -3])
      .scale((Math.min(dims.w, dims.h) * 1.3))
      .translate([dims.w / 2, dims.h / 2]);
  }, [dims]);

  const geoPathGen = useMemo(function() { return geoPath().projection(projection); }, [projection]);

  const features = useMemo(function() {
    if (!geoJson || !geoJson.features) return [];
    var projected: Array<{ path: string; props: Record<string, any> }> = [];

    for (var i = 0; i < geoJson.features.length; i++) {
      var feat = geoJson.features[i];
      var p = geoPathGen(feat as any);
      if (p) {
        projected.push({ path: p, props: feat.properties || {} });
      }
    }
    return projected;
  }, [geoJson, geoPathGen]);

  if (isLoading) {
    return (
      <div className="rounded-2xl p-5 glass">
        <div className="h-6 w-48 bg-white/5 rounded animate-pulse mb-4" />
        <div className="h-96 bg-white/5 rounded animate-pulse" />
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl p-5 glass relative"
    >
      <div className="flex items-center justify-between mb-1">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-emerald-400" />
          <h3 className="text-sm font-medium text-white">Peta {indikator}</h3>
        </div>
        <span className="text-xs text-slate-400">{tahun}</span>
      </div>
      <p className="text-xs text-slate-500 mb-4">Satuan: {satuan} — Hover untuk detail, klik untuk filter</p>

      <svg
        ref={svgRef}
        viewBox={`0 0 ${dims.w} ${dims.h}`}
        className="w-full h-[500px] rounded-lg"
        style={{ background: '#0f172a' }}
      >
        {features.map(function(f, i) {
          var rawName = f.props.Propinsi || '';
          var provName = PROV_MAP[rawName] || rawName;
          var val = valueMap[provName];
          var fill = val !== undefined ? colorScale(val) : '#1e293b';

          return (
            <path
              key={i}
              d={f.path}
              fill={fill}
              stroke="#0f172a"
              strokeWidth={0.5}
              className="transition-all duration-200 cursor-pointer hover:opacity-80"
              onMouseMove={function(e) {
                var svg = svgRef.current;
                if (!svg) return;
                var rect = svg.getBoundingClientRect();
                setTooltip({
                  name: provName,
                  value: val !== undefined ? `${indikator}: ${val.toLocaleString()} ${satuan}` : 'Tidak ada data',
                  x: e.clientX - rect.left,
                  y: e.clientY - rect.top,
                });
              }}
              onMouseLeave={function() { setTooltip(null); }}
              onClick={function() {
                if (val !== undefined && onProvinsiClick && data) {
                  for (var j = 0; j < data.length; j++) {
                    if (data[j].nama_provinsi === provName) {
                      onProvinsiClick(data[j].id_provinsi);
                      break;
                    }
                  }
                }
              }}
            />
          );
        })}
      </svg>

      {tooltip && (
        <div
          className="absolute pointer-events-none glass-dark rounded-xl px-4 py-2.5 shadow-xl z-50"
          style={{ left: tooltip.x + 12, top: tooltip.y - 10 }}
        >
          <p className="text-sm font-medium text-white">{tooltip.name}</p>
          <p className="text-xs text-slate-400">{tooltip.value}</p>
        </div>
      )}
    </motion.div>
  );
}
