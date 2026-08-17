import { Bar, BarChart, Cell, ResponsiveContainer, XAxis, YAxis, Tooltip } from "recharts";

interface ProbabilityChartProps {
  spamProbability: number; // 0-1
  hamProbability: number; // 0-1
}

export default function ProbabilityChart({ spamProbability, hamProbability }: ProbabilityChartProps) {
  const data = [
    { name: "Spam", value: Math.round(spamProbability * 1000) / 10, color: "#D6432C" },
    { name: "Legitimate", value: Math.round(hamProbability * 1000) / 10, color: "#128F68" },
  ];

  return (
    <div className="card p-5 sm:p-6">
      <h3 className="mb-1 font-display text-base font-semibold text-ink-900">Probability scan</h3>
      <p className="mb-4 font-body text-sm text-ink-500">
        Model confidence split between the two classes — not a certainty measure.
      </p>
      <ResponsiveContainer width="100%" height={160}>
        <BarChart data={data} layout="vertical" margin={{ top: 0, right: 24, bottom: 0, left: 0 }}>
          <XAxis type="number" domain={[0, 100]} tickFormatter={(v) => `${v}%`} tick={{ fontSize: 12, fill: "#8C9AC2" }} axisLine={false} tickLine={false} />
          <YAxis type="category" dataKey="name" width={80} tick={{ fontSize: 13, fill: "#1F2947", fontFamily: "IBM Plex Mono" }} axisLine={false} tickLine={false} />
          <Tooltip
            formatter={(value: number) => [`${value}%`, "Probability"]}
            contentStyle={{ borderRadius: 12, border: "1px solid #D7DDEC", fontFamily: "IBM Plex Sans" }}
          />
          <Bar dataKey="value" radius={[0, 8, 8, 0]} barSize={28}>
            {data.map((entry) => (
              <Cell key={entry.name} fill={entry.color} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
