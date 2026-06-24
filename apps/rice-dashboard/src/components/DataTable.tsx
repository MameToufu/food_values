import { useEffect, useRef } from 'react';
import type { TableRow } from '../lib/dashboardCalculations';
import { formatDiff, formatRatio } from '../lib/utils';

interface DataTableProps {
  data: TableRow[];
  selectedYear: number;
}

export function DataTable({ data, selectedYear }: DataTableProps) {
  const sortedData = [...data].sort((a, b) => b.year - a.year);
  const selectedRowRef = useRef<HTMLTableRowElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (selectedRowRef.current && containerRef.current) {
      const container = containerRef.current;
      const row = selectedRowRef.current;
      
      // Calculate position to center the row (or put it slightly above center)
      const containerHeight = container.clientHeight;
      const rowTop = row.offsetTop;
      const rowHeight = row.clientHeight;
      
      const scrollPos = rowTop - (containerHeight / 2) + (rowHeight / 2);
      
      container.scrollTo({
        top: scrollPos,
        behavior: 'smooth'
      });
    }
  }, [selectedYear, data]);

  return (
    <div className="bg-white border border-slate-200 shadow-sm rounded-lg overflow-hidden flex flex-col h-full">
      <div className="bg-slate-50 px-4 py-2 border-b border-slate-200">
        <h2 className="text-sm font-bold text-slate-700">全期間の価格推移</h2>
      </div>
      <div className="flex-1 overflow-auto custom-scrollbar" ref={containerRef}>
        <table className="w-full text-xs text-left">
          <thead className="sticky top-0 bg-white border-b border-slate-100 shadow-sm z-10">
            <tr className="text-slate-500 font-bold bg-slate-50 border-b border-slate-200">
              <th className="px-4 py-2">年</th>
              <th className="px-4 py-2">代表地点</th>
              <th className="px-4 py-2 text-right">価格 (円)</th>
              <th className="px-4 py-2 text-right">前年差</th>
              <th className="px-4 py-2 text-right">前年比</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {sortedData.map((row) => {
              const diff = (row.price_yen !== null && row.previous_price !== null) 
                ? row.price_yen - row.previous_price 
                : null;
              const ratio = (row.price_yen !== null && row.previous_price !== null && row.previous_price !== 0)
                ? ((row.price_yen - row.previous_price) / row.previous_price) * 100
                : null;
              
              const isSelected = row.year === selectedYear;

              return (
                <tr 
                  key={`${row.year}-${row.item_code}-${row.prefecture_code}`} 
                  ref={isSelected ? selectedRowRef : null}
                  className={isSelected ? "bg-indigo-50 font-bold text-indigo-900" : "text-slate-600 hover:bg-slate-50/80 transition-colors"}
                >
                  <td className="px-4 py-2">{row.year}年</td>
                  <td className="px-4 py-2">{row.prefecture_name}{row.area_name}</td>
                  <td className="px-4 py-2 text-right font-mono text-slate-800">
                    {row.price_yen !== null ? row.price_yen.toLocaleString() : 'データなし'}
                  </td>
                  <td className={`px-4 py-2 text-right font-mono ${
                    diff && diff > 0 ? 'text-orange-600' : diff && diff < 0 ? 'text-blue-600' : 'text-slate-500'
                  }`}>
                    {diff !== null ? formatDiff(diff) : '-'}
                  </td>
                  <td className={`px-4 py-2 text-right font-mono ${
                    diff && diff > 0 ? 'text-orange-600' : diff && diff < 0 ? 'text-blue-600' : 'text-slate-500'
                  }`}>
                    {ratio !== null ? formatRatio(ratio) : '-'}
                  </td>
                </tr>
              );
            })}
            {sortedData.length === 0 && (
              <tr>
                <td colSpan={5} className="px-4 py-12 text-center text-slate-500 font-medium">
                  該当するデータがありません
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
