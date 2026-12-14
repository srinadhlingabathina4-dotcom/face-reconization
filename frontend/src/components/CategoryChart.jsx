import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export default function CategoryChart({ distribution }) {
  const data = Object.entries(distribution || {})
    .map(([category, probability]) => ({
      category,
      probability: probability * 100,
    }))
    .sort((left, right) => right.probability - left.probability);

  if (!data.length) return null;

  return (
    <div className="h-64 min-w-0" role="img" aria-label="Probability by agricultural category">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} layout="vertical" margin={{ top: 4, right: 18, left: 8, bottom: 4 }}>
          <CartesianGrid stroke="#e9eee8" horizontal={false} />
          <XAxis type="number" domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} />
          <YAxis
            type="category"
            dataKey="category"
            width={112}
            tick={{ fontSize: 11 }}
          />
          <Tooltip formatter={(value) => [`${Number(value).toFixed(1)}%`, "Probability"]} />
          <Bar dataKey="probability" fill="#397958" radius={[0, 6, 6, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
