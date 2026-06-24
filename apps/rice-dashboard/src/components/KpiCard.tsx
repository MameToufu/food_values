import { ReactNode } from 'react';
import { cn } from '../lib/utils';

interface KpiCardProps {
  title: string;
  value: ReactNode;
  subtitle?: ReactNode;
  icon?: ReactNode;
  className?: string;
  valueClassName?: string;
}

export function KpiCard({ title, value, subtitle, icon, className, valueClassName }: KpiCardProps) {
  return (
    <div className={cn("bg-white p-4 border border-slate-200 shadow-sm rounded-lg flex flex-col", className)}>
      <div className="flex items-center justify-between mb-1">
        <h3 className="text-xs font-bold text-slate-500">{title}</h3>
        {icon && <div className="text-slate-400">{icon}</div>}
      </div>
      <div className={cn("text-3xl font-mono font-bold text-slate-800", valueClassName)}>{value}</div>
      {subtitle && <div className="text-sm mt-1">{subtitle}</div>}
    </div>
  );
}
