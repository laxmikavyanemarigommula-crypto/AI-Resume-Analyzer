import React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export function ScoreBreakdownChart({ analysis }) {
  if (!analysis) return null;

  const data = [
    { name: "Skills (35%)", score: analysis.skills_score, color: "#4f46e5" },
    { name: "Semantic (25%)", score: analysis.semantic_score, color: "#0ea5e9" },
    { name: "Keywords (20%)", score: analysis.keyword_score, color: "#8b5cf6" },
    { name: "Experience (12%)", score: analysis.experience_score, color: "#10b981" },
    { name: "Education (8%)", score: analysis.education_score, color: "#f59e0b" },
  ];

  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} layout="vertical" margin={{ top: 4, right: 24, left: 24, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" horizontal={false} />
          <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11, fill: "#64748b" }} />
          <YAxis
            type="category"
            dataKey="name"
            width={112}
            tick={{ fontSize: 12, fill: "#334155", fontWeight: 500 }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: "#ffffff",
              borderColor: "#e2e8f0",
              borderRadius: "12px",
              fontSize: "12px",
            }}
            formatter={(val) => [`${Number(val).toFixed(1)}%`, "Sub-score"]}
          />
          <Bar dataKey="score" radius={[0, 8, 8, 0]} barSize={20}>
            {data.map((entry) => (
              <Cell key={entry.name} fill={entry.color} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
