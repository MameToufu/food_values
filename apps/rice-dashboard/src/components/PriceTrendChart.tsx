import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { formatPrice } from '../lib/utils';

interface TrendData {
  year: number;
  prefPrice: number | null;
  avgPrice: number | null;
}

interface PriceTrendChartProps {
  data: TrendData[];
  prefName: string;
}

interface TrendLabelProps {
  x?: unknown;
  y?: unknown;
  value?: unknown;
  index?: number;
}

export function PriceTrendChart({ data, prefName }: PriceTrendChartProps) {
  const renderCustomLabel = (props: TrendLabelProps, isPref: boolean) => {
    const { x, y, value, index } = props;
    if (value === null || value === undefined || index === undefined || x === undefined || y === undefined) return null;

    const currentData = data[index];
    if (!currentData) return null;
    const numericValue = Number(value);
    const numericX = Number(x);
    const numericY = Number(y);
    if (!Number.isFinite(numericValue) || !Number.isFinite(numericX) || !Number.isFinite(numericY)) return null;

    const prefPrice = currentData.prefPrice ?? 0;
    const avgPrice = currentData.avgPrice ?? 0;

    let dy = 0;
    if (isPref) {
      dy = prefPrice >= avgPrice ? -10 : 15;
    } else {
      dy = avgPrice > prefPrice ? -10 : 15;
    }

    const fill = isPref ? '#4f46e5' : '#94a3b8';

    let textAnchor: "start" | "middle" | "end" = "middle";
    let dx = 0;
    if (index === 0) {
      textAnchor = "start";
      dx = -6;
    } else if (index === data.length - 1) {
      textAnchor = "end";
      dx = 6;
    }

    return (
      <text x={numericX} y={numericY} dx={dx} dy={dy} fill={fill} fontSize={10} fontWeight="bold" textAnchor={textAnchor}>
        {Math.round(numericValue).toLocaleString()}
      </text>
    );
  };

  return (
    <div className="bg-white p-5 border border-slate-200 shadow-sm rounded-lg flex flex-col h-[400px]">
      <h2 className="text-sm font-bold text-slate-700 mb-4">過去5年間の価格推移</h2>
      <div className="flex-1 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 20, right: 24, left: 14, bottom: 20 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
            <XAxis 
              dataKey="year" 
              tick={{ fontSize: 11, fill: '#64748b', fontFamily: 'monospace' }} 
              tickMargin={12}
              axisLine={false}
              tickLine={false}
            />
            <YAxis 
              tickFormatter={(val) => val.toLocaleString()}
              tick={{ fontSize: 11, fill: '#64748b', fontFamily: 'monospace' }} 
              axisLine={false}
              tickLine={false}
              domain={['auto', 'auto']}
              width={50}
            />
            <Tooltip 
              formatter={(value, name) => [
                formatPrice(Number(value)),
                String(name) === 'prefPrice' ? prefName : '全国平均'
              ]}
              labelFormatter={(label) => `${label}年`}
              contentStyle={{ borderRadius: '6px', border: '1px solid #e2e8f0', boxShadow: '0 1px 2px 0 rgb(0 0 0 / 0.05)', padding: '8px 12px' }}
            />
            <Legend 
              wrapperStyle={{ paddingTop: '20px' }} 
              formatter={(value) => <span className="text-slate-600 text-[10px] font-bold">{value === 'prefPrice' ? prefName : '全国平均'}</span>} 
            />
            <Line 
              type="linear" 
              dataKey="avgPrice" 
              stroke="#94a3b8" 
              strokeWidth={1.5} 
              strokeDasharray="3 3"
              dot={{ r: 3, fill: '#94a3b8', strokeWidth: 0 }} 
              activeDot={{ r: 5, strokeWidth: 0 }} 
              label={(props) => renderCustomLabel(props, false)}
            />
            <Line 
              type="linear" 
              dataKey="prefPrice" 
              stroke="#4f46e5" 
              strokeWidth={2.5} 
              dot={{ r: 4, fill: '#4f46e5', strokeWidth: 0 }} 
              activeDot={{ r: 6, strokeWidth: 0 }} 
              label={(props) => renderCustomLabel(props, true)}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
