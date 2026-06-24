import { useMemo } from 'react';

interface RankingData {
  prefecture_code: string;
  prefecture_name: string;
  price_yen: number;
  is_selected: boolean;
}

interface PrefectureRankingChartProps {
  data: RankingData[];
  averagePrice: number | null;
}

export function PrefectureRankingChart({ data, averagePrice }: PrefectureRankingChartProps) {
  const displayData = useMemo(() => {
    if (data.length === 0) return [];
    
    const sorted = [...data].sort((a, b) => b.price_yen - a.price_yen);
    
    const top5 = sorted.slice(0, 5);
    const bottom2 = sorted.slice(-2);
    const selected = sorted.find(d => d.is_selected);
    
    const combinedSet = new Set([...top5, ...bottom2]);
    if (selected) {
      combinedSet.add(selected);
    }
    
    const result = Array.from(combinedSet).sort((a, b) => b.price_yen - a.price_yen);
    
    return result.map(item => ({
      ...item,
      rank: sorted.findIndex(d => d.prefecture_code === item.prefecture_code) + 1
    }));
  }, [data]);

  const maxPrice = Math.max(...data.map(d => d.price_yen), averagePrice || 0) * 1.05;

  return (
    <div className="bg-white p-5 border border-slate-200 shadow-sm rounded-lg flex flex-col h-[400px]">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-sm font-bold text-slate-700">都道府県別の小売価格</h2>
        <span className="text-[10px] text-slate-500">単位: 円</span>
      </div>
      <div className="flex-1 flex flex-col relative overflow-hidden">
        {/* Y軸ラベルと値ラベルの固定幅を考慮したグラフコンテナ */}
        <div className="absolute inset-y-0 left-[4.5rem] right-[4rem] z-0 pt-4 pb-2">
          {averagePrice && (
            <div 
              className="absolute top-0 bottom-0 border-l border-dashed border-slate-400 pointer-events-none"
              style={{ left: `${(averagePrice / maxPrice) * 100}%` }}
            >
              <span className="absolute -top-3.5 -translate-x-1/2 text-[9px] bg-white px-1 text-slate-500 font-bold whitespace-nowrap">
                平均 {Math.round(averagePrice).toLocaleString()}
              </span>
            </div>
          )}
        </div>

        <div className="flex-1 overflow-y-auto custom-scrollbar relative z-10 pt-4 pb-2 space-y-3">
          {displayData.map((item, index) => {
            const isSelected = item.is_selected;
            const barWidth = `${(item.price_yen / maxPrice) * 100}%`;
            
            const prevItem = index > 0 ? displayData[index - 1] : null;
            const isGap = prevItem && (item.rank - prevItem.rank > 1);

            return (
              <div key={item.prefecture_code}>
                {isGap && (
                  <div className="border-t border-dashed border-slate-200 my-2.5 ml-[4.5rem] mr-[4rem]"></div>
                )}
                <div className="flex items-center gap-3">
                  <span className={`w-14 text-xs font-bold truncate ${isSelected ? 'text-indigo-700' : 'text-slate-500'}`}>
                    {item.rank}. {item.prefecture_name.replace(/(都|府|県)$/, '')}
                  </span>
                  <div className="flex-1 h-5 rounded overflow-hidden bg-slate-100">
                    <div 
                      className={`h-full transition-all duration-500 ${isSelected ? 'bg-indigo-600' : 'bg-slate-400'}`} 
                      style={{ width: barWidth }}
                    ></div>
                  </div>
                  <span className={`w-12 text-xs font-mono text-right ${isSelected ? 'font-bold text-indigo-700' : 'text-slate-700'}`}>
                    {Math.round(item.price_yen).toLocaleString()}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
