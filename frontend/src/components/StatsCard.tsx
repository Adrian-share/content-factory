interface Props {
  label: string
  value: number
  color?: string
}

export function StatsCard({ label, value, color = 'bg-gray-100' }: Props) {
  return (
    <div className={`${color} rounded-lg p-4 text-center`}>
      <div className="text-2xl font-bold">{value}</div>
      <div className="text-sm text-gray-600">{label}</div>
    </div>
  )
}
